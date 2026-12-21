import asyncio, json, logging, math, os, re, secrets, shutil, sys, threading, time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from types import SimpleNamespace
from fastapi import Depends, FastAPI, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from email.utils import formataddr, parseaddr
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel
import paths
import errortrack
import visitlog
import bots as botlib
from engine import GUEST_KEY, Engine
from accounts import DUMMY_RECORD, Limiter, canonical_email, hash_password, mask_email, password_problem, verify_password
from mailer import Mailer
from payments import Payments
from netutil import caller_address
from pages import DAILY_ONLY, add_pages
from wsconn import Conn

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)
errors = errortrack.install()                       # every error logged is counted for the admin page (ROADMAP E13)

os.makedirs(paths.DATA, exist_ok=True)              # the save, the charts and the ledger live in data/ (paths.py)
engine = Engine(ledger_path=paths.LEDGER_FILE, history_path=paths.HISTORY_FILE, minutes_path=paths.MINUTES_FILE)
ADMIN_KEY = os.environ.get("ADMIN_KEY", "")

# The engine is not thread safe, so it is only ever touched while holding `lock`. The game tick, trades and every
# lookup run in worker threads (never on the event loop), so a slow tick can't freeze the websockets and a burst of
# requests can't delay the tick by more than the time one call holds the lock.
lock = threading.Lock()
pool = ThreadPoolExecutor(max_workers=8, thread_name_prefix="engine")
STARTED = time.time()
online_hist: deque = deque(maxlen=720)        # [time, player pages, visitor pages] every 10 s, for the admin chart (not saved)
ADMIN_FAIL_LIMIT, ADMIN_FAIL_WINDOW = 10, 600      # this many wrong admin keys from one address in ten minutes locks it out for the rest of the ten minutes
admin_fails: dict = {}                # address -> times of its wrong keys
admin_log: deque = deque(maxlen=40)   # what the admin page shows: when, from where, what happened
perf = {"tick_ms": 0.0, "tick_max_ms": 0.0, "send_ms": 0.0, "late_ticks": 0, "ticks": 0, "last_save_ms": 0.0,
        "recent": deque(maxlen=120)}


def locked(fn, *args, **kw):
    with lock:
        return fn(*args, **kw)


async def run(fn, *args, **kw):
    return await asyncio.get_running_loop().run_in_executor(pool, lambda: locked(fn, *args, **kw))


def dumps(obj):
    return json.dumps(obj, separators=(",", ":"))


clients: dict = {}   # websocket -> Conn here, and (gateway id, connection id) -> RemoteConn for a client on a gateway
gateways: dict = {}  # gateway id -> GatewayLink (see the end of the websocket section)
CORE_KEY = os.environ.get("CORE_KEY", "")   # the shared secret gateways must present; with none set, no gateway can connect


def tick_step(n, tokens):
    """Runs in a worker thread with the lock held: advance the game one second and prepare every update. `tokens` are
    the players that have a page open, here or on a gateway. Returns the part every player gets (serialised once,
    however many players are online), each player's own part, and any notices."""
    t0 = time.perf_counter()
    engine.daily_tick() if DAILY_ONLY else engine.tick()          # (just the Daily: the market stands still, 2026-11-18)
    saved = 0.0
    if n % 30 == 0:
        s0 = time.perf_counter()
        engine.save(full=False)
        saved = (time.perf_counter() - s0) * 1000
    if DAILY_ONLY:                                                   # (no market page is open anywhere: nothing to push)
        return "{}", {}, {}, (time.perf_counter() - t0) * 1000, saved
    base = dumps(engine.build_wire())
    mes, notes = {}, {}
    for tok in tokens:
        p = engine.by_token.get(tok) or engine.guest_for(tok)
        if p is None:
            continue
        mes[tok] = dumps(engine.me_state(p, notices=False))
        if p.notices:
            notes[tok] = engine.take_notices(p)
    return base, mes, notes, (time.perf_counter() - t0) * 1000, saved


async def game_loop():
    n = 0
    loop = asyncio.get_running_loop()
    while True:
        t0 = time.time()
        try:
            tokens = {c.token for c in clients.values()}
            base, mes, notes, ms, saved = await loop.run_in_executor(pool, lambda: locked(tick_step, n, tokens))
            n += 1
            perf["ticks"] += 1
            perf["last_tick_at"] = time.time()
            if n % 10 == 1:
                g = sum(1 for c in clients.values() if c.token == GUEST_KEY)
                online_hist.append({"t": time.time(), "online": len(clients) - g, "guests": g})
            perf["tick_ms"] = ms if perf["tick_ms"] == 0 else 0.9 * perf["tick_ms"] + 0.1 * ms
            perf["recent"].append(ms)
            perf["tick_max_ms"] = max(perf["recent"])
            if saved:
                perf["last_save_ms"] = saved
            s0 = time.perf_counter()
            for conn in list(clients.values()):
                if conn.remote:                          # (a client on a gateway is served by its gateway, below)
                    continue
                me = mes.get(conn.token)
                if me:
                    conn.push_tick(base[:-1] + ',"me":' + me + "}")
                if conn.token in notes:
                    conn.push(dumps({"type": "notice", "msgs": notes[conn.token]}))
            for link in list(gateways.values()):
                link.send_tick(base, mes, notes)
            perf["send_ms"] = 0.9 * perf["send_ms"] + 0.1 * (time.perf_counter() - s0) * 1000
        except Exception:
            logger.exception("tick error")
        spent = time.time() - t0
        if spent > 1.0:
            perf["late_ticks"] += 1
        await asyncio.sleep(max(0.05, 1.0 - spent))


@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(game_loop())
    checker = asyncio.create_task(payment_check_loop())
    reminder = asyncio.create_task(daily_remind_loop())
    yield
    reminder.cancel()
    checker.cancel()
    task.cancel()
    try:
        await task
    except BaseException:
        pass
    with lock:
        engine.save()
        if engine.ledger is not None:
            engine.ledger.close()
        engine.close_stores()
    pool.shutdown(wait=False)


app = FastAPI(lifespan=lifespan)


class Join(BaseModel):
    name: str
    ref: str = ""


@app.get("/api/auth_mode")
async def auth_mode():
    """The sign-in box asks this: are passwords required, or is this a name-only game? Is an email address asked for
    ("off", "optional" or "required") and can mail actually be sent (otherwise there is no password recovery)?"""
    return {"passwords": bool(engine.settings.get("require_password", True)), "email": engine.email_mode(),
            "mail_ready": mailer.configured, "min_age": int(engine.settings.get("min_age", 13)),
            "email_signup": bool(engine.settings.get("signup_email", True))}


class Register(BaseModel):
    name: str
    password: str
    birth_date: str = ""       # "YYYY-MM-DD" (since 2026-10-24)
    birth_year: int = 0        # (a page loaded before then sends only the year)
    email: str = ""
    ref: str = ""              # the tracking link the visitor arrived by (?ref=), kept by the page until sign-up
    website: str = ""          # a field people never see: a bot that fills in every box fills this one too
    visitor: str = ""          # the id a logged-out page played the Daily Chart under: its game moves to the new account
    code: str = ""             # the code mailed to `email` (needed once mail works: the address is verified before the account exists)


class EmailIn(BaseModel):
    email: str


class CodeIn(BaseModel):
    code: str


class Forgot(BaseModel):
    name: str


class Recover(BaseModel):
    name: str
    code: str
    password: str


class AdminEmail(BaseModel):
    name: str
    action: str


class PasswordChange(BaseModel):
    new: str
    current: str = ""


class ResetPassword(BaseModel):
    name: str


# ---- accounts: sign-up, login and the limits around them (see accounts.py)
limits = Limiter()
hash_slots = asyncio.Semaphore(4)              # at most four password hashes at once: each uses 16 MB and some CPU


def client_ip(request):
    """The caller's address (see netutil.caller_address for when a forwarding header is believed)."""
    peer = request.client.host if request.client else "unknown"
    return caller_address(peer, request.headers, bool(engine.settings.get("trust_proxy", False)))


async def hashed(password):
    async with hash_slots:
        return await asyncio.get_running_loop().run_in_executor(pool, hash_password, password)


async def verified(password, record):
    async with hash_slots:
        return await asyncio.get_running_loop().run_in_executor(pool, verify_password, password, record or DUMMY_RECORD)


def too_many(seconds):
    return JSONResponse({"error": f"Too many attempts. Try again in {seconds} s."}, status_code=429,
                        headers={"Retry-After": str(seconds)})


def clean_ref(ref):
    """A tracking link's name (letters, digits, - and _, at most 40), lower case; anything else is no link."""
    ref = str(ref or "").strip().lower()
    return ref if re.fullmatch(r"[a-z0-9_-]{1,40}", ref) else None


@app.post("/api/join")
async def join(j: Join):
    """Name-only sign-up. Only available while `require_password` is off (tests, a closed friends-only game)."""
    if engine.settings.get("require_password", True):
        return JSONResponse({"error": "Create an account with a password"}, status_code=400)
    p, err = await run(engine.join, j.name)
    if not p:
        return JSONResponse({"error": err}, status_code=400)
    if p.ref is None:                                   # (joining again under the same name keeps the first link)
        p.ref = clean_ref(j.ref)
        await run(engine.note_invite, p)
    return {"token": p.token, "name": p.name}


@app.post("/api/register")
async def register(j: Register, request: Request):
    ip = client_ip(request)
    now = time.time()
    cap = int(engine.settings.get("signups_per_ip_hour", 5))
    if cap > 0 and limits.count(("signup", ip), 3600, now) >= cap:
        return too_many(limits.retry_after(("signup", ip), 3600, now))
    if j.website.strip():                                  # the hidden box was filled in: a bot (ROADMAP R6)
        limits.add(("signup", ip), now)
        logger.info("sign-up refused: the hidden field was filled in")
        return JSONResponse({"error": "Could not create the account"}, status_code=400)
    problem = password_problem(j.password, j.name)
    if problem:
        return JSONResponse({"error": problem}, status_code=400)
    problem = (engine.birth_date_problem(j.birth_date) if j.birth_date else           # not asked since 2026-11-26 (the owner):
               engine.birth_year_problem(j.birth_year) if j.birth_year else None)     # one that is sent is still checked
    if problem:
        return JSONResponse({"error": problem}, status_code=400)
    mode = engine.email_mode()
    need = bool(engine.settings.get("signup_email", True))        # an address is part of signing up (2026-10-25)
    addr = None
    verify = bool(engine.settings.get("signup_verify", mailer.configured))   # the address proved before the account exists (2026-10-31)
    if need or verify or (mode != "off" and (j.email.strip() or mode == "required")):     # check the address before the account exists
        addr, err = engine.email_check(j.email)
        if err:
            return JSONResponse({"error": err}, status_code=400)
        canon = canonical_email(addr)
        if canon in engine.email_owner or any(q.email and canonical_email(q.email) == canon for q in engine.players.values()):
            return JSONResponse({"error": "That email address is already used by another account"}, status_code=400)
    if verify:
        key = "@" + canonical_email(addr)          # (the code waits under the address, not an account: there is none yet)
        if not j.code.strip():                     # step 1: everything else is fine, so mail a code
            wait = await run(engine._mail_wait, "verify", key, key[1:])
            if wait:
                return {"need_code": True, "email_msg": f"We already sent a code to {mask_email(addr)}. You can ask for another in {wait} s."}
            if limits.count(("email-ip", ip), 3600, now) >= 12:
                return too_many(limits.retry_after(("email-ip", ip), 3600, now))
            if not mail_allowed(now):
                return JSONResponse({"error": "Mail is busy right now. Try again in a few minutes."}, status_code=503)
            limits.add(("email-ip", ip), now)
            code = await run(engine._issue_code, "verify", key, addr)
            mail_code(addr, code)
            return {"need_code": True, "email_msg": f"We sent a 6-digit code to {mask_email(addr)}"}
        ok, err = await run(engine._check_code, "verify", key, j.code)    # step 2: the code from the email
        if not ok:
            return JSONResponse({"error": err, "need_code": True}, status_code=400)
    record = await hashed(j.password)
    p, err = await run(engine.register, j.name, record, ip)
    if not p:
        return JSONResponse({"error": err}, status_code=400)
    p.ref = clean_ref(j.ref)
    await run(engine.note_invite, p)
    if j.visitor and engine.settings.get("daily_chart"):
        await run(engine.daily_claim, p, j.visitor)
    p.birth_date = j.birth_date.strip() or None
    p.birth_year = int(p.birth_date[:4]) if p.birth_date else int(j.birth_year) or None
    limits.add(("signup", ip), now)
    token = await run(engine.new_session, p, ip)
    out = {"token": token, "name": p.name}
    if addr and verify:
        p.email, p.email_verified = addr, True
        engine.email_owner[canonical_email(addr)] = p.token
        engine.mail_codes.pop("verify:@" + canonical_email(addr), None)
    elif addr:
        p.email, p.email_verified = addr, False      # kept from the start; verified from Profile once mail works
        if mode != "off":
            out.update(await start_verification(p, addr))
    await run(engine.save, False)                # an account must survive a crash: it has a password nobody can recreate
    return out


# ---- email: verifying an address and recovering a password (see accounts.py and mailer.py)
mailer = Mailer.from_env()
if mailer.configured:                           # with real mail, asking for an address makes sense: optional unless a setting says otherwise
    engine.default_email_mode = "optional"


def mail_allowed(now):
    """A ceiling on all mail the game sends in an hour, so abuse can't run up the mail bill or get the sender
    blacklisted."""
    cap = int(engine.settings.get("mail_per_hour", 200))
    return cap <= 0 or limits.count(("mail",), 3600, now) < cap


def send_mail(to, subject, body, headers=None):
    limits.add(("mail",), time.time())
    return mailer.send(to, subject, body, headers)


def minutes():
    return int(engine.settings.get("email_code_minutes", 15))


async def start_verification(p, addr):
    """Make a code for `addr` and mail it. Returns the fields the page needs: what to tell the player."""
    if not mail_allowed(time.time()):
        return {"email_msg": "Mail is busy right now. Open Profile in a few minutes and ask for the code again."}
    ok, msg, code, to, _ = await run(engine.email_begin, p, addr)
    if ok:
        mail_code(to, code)
    return {"email_msg": msg, "email_sent": bool(ok)}


def mail_code(to, code):
    send_mail(to, f"Your Meme Street code: {code}",
              f"Your Meme Street verification code is:\n\n    {code}\n\nIt works for {minutes()} minutes. Type it into the "
              "game to confirm this email address.\n\nIf you did not ask for this, ignore this email: nothing will "
              "change on any account.\n")


@app.post("/api/account/email")
async def account_email(b: EmailIn, request: Request, x_token: str = Header("")):
    """Add or change the account's email address: a code is mailed to it."""
    p = engine.player_for(x_token)
    if p is None:
        return JSONResponse({"error": "bad token"}, status_code=401)
    ip = client_ip(request)
    now = time.time()
    if limits.count(("email-ip", ip), 3600, now) >= 12:
        return too_many(limits.retry_after(("email-ip", ip), 3600, now))
    limits.add(("email-ip", ip), now)
    if engine.email_mode() == "off":
        return JSONResponse({"error": "Email is not used in this game"}, status_code=400)
    out = await start_verification(p, b.email)
    await run(engine.save, False)
    return {"ok": bool(out.get("email_sent")), "msg": out["email_msg"]}


@app.post("/api/account/email/resend")
async def account_email_resend(request: Request, x_token: str = Header("")):
    p = engine.player_for(x_token)
    if p is None:
        return JSONResponse({"error": "bad token"}, status_code=401)
    now = time.time()
    ip = client_ip(request)
    if limits.count(("email-ip", ip), 3600, now) >= 12:
        return too_many(limits.retry_after(("email-ip", ip), 3600, now))
    limits.add(("email-ip", ip), now)
    addr = p.email_pending or (p.email if not p.email_verified else None)
    if not addr:
        return {"ok": False, "msg": "There is no address waiting to be verified"}
    out = await start_verification(p, addr)
    return {"ok": bool(out.get("email_sent")), "msg": out["email_msg"]}


@app.post("/api/account/email/verify")
async def account_email_verify(b: CodeIn, x_token: str = Header("")):
    p = engine.player_for(x_token)
    if p is None:
        return JSONResponse({"error": "bad token"}, status_code=401)
    key = ("verify-fail", p.token)
    now = time.time()
    if limits.count(key, 900, now) >= 20:                  # (the code itself also dies after a few wrong tries)
        return too_many(limits.retry_after(key, 900, now))
    ok, msg = await run(engine.email_confirm, p, b.code)
    if not ok:
        limits.add(key, now)
    else:
        await run(engine.save, False)
    return {"ok": ok, "msg": msg}


@app.post("/api/account/forgot")
async def account_forgot(b: Forgot, request: Request):
    """A forgotten password. Always answers the same way, whether or not the name exists or has a verified address."""
    ip = client_ip(request)
    now = time.time()
    if limits.count(("forgot-ip", ip), 3600, now) >= 10:
        return too_many(limits.retry_after(("forgot-ip", ip), 3600, now))
    limits.add(("forgot-ip", ip), now)
    if mail_allowed(now):
        got = await run(engine.recovery_begin, b.name)
        if got:
            code, to = got
            send_mail(to, f"Meme Street password reset code: {code}",
                      f"Someone asked to reset the password of the Meme Street account \"{b.name.strip()}\".\n\n"
                      f"Your reset code is:\n\n    {code}\n\nIt works for {minutes()} minutes. Type it into the game "
                      "together with a new password.\n\nIf this was not you, ignore this email: your password stays "
                      "as it is.\n")
    return {"ok": True, "msg": "If that account has a verified email address, we have sent it a reset code."}


@app.post("/api/account/recover")
async def account_recover(b: Recover, request: Request):
    """Finish a password reset: the code from the email plus a new password. Logs the player in."""
    ip = client_ip(request)
    now = time.time()
    name_key, ip_key = ("recover-name", b.name.strip().lower()), ("recover-ip", ip)
    if limits.count(name_key, 900, now) >= 10:
        return too_many(limits.retry_after(name_key, 900, now))
    if limits.count(ip_key, 900, now) >= 30:
        return too_many(limits.retry_after(ip_key, 900, now))
    problem = password_problem(b.password, b.name)
    if problem:
        return JSONResponse({"error": problem}, status_code=400)
    record = await hashed(b.password)
    p, err = await run(engine.recovery_finish, b.name, b.code, record)
    if p is None:
        limits.add(name_key, now)
        limits.add(ip_key, now)
        return JSONResponse({"error": err}, status_code=400)
    token = await run(engine.new_session, p, ip)
    await run(engine.save, False)
    return {"ok": True, "token": token, "name": p.name, "msg": "Password changed. You are logged in."}


@app.post("/api/login")
async def login(j: Register, request: Request):
    ip = client_ip(request)
    now = time.time()
    name_key = ("fail-name", j.name.strip().lower())
    ip_key = ("fail-ip", ip)
    if limits.count(name_key, 900, now) >= int(engine.settings.get("login_fails_per_name", 5)):
        return too_many(limits.retry_after(name_key, 900, now))
    if limits.count(ip_key, 600, now) >= int(engine.settings.get("login_fails_per_ip", 20)):
        return too_many(limits.retry_after(ip_key, 600, now))
    token, record = await run(engine.password_record, j.name)
    ok = await verified(j.password, record)
    if not (token and ok):                       # one answer for "no such name" and "wrong password"
        limits.add(name_key, now)
        limits.add(ip_key, now)
        return JSONResponse({"error": "Wrong name or password"}, status_code=401)
    limits.clear(name_key)
    p = engine.by_token.get(token)
    if j.visitor and engine.settings.get("daily_chart"):          # (what this browser played without signing in: 2026-11-18)
        await run(engine.daily_claim, p, j.visitor)
    session = await run(engine.new_session, p, ip)
    return {"token": session, "name": p.name}


@app.post("/api/logout")
async def logout(x_token: str = Header("")):
    await run(engine.end_session, x_token or "")
    return {"ok": True}


@app.post("/api/account/password")
async def change_password(b: PasswordChange, x_token: str = Header("")):
    """Set a password (accounts from before passwords) or change it. Every other session ends and the answer carries
    a fresh session token for this browser, because an account's old permanent token stops working once it has a
    password."""
    p = engine.player_for(x_token)
    if p is None:
        return JSONResponse({"error": "bad token"}, status_code=401)
    key = ("fail-name", p.name.lower())
    now = time.time()
    if p.pw:
        if limits.count(key, 900, now) >= int(engine.settings.get("login_fails_per_name", 5)):
            return too_many(limits.retry_after(key, 900, now))
        if not await verified(b.current, p.pw):
            limits.add(key, now)
            return JSONResponse({"error": "The current password is not right"}, status_code=401)
    problem = password_problem(b.new, p.name)
    if problem:
        return JSONResponse({"error": problem}, status_code=400)
    record = await hashed(b.new)

    def apply():
        engine.set_password(p, record)
        engine.end_all_sessions(p)
        return engine.new_session(p)
    token = await run(apply)
    await run(engine.save, False)
    return {"ok": True, "token": token, "msg": "Password saved. Other devices have been logged out."}


@app.post("/api/account/logout_all")
async def logout_everywhere(x_token: str = Header("")):
    p = engine.player_for(x_token)
    if p is None:
        return JSONResponse({"error": "bad token"}, status_code=401)
    n = await run(engine.end_all_sessions, p, x_token)
    return {"ok": True, "msg": f"Logged out of {n} other device{'' if n == 1 else 's'}" if n else "There were no other devices logged in"}


def broadcast(text, audience=None, members_only=False):
    """Queue a message for every open connection, or only for the tokens in `audience` (a set of player keys).
    `members_only` leaves out logged-out visitors (chat is not for them)."""
    for conn in list(clients.values()):
        if not conn.remote and (audience is None or conn.token in audience) and not (members_only and conn.token == GUEST_KEY):
            conn.push(text)
    for link in list(gateways.values()):
        link.broadcast(text, audience, members_only)


def do_chat(p, text, channel, share):
    ok, msg, m = engine.post_chat(p, text, channel, share)
    return ok, msg, m, (engine.chat_audience(m) if m else None)


async def handle_message(conn, p, raw):
    """One message from a page. `conn` is where the answers go: the page's own websocket, or the stand-in the game
    keeps for a page that is connected through a gateway. The two behave alike from here on."""
    try:
        if len(raw) > 2000:
            return
        m = json.loads(raw)
        if not isinstance(m, dict):
            return
        kind = m.get("type")
        if p.guest and kind not in ("history", "company", "sync"):      # a logged-out visitor may only look
            conn.push(dumps({"type": "result", "ok": False, "msg": "Create an account or sign in to do that"}))
            return
        if kind == "trade":
            try:
                raw_amount = m.get("amount")
                amount = None if raw_amount in (None, "") else float(raw_amount)
                raw_lev = m.get("lev")
                ok, msg = await run(engine.trade, p, str(m.get("ticker")), str(m.get("side")),
                                    float(m.get("pct") or 0), amount, None if raw_lev in (None, "") else float(raw_lev))
            except (ValueError, TypeError):
                ok, msg = False, "Bad trade request"
            except Exception:
                logger.exception("trade failed")
                ok, msg = False, "Trade error"
            conn.push(dumps({"type": "result", "ok": ok, "msg": msg}))
        elif kind == "order":
            now = time.time()
            if now - conn.last_query.get("order", 0.0) < 0.2:
                conn.push(dumps({"type": "result", "ok": False, "msg": "Slow down a little"}))
                return
            conn.last_query["order"] = now
            try:
                action = str(m.get("action"))
                if action == "cancel":
                    ok, msg = await run(engine.cancel_order, p, m.get("id"))
                elif action == "exit":                     # the holdings page's Take profit / Stop-loss boxes
                    raw = m.get("trigger")
                    ok, msg = await run(engine.set_exit, p, str(m.get("ticker")), str(m.get("kind")),
                                        None if raw in (None, "") else float(raw))
                elif action == "bracket":
                    ok, msg = await run(engine.place_bracket, p, str(m.get("ticker")),
                                        float(m.get("take_profit")), float(m.get("stop_loss")))
                elif action == "place":
                    raw_amount = m.get("amount")
                    raw_pct = m.get("pct")
                    ok, msg = await run(engine.place_order, p, str(m.get("ticker")), str(m.get("kind")),
                                        float(m.get("trigger")),
                                        None if raw_pct in (None, "") else float(raw_pct),
                                        None if raw_amount in (None, "") else float(raw_amount))
                else:
                    ok, msg = False, "Unknown order action"
            except (ValueError, TypeError):
                ok, msg = False, "Bad order request"
            except Exception:
                logger.exception("order failed")
                ok, msg = False, "Order error"
            conn.push(dumps({"type": "result", "ok": ok, "msg": msg}))
        elif kind in ("history", "company"):
            now = time.time()
            if now - conn.last_query.get(kind, 0.0) < 0.2:  # lookups are heavier than trades
                return
            conn.last_query[kind] = now
            ticker = str(m.get("ticker", ""))
            if kind == "history":
                since = m.get("since")                    # a chart refreshing itself: only the candles from then on
                since = float(since) if isinstance(since, (int, float)) and not isinstance(since, bool) and math.isfinite(since) else None
                result = await run(engine.chart_for, ticker, str(m.get("period", "30s")), since)
            else:
                result = await run(engine.company_for, ticker)
            conn.push(dumps(result))
        elif kind == "chat":
            ok, msg, cm, audience = await run(do_chat, p, str(m.get("text", ""))[:600],
                                              str(m.get("channel", "global"))[:60], m.get("share"))
            if ok:
                broadcast(dumps({"type": "chat", "msg": cm}), audience, members_only=True)
            else:
                conn.push(dumps({"type": "chat_error", "msg": msg}))
        elif kind == "chat_report":
            ok, msg = await run(engine.report_chat, p, int(m.get("id", 0)))
            conn.push(dumps({"type": "result", "ok": ok, "msg": msg}))
            for mid in await run(engine.take_auto_deletes):       # enough reports removed it: tell every page
                broadcast(dumps({"type": "chat_delete", "id": mid}), members_only=True)
        elif kind == "chat_appeal":
            ok, msg = await run(engine.appeal, p, str(m.get("text", ""))[:600])
            conn.push(dumps({"type": "result", "ok": ok, "msg": msg}))
        elif kind == "sync":                               # the page noticed it missed updates
            now = time.time()
            if now - conn.last_query.get(kind, 0.0) >= 2.0:
                conn.last_query[kind] = now
                conn.push(await run(lambda: dumps(engine.init_for(p))))
    except (ValueError, TypeError, AttributeError) as e:
        logger.debug("ignored malformed websocket message: %r", e)
    except Exception:
        logger.exception("websocket message failed")


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket, token: str = ""):
    await ws.accept()
    p = engine.player_for(token) or engine.guest_for(token)
    if not p:
        await ws.send_text(dumps({"type": "error", "msg": "bad token"}))
        await ws.close()
        return
    conn = Conn(ws, p.token, clients)           # (the account's own key, never the session token)
    conn.push(await run(lambda: dumps(engine.init_for(p))))
    clients[ws] = conn
    conn.task = asyncio.create_task(conn.writer())
    try:
        while conn.alive:
            await handle_message(conn, p, await ws.receive_text())
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        conn.close()
        if conn.task:
            conn.task.cancel()


# ---- gateways: other processes that hold the websockets (see gateway.py)
class RemoteConn:
    """What the game keeps for a page that is connected to a gateway: the page's messages arrive over the gateway's
    link and are handled one at a time, in order, exactly as for a local websocket; answers go back over the link."""
    remote = True

    def __init__(self, link, cid, p):
        self.link, self.cid, self.p, self.token = link, cid, p, p.token
        self.inbox = deque()
        self.wake = asyncio.Event()
        self.last_query = {}
        self.alive = True
        self.counted = False                        # has it been added to its gateway's list of open pages yet?
        self.task = None

    @property
    def key(self):
        return (self.link.id, self.cid)

    def push(self, text):
        if self.alive:
            self.link.conn.push(dumps({"t": "to", "c": self.cid, "x": text}))

    def push_tick(self, text):
        pass

    def close(self, hang_up=False):
        if not self.alive:
            return
        self.alive = False
        self.wake.set()
        self.link.forget(self)
        if hang_up and self.link.alive:
            self.link.conn.push(dumps({"t": "hangup", "c": self.cid}))

    async def run(self):
        """First the page's `init`, then its messages in order, until it goes away."""
        try:
            init = await run(lambda: dumps(engine.init_for(self.p)))
            if not self.alive:
                return
            self.push(init)
            self.link.players[self.token] = self.link.players.get(self.token, 0) + 1
            self.counted = True
            self.link.conn.push(dumps({"t": "opened", "c": self.cid, "pk": self.token}))      # (after the init, and ticks only follow it)
            while self.alive:
                while self.inbox:
                    await handle_message(self, self.p, self.inbox.popleft())
                    if not self.alive:
                        return
                self.wake.clear()
                if not self.inbox:
                    await self.wake.wait()
        except asyncio.CancelledError:
            pass
        except Exception:
            logger.exception("gateway client failed")
            self.close(hang_up=True)


class GatewayLink:
    """One gateway process, connected over a websocket of its own."""
    _ids = 0

    def __init__(self, ws):
        GatewayLink._ids += 1
        self.id = GatewayLink._ids
        self.ws = ws
        self.conn = Conn(ws, "gateway")            # the writer: ordered messages, plus one slot for the latest tick
        self.conn.limit = 50000                    # (one link carries every page of a gateway, so its queue is deep)
        self.conns = {}                            # connection id -> RemoteConn
        self.players = {}                          # player key -> how many of its pages are open on this gateway
        self.alive = True

    def forget(self, rc):
        self.conns.pop(rc.cid, None)
        clients.pop(rc.key, None)
        if rc.counted:
            rc.counted = False
            n = self.players.get(rc.token, 0) - 1
            if n > 0:
                self.players[rc.token] = n
            else:
                self.players.pop(rc.token, None)

    def send_tick(self, base, mes, notes):
        """The shared part once, then each of this gateway's players' own part: the gateway joins them per page."""
        if not self.players:
            return
        rows = [f"{tok}\t{mes[tok]}" for tok in self.players if tok in mes]
        self.conn.push_tick("T\n" + base + "\n" + "\n".join(rows))
        for tok in self.players:
            if tok in notes:
                self.broadcast(dumps({"type": "notice", "msgs": notes[tok]}), {tok})

    def broadcast(self, text, audience, members_only=False):
        if audience is not None:
            audience = [tok for tok in audience if tok in self.players]
            if not audience:
                return
        self.conn.push(dumps({"t": "bc", "x": text, "aud": audience, "mo": members_only}))

    def open(self, cid, token):
        p = engine.player_for(token) or engine.guest_for(token)
        if p is None:
            self.conn.push(dumps({"t": "to", "c": cid, "x": dumps({"type": "error", "msg": "bad token"})}))
            self.conn.push(dumps({"t": "hangup", "c": cid}))
            return
        rc = RemoteConn(self, cid, p)
        self.conns[cid] = rc
        clients[rc.key] = rc
        rc.task = asyncio.create_task(rc.run())

    def message(self, cid, raw):
        rc = self.conns.get(cid)
        if rc is not None and isinstance(raw, str):
            rc.inbox.append(raw)
            rc.wake.set()

    def drop(self, cid):
        rc = self.conns.get(cid)
        if rc is not None:
            rc.close()
            if rc.task:
                rc.task.cancel()

    def lost(self):
        """The gateway went away: its pages go with it (they reconnect, through it or another gateway)."""
        self.alive = False
        for rc in list(self.conns.values()):
            self.drop(rc.cid)
        gateways.pop(self.id, None)
        self.conn.close()


async def http_for_gateway(msg):
    """Answer a page's ordinary request (sign-in, portfolio, admin...) for a gateway: the request is run through this
    server's own app, as if it had arrived directly."""
    path = str(msg.get("path", "/"))
    headers = [(str(k).lower().encode("latin-1"), str(v).encode("latin-1")) for k, v in dict(msg.get("headers", {})).items()]
    body = str(msg.get("body", "")).encode("utf-8")
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": str(msg.get("method", "GET")),
             "scheme": "http", "path": path, "raw_path": path.encode("utf-8"), "root_path": "",
             "query_string": str(msg.get("qs", "")).encode("latin-1"), "headers": headers,
             "client": ("127.0.0.1", 0), "server": ("127.0.0.1", 0)}
    sent, got = [], []
    state = {"body": body}

    async def receive():
        if state["body"] is not None:
            b, state["body"] = state["body"], None
            return {"type": "http.request", "body": b, "more_body": False}
        await asyncio.sleep(3600)
        return {"type": "http.disconnect"}

    async def send(message):
        if message["type"] == "http.response.start":
            sent.append((message["status"], [(k.decode("latin-1"), v.decode("latin-1")) for k, v in message.get("headers", [])]))
        elif message["type"] == "http.response.body":
            got.append(message.get("body", b""))

    try:
        await app(scope, receive, send)
    except Exception:
        logger.exception("gateway request failed")
        return {"t": "http_res", "id": msg.get("id"), "status": 500, "headers": [["content-type", "application/json"]],
                "body": '{"error":"server error"}'}
    status, hdrs = sent[0] if sent else (500, [])
    keep = [[k, v] for k, v in hdrs if k.lower() not in ("content-length", "server", "date", "connection")]
    return {"t": "http_res", "id": msg.get("id"), "status": status, "headers": keep,
            "body": b"".join(got).decode("utf-8", "replace")}


@app.websocket("/internal/gateway")
async def gateway_endpoint(ws: WebSocket, key: str = ""):
    """A gateway process connects here. Needs the shared CORE_KEY; with none set this door is shut."""
    await ws.accept()
    if not CORE_KEY or not secrets.compare_digest(key.encode("utf-8"), CORE_KEY.encode("utf-8")):
        await ws.close(code=1008)
        return
    link = GatewayLink(ws)
    gateways[link.id] = link
    link.conn.task = asyncio.create_task(link.conn.writer())
    logger.info("gateway %d connected", link.id)
    tasks = set()

    async def answer(m):
        link.conn.push(dumps(await http_for_gateway(m)))
    try:
        while link.alive:
            m = json.loads(await ws.receive_text())
            kind = m.get("t")
            if kind == "open":
                link.open(m["c"], str(m.get("token", "")))
            elif kind == "msg":
                link.message(m["c"], m.get("raw"))
            elif kind == "close":
                link.drop(m["c"])
            elif kind == "http":
                task = asyncio.create_task(answer(m))
                tasks.add(task)
                task.add_done_callback(tasks.discard)
    except (WebSocketDisconnect, RuntimeError, ValueError, KeyError):
        pass
    finally:
        logger.info("gateway %d gone", link.id)
        link.lost()
        for task in tasks:
            task.cancel()


class Transfer(BaseModel):
    name: str
    amount: float
    note: str = ""


ADMIN_MB_MAX = 1_000_000          # the most MB one admin action can add or take back (a guard against typos)


def admin_amount_problem(amount):
    if not (amount == amount and 0 < amount <= ADMIN_MB_MAX):       # (amount == amount is False for NaN)
        return f"Give an amount between 0 and {ADMIN_MB_MAX:,} MB"
    return None


def admin_ok(key):
    return bool(ADMIN_KEY) and secrets.compare_digest(key or "", ADMIN_KEY)


class DeletePlayer(BaseModel):
    name: str
    confirm: str = ""


@app.post("/api/admin/delete_player")
async def admin_delete_player(b: DeletePlayer, x_admin_key: str = Header("")):
    """Delete an account for good (`Engine.delete_player`). The name must be typed twice. A monthly pass is cancelled
    at the payment provider first, so nobody is charged for an account that is gone; if that fails, nothing is deleted."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    name = b.name.strip()
    if not name or b.confirm.strip().lower() != name.lower():
        return {"ok": False, "msg": "Type the player's name again to confirm"}

    def renewing(p):
        return [k for k, v in (p.subs or {}).items() if v.get("status") == "active"]

    p = await run(find_player, name)
    if p is None:
        return {"ok": False, "msg": "Unknown player"}
    for kind in await run(renewing, p):
        ok, msg, sub = await run(engine.cancel_subscription, p, kind)
        if sub and not await asyncio.get_running_loop().run_in_executor(pool, payments.cancel_subscription, sub):
            return {"ok": False, "msg": f"Could not cancel their monthly {kind.title()} at the payment provider; nothing was deleted. Try again."}
        if ok:
            await run(engine.mark_cancelled, p, kind)
    cash = await run(engine.delete_player, p)
    await run(engine.save, False)
    for conn in list(clients.values()):              # their open pages are logged out
        if conn.token == p.token:
            conn.close(hang_up=True)
    logger.warning("admin deleted the account %s (%.2f MB removed)", p.name, cash)
    return {"ok": True, "msg": f"Deleted {p.name} ({cash:,.2f} MB removed with it)"}


def find_player(name):
    return next((p for p in engine.players.values() if p.name.lower() == name.lower()), None)


@app.post("/api/admin/credit")
async def admin_credit(t: Transfer, x_admin_key: str = Header("")):
    """Credit MB to a player by hand: a correction or a gift (recorded with source `admin`; purchases go through the shop)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)

    bad = admin_amount_problem(t.amount)
    if bad:
        return JSONResponse({"error": bad}, status_code=400)

    def work():
        p = find_player(t.name)
        if not p:
            return None
        ok, msg = engine.credit(p, t.amount, source="admin")
        if ok:
            note = t.note.strip()[:200]
            engine._notify(p, f"An admin added {t.amount:,.2f} MB to your account" + (f": {note}" if note else "."))
        return ok, msg, p.cash, p.name
    got = await run(work)
    if got is None:
        return JSONResponse({"error": "unknown player"}, status_code=404)
    ok, msg, cash, name = got
    logger.info("admin credit %s %.2f: %s", name, t.amount, msg)
    return {"ok": ok, "msg": msg, "cash": cash}


@app.post("/api/admin/withdraw")
async def admin_withdraw(t: Transfer, x_admin_key: str = Header("")):
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)

    bad = admin_amount_problem(t.amount)
    if bad:
        return JSONResponse({"error": bad}, status_code=400)

    def work():
        p = find_player(t.name)
        if not p:
            return None
        ok, msg = engine.debit(p, t.amount)
        if ok:                                     # (counted against the admin source, so the sources still add up)
            p.mb_by_source["admin"] = p.mb_by_source.get("admin", 0.0) - t.amount
            note = t.note.strip()[:200]
            engine._notify(p, f"An admin removed {t.amount:,.2f} MB from your account" + (f": {note}" if note else "."))
        return ok, msg, p.cash, p.name
    got = await run(work)
    if got is None:
        return JSONResponse({"error": "unknown player"}, status_code=404)
    ok, msg, cash, name = got
    logger.info("admin withdraw %s %.2f: %s", name, t.amount, msg)
    return {"ok": ok, "msg": msg, "cash": cash}


# ------------------------------------------------------------------------------------------ players' own data
_last_call: dict = {}


def rate_ok(token, key, interval):
    """Lookups cost the server something; a page that asks faster than this gets a 429 instead."""
    now = time.monotonic()
    if len(_last_call) > 5000:
        _last_call.clear()
    k = (token, key)
    if now - _last_call.get(k, 0.0) < interval:
        return False
    _last_call[k] = now
    return True


async def with_player(x_token, key, fn, *args, interval=0.25):
    """Check the token, apply the rate limit, run `fn(player, *args)` under the engine lock."""
    p = engine.player_for(x_token or "")
    if not p:
        return JSONResponse({"error": "bad token"}, status_code=401)
    if not rate_ok(x_token, key, interval):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(fn, p, *args)


def acted(result):
    ok, msg = result
    return {"ok": ok, "msg": msg}


class Named(BaseModel):
    name: str


class Ident(BaseModel):
    id: str


class Flag(BaseModel):
    public: bool


class MsgId(BaseModel):
    id: int


class Mute(BaseModel):
    name: str
    seconds: float


@app.get("/api/portfolio")
async def portfolio(x_token: str = Header("")):
    """The player's equity curve, positions, realised and unrealised profit, fees, dividends and best/worst trades."""
    return await with_player(x_token, "portfolio", engine.portfolio_for)


@app.get("/api/history")
async def history(x_token: str = Header(""), limit: int = 100, before: int = 0, kind: str = "", ticker: str = ""):
    """The player's ledger entries, newest first. Page with `before` (the `seq` of the last entry received); `ticker`
    keeps one stock's (the chart's trade markers)."""
    kinds = [k for k in kind.split(",") if k] or None
    return await with_player(x_token, "history" + ("_tk" if ticker else ""), engine.history_for, limit, before or None,
                             kinds, ticker.upper()[:8] or None)


class Note(BaseModel):
    t: float
    text: str = ""


@app.post("/api/history/note")
async def history_note(b: Note, x_token: str = Header("")):
    """A note on one of your trades: the journal on the History page (§11). Empty text removes it."""
    res = await with_player(x_token, "history_note", engine.set_note, b.t, b.text, interval=0.3)
    return res if isinstance(res, JSONResponse) else acted(res)


# ---- the chart set-up kept per player (chartprefs.py): indicators, chart type, drawings
@app.get("/api/chart")
async def chart_get(x_token: str = Header("")):
    return await with_player(x_token, "chart_get", engine.chart_prefs)


@app.post("/api/chart")
async def chart_set(request: Request, x_token: str = Header("")):
    body = await request.body()
    if len(body) > 20000:
        return JSONResponse({"error": "Too much"}, status_code=413)
    try:
        d = json.loads(body or b"{}")
    except ValueError:
        return JSONResponse({"error": "Not JSON"}, status_code=400)
    res = await with_player(x_token, "chart_set", engine.set_chart_prefs, d, interval=0.5)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.get("/api/drawings/{ticker}")
async def drawings_get(ticker: str, x_token: str = Header("")):
    return await with_player(x_token, "draw_get", engine.drawings, ticker.upper()[:8])


@app.post("/api/drawings/{ticker}")
async def drawings_set(ticker: str, request: Request, x_token: str = Header("")):
    body = await request.body()
    if len(body) > 200000:
        return JSONResponse({"error": "Too much"}, status_code=413)
    try:
        d = json.loads(body or b"[]")
    except ValueError:
        return JSONResponse({"error": "Not JSON"}, status_code=400)
    res = await with_player(x_token, "draw_set", engine.set_drawings, ticker.upper()[:8], d, interval=0.5)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.get("/api/history.csv")
async def history_csv(x_token: str = Header("")):
    p = engine.player_for(x_token or "")
    if not p:
        return JSONResponse({"error": "bad token"}, status_code=401)
    if not rate_ok(x_token, "csv", 2.0):
        return JSONResponse({"error": "slow down"}, status_code=429)
    text = await run(engine.history_csv, p)
    return Response(text, media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="meme-street-{p.name}.csv"'})


# ------------------------------------------------------------------------------------------ the shop (economy.py, payments.py)
payments = Payments()


class Checkout(BaseModel):
    sku: str
    consent: bool = False                  # the card may be used, delivered at once so no 14-day cancellation
    adult: bool = False                    # (the same tick, from a page loaded before 2026-10-24)
    renew_ok: bool = False                 # a monthly pass: agreed that it renews every month until cancelled


class BirthDate(BaseModel):
    date: str


@app.post("/api/account/birth_date")
async def set_birth_date(b: BirthDate, x_token: str = Header("")):
    """An account from before dates of birth were asked at sign-up gives it once."""
    res = await with_player(x_token, "birth_date", engine.set_birth_date, b.date[:10], interval=1.0)
    return res if isinstance(res, JSONResponse) else acted(res)


class CancelSub(BaseModel):
    kind: str


class TestPay(BaseModel):
    order: str
    action: str = "pay"


def shop_view(p):
    out = engine.economy_view(p) if p is not None else engine.economy_view_guest()
    out.update({"selling": payments.selling, "mode": payments.mode})
    return out


@app.get("/api/shop")
async def shop(x_token: str = Header("")):
    """The shop page: prices, Pro status, the age and spending rules, past purchases and the free restart. A visitor
    without an account gets the prices alone (2026-11-07, ROADMAP M10)."""
    if not engine.player_for(x_token or ""):
        return await run(shop_view, None)
    return await with_player(x_token, "shop", shop_view)


@app.post("/api/shop/checkout")
async def shop_checkout(b: Checkout, x_token: str = Header("")):
    """Start a purchase: make an order, then send the buyer to the payment page (or the test checkout)."""
    if not payments.selling:
        return JSONResponse({"error": "The shop is not open yet"}, status_code=400)

    def work(p):
        order, err = engine.create_order(p, b.sku, payments.mode, b.consent or b.adult, b.renew_ok)
        return order, err
    res = await with_player(x_token, "checkout", work, interval=1.0)
    if isinstance(res, JSONResponse):
        return res
    order, err = res
    if not order:
        return JSONResponse({"error": err}, status_code=400)
    item = engine._sku(order["sku"])
    name = (f"{order['mb']:,} MB" if order["kind"] == "package" else f"Meme Street {order['kind'].title()}, monthly" if order.get("renews")
            else f"Meme Street {order['kind'].title()}, {'1 year' if order['days'] == 365 else str(order['days']) + ' days'}")
    if item and item.get("deal"):
        name += " (New Launch Deal)"
    url, ref, err = await asyncio.get_running_loop().run_in_executor(pool, payments.checkout, order, name)
    if not url:
        await run(lambda: engine.shop_orders[order["id"]].update(status="failed"))
        return JSONResponse({"error": err}, status_code=502)
    if ref:
        await run(lambda: engine.shop_orders[order["id"]].update(provider_ref=ref))
    return {"url": url, "order": order["id"], "price": item["price"]}


@app.get("/api/shop/order/{oid}")
async def shop_order(oid: str, x_token: str = Header("")):
    def work(p):
        o = engine.shop_orders.get(oid)
        if o is None or o["token"] != p.token:
            return JSONResponse({"error": "unknown order"}, status_code=404)
        item = engine._sku(o["sku"]) or {}
        return {"id": o["id"], "sku": o["sku"], "kind": o["kind"], "mb": o["mb"], "days": o["days"], "status": o["status"],
                "price": item.get("price"), "mode": payments.mode}
    return await with_player(x_token, "order", work)


@app.post("/api/shop/test_pay")
async def shop_test_pay(b: TestPay, x_token: str = Header("")):
    """The pretend checkout (PAYMENTS=test only): the buyer presses Pay or Cancel on our own page."""
    if payments.mode != "test":
        return JSONResponse({"error": "not available"}, status_code=404)

    def work(p):
        o = engine.shop_orders.get(b.order)
        if o is None or o["token"] != p.token:
            return JSONResponse({"error": "unknown order"}, status_code=404)
        if b.action == "cancel":
            if o["status"] == "pending":
                o["status"] = "cancelled"
            return {"ok": True, "msg": "Cancelled: nothing was charged"}
        ok, msg = engine.complete_order(b.order, provider_ref="test")
        return {"ok": ok, "msg": msg}
    res = await with_player(x_token, "testpay", work, interval=0.5)
    if isinstance(res, dict) and res.get("ok"):
        await run(engine.save, False)                  # a purchase must survive a crash (the ledger has it too)
        await send_receipt(b.order)
    return res


async def send_receipt(oid):
    """Email the buyer a receipt, when real mail is set up and their address is verified (ROADMAP R3)."""
    if not mailer.configured or not mail_allowed(time.time()):
        return
    r = await run(engine.receipt, oid)
    if r:
        send_mail(*r)


async def cancel_duplicate(oid):
    """A second monthly pass of one kind (economy.complete_order marks it): cancel it at Stripe, so the player is not
    billed every month for a subscription the shop cannot see or cancel."""
    o = engine.shop_orders.get(oid) or {}
    sub = o.get("duplicate_sub")
    if isinstance(sub, str) and sub:
        ok = await asyncio.get_running_loop().run_in_executor(pool, payments.cancel_subscription, sub)
        logger.warning("order %s was a second monthly pass: cancelled at Stripe: %s", oid, ok)


async def check_payments(days=3):
    """The daily payment check (ROADMAP O7): ask Stripe for every checkout paid in the last few days and complete any
    order whose webhook never arrived. Returns the report (also kept for the admin page)."""
    loop = asyncio.get_running_loop()
    found = await loop.run_in_executor(pool, payments.paid_sessions, time.time() - days * 86400)
    renewals = await loop.run_in_executor(pool, payments.paid_invoices, time.time() - days * 86400)
    if found is None or renewals is None:
        report = {"at": time.time(), "checked": 0, "fixed": [], "problems": [], "error": "Stripe could not be reached"}
        await run(lambda: setattr(engine, "pay_check", report))
        return report
    report = await run(engine.reconcile_paid, found, renewals)
    if report["fixed"]:
        logger.warning("payment check completed %d order(s) the webhook missed", len(report["fixed"]))
        await run(engine.save, False)
        for f in report["fixed"]:
            await send_receipt(f["order"])
            await cancel_duplicate(f["order"])
    if report["problems"]:
        logger.warning("payment check: %d paid checkout(s) could not be completed: %s", len(report["problems"]), report["problems"])
    return report


REMIND_FROM = "Meme Street Game"                   # the sender's name on the reminder (the owner, 2026-11-10)


async def send_daily_reminders():
    """The Daily Chart reminder email (daily.py): whoever opted in and has not had today's yet, within the hourly cap."""
    if not mail_allowed(time.time()):
        return 0
    site = os.environ.get("SITE_URL", "https://memestreet.net").rstrip("/")
    sender = formataddr((REMIND_FROM, parseaddr(mailer.sender)[1]))
    items = await run(engine.daily_reminders, site)
    for to, subject, body, link in items:
        send_mail(to, subject, body, {"From": sender, "List-Unsubscribe": f"<{link}>",
                                      "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"})
    return len(items)


async def daily_remind_loop():
    while True:
        await asyncio.sleep(600)                       # every ten minutes: the first run after a new chart sends the day's
        try:
            await send_daily_reminders()
        except Exception:
            logger.exception("daily reminders failed")


class Remind(BaseModel):
    on: bool


@app.post("/api/daily/remind")
async def daily_remind(b: Remind, x_token: str = Header("")):
    """Opt in to (or out of) the Daily Chart reminder email; a confirmed address only."""
    return await with_player(x_token, "remind", engine.daily_remind_set, b.on)


@app.api_route("/api/unsub", methods=["GET", "POST"])
async def unsubscribe(t: str = ""):
    """The one-click link in every reminder (GET from the email, POST from a mail app's unsubscribe button)."""
    ok = await run(engine.daily_unsubscribe, t[:64])
    msg = "Done: you won't get the Daily Chart email any more." if ok else "That link is not valid any more."
    return HTMLResponse("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Meme Street</title>"
                        f"<p style='font:16px system-ui;max-width:520px;margin:40px auto;padding:0 16px'>{msg} "
                        "<a href='/daily'>Today's chart</a></p>", headers={"Cache-Control": "no-store"})


async def payment_check_loop():
    while True:
        await asyncio.sleep(600)                       # (not at start-up: give the webhook a moment first)
        if payments.mode == "stripe":
            try:
                await check_payments()
            except Exception:
                logger.exception("payment check failed")
        await asyncio.sleep(6 * 3600 - 600)            # four times a day


@app.post("/api/shop/stripe/webhook")
async def stripe_webhook(request: Request):
    """Stripe tells us a checkout was paid. Only a correctly signed, recent event completes an order, and completing
    the same order twice does nothing, so Stripe's retries are safe."""
    if payments.mode != "stripe":
        return JSONResponse({"error": "not available"}, status_code=404)
    body = await request.body()
    event = payments.verify_stripe(body, request.headers.get("stripe-signature", ""))
    if event is None:                                  # (a wrong signing secret, or the header lost on the way, shows here)
        logger.warning("stripe webhook refused: %s signature", "a bad" if request.headers.get("stripe-signature") else "no")
        return JSONResponse({"error": "bad signature"}, status_code=400)
    paid = payments.paid_order(event)
    if paid:
        oid, ref, amount, sub = paid
        ok, msg = await run(engine.complete_order, oid, ref, amount, sub)
        logger.info("stripe webhook: order %s: %s", oid, msg)
        if ok and msg != "Already completed":
            await run(engine.save, False)
            await send_receipt(oid)
            await cancel_duplicate(oid)
    renewed = payments.renewal(event)
    if renewed:                                        # a later month of a monthly pass
        sub, inv, amount = renewed
        ok, msg = await run(engine.renew_by_provider, sub, inv, amount)
        logger.info("stripe webhook: subscription %s, invoice %s: %s", sub, inv, msg)
        if ok:
            await run(engine.save, False)
            await send_receipt("renew-" + str(inv)[:60])
    gone = payments.ended(event)
    if gone:
        await run(engine.end_subscription, gone)
    return {"received": True}


@app.post("/api/shop/cancel")
async def shop_cancel(b: CancelSub, x_token: str = Header("")):
    """Cancel a monthly pass: no more payments, and it stays on to the end of the month already paid."""
    res = await with_player(x_token, "cancel", lambda p: (p, *engine.cancel_subscription(p, b.kind[:10])), interval=1.0)
    if isinstance(res, JSONResponse):
        return res
    p, ok, msg, sub = res
    if not ok:
        return {"ok": False, "msg": msg}
    if sub and not await asyncio.get_running_loop().run_in_executor(pool, payments.cancel_subscription, sub):
        return {"ok": False, "msg": "The payment provider could not be reached: please try again in a minute"}
    ok, msg = await run(engine.mark_cancelled, p, b.kind[:10])
    await run(engine.save, False)
    return {"ok": ok, "msg": msg}


@app.post("/api/restart")
async def claim_restart(x_token: str = Header("")):
    """The free restart for an account that has run out (economy.py)."""
    res = await with_player(x_token, "restart", engine.claim_restart, interval=1.0)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.post("/api/close_all")
async def close_all(x_token: str = Header("")):
    """Close every open position at the market price (sell the longs, cover the shorts), as ordinary trades."""
    def work(p):
        done, failed = 0, []
        for tk, sh in list(p.hold.items()):
            p.last_trade.pop(tk, None)                    # (one deliberate click: the per-stock cooldown does not apply)
            ok, msg = engine.trade(p, tk, "sell" if sh > 0 else "buy", 1.0)
            if ok:
                done += 1
            else:
                failed.append(f"{tk}: {msg}")
        for pos in list(p.opts):                          # options are sold back at the bid
            p.last_trade.pop("opt:" + pos["tk"], None)
            ok, msg = engine.sell_option(p, pos["id"], 1.0)
            if ok:
                done += 1
            else:
                failed.append(f"{pos['tk']} option: {msg}")
        return {"ok": not failed, "closed": done, "msg": f"Closed {done} position{'' if done == 1 else 's'}" + ("; " + "; ".join(failed) if failed else "")}
    return await with_player(x_token, "close_all", work, interval=1.0)


@app.get("/api/me")
async def me(x_token: str = Header("")):
    """Achievements, who you follow, your account and your ranks."""
    return await with_player(x_token, "me", engine.me_for)


@app.get("/api/boards")
async def boards(x_token: str = Header(""), x_visitor: str = Header("")):
    """The season, risk-adjusted and all-time leaderboards. A visitor without an account sees them too (2026-11-10)."""
    if not x_token:
        if not rate_ok("v:" + x_visitor[:40], "boards", 0.25):
            return JSONResponse({"error": "slow down"}, status_code=429)
        return await run(engine.boards_for, None)
    return await with_player(x_token, "boards", engine.boards_for)


@app.get("/api/profile/{name}")
async def profile(name: str, x_token: str = Header(""), x_visitor: str = Header("")):
    """Another player's profile. Their results and (delayed) holdings are only included if they made them public. A
    visitor without an account sees what any other player would (2026-11-10)."""
    if not x_token:
        if not rate_ok("v:" + x_visitor[:40], "profile", 0.25):
            return JSONResponse({"error": "slow down"}, status_code=429)
        res = await run(engine.public_profile, name, None)
    else:
        res = await with_player(x_token, "profile", lambda p, n: engine.public_profile(n, p), name)
    if res is None:
        return JSONResponse({"error": "no such player"}, status_code=404)
    return res


@app.get("/api/following")
async def following(x_token: str = Header("")):
    return await with_player(x_token, "following", engine.following_for)


@app.post("/api/follow")
async def follow(b: Named, x_token: str = Header("")):
    res = await with_player(x_token, "follow", engine.follow, b.name, interval=0.3)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.post("/api/unfollow")
async def unfollow(b: Named, x_token: str = Header("")):
    res = await with_player(x_token, "follow", engine.unfollow, b.name, interval=0.3)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.post("/api/public")
async def set_public(b: Flag, x_token: str = Header("")):
    res = await with_player(x_token, "public", engine.set_public, b.public, interval=0.5)
    return res if isinstance(res, JSONResponse) else acted(res)


# ------------------------------------------------------------------------------------------ just the Daily
# What memestreet.net still answers since the rest of it was retired (the owner, 2026-11-18: "route the daily to
# memestreet.net. that's ALL there should be"): the Daily, signing up and in, the account's email and password, the
# reminder's unsubscribe link, the payment provider's webhook (a late refund still lands) and the admin API.
DAILY_API = ("/api/daily", "/api/auth_mode", "/api/register", "/api/login", "/api/logout", "/api/account/", "/api/admin/",
             "/api/health", "/api/unsub", "/api/shop/stripe/webhook")


@app.middleware("http")
async def just_the_daily(request: Request, call_next):
    """With DAILY_ONLY, every other /api/ address answers 410 (gone); the pages are pages.py's to redirect."""
    path = request.url.path
    if DAILY_ONLY and path.startswith("/api/") and not path.startswith(DAILY_API):
        return JSONResponse({"error": "Meme Street is the Daily now: memestreet.net"}, status_code=410)
    return await call_next(request)


# ------------------------------------------------------------------------------------------ admin
@app.middleware("http")
async def guard_admin(request: Request, call_next):
    """Wrong admin keys are counted per address: ADMIN_FAIL_LIMIT of them in ADMIN_FAIL_WINDOW seconds locks that address out
    of the admin interface (even with the right key) until the oldest has aged out. Every wrong key and lock-out is listed on
    the admin page. Only /api/admin/ is affected."""
    if not request.url.path.startswith("/api/admin/"):
        return await call_next(request)
    addr, now = client_ip(request), time.time()
    q = admin_fails.setdefault(addr, deque())
    while q and now - q[0] > ADMIN_FAIL_WINDOW:
        q.popleft()
    if len(q) >= ADMIN_FAIL_LIMIT:
        admin_log.append({"t": now, "addr": addr, "what": "locked out", "path": request.url.path})
        wait = int(ADMIN_FAIL_WINDOW - (now - q[0])) + 1
        return JSONResponse({"error": f"too many wrong keys: try again in {wait} s"}, status_code=429)
    response = await call_next(request)
    if response.status_code == 403:
        q.append(now)
        admin_log.append({"t": now, "addr": addr, "what": "wrong key", "path": request.url.path})
    if not q:
        admin_fails.pop(addr, None)
    return response


def memory_mb():
    """How much memory this process uses, or None where that cannot be read."""
    try:
        with open("/proc/self/status") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) / 1024
    except OSError:
        pass
    try:                                                   # Windows
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                        ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                        ("PeakPagefileUsage", ctypes.c_size_t)]
        c = Counters()
        c.cb = ctypes.sizeof(c)
        ctypes.windll.kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(c), c.cb):
            return c.WorkingSetSize / 1048576
    except Exception:
        pass
    return None


def ops_info():
    """The machine and the files: uptime, memory, free disk, the sizes of the save and the ledger, when the game last saved
    and when the newest backup was made (the folder the backup job writes to; BACKUP_DIR overrides it)."""
    size = lambda name: (os.path.getsize(os.path.join(paths.DATA, name)) / 1048576) if os.path.exists(os.path.join(paths.DATA, name)) else 0.0
    try:
        disk = shutil.disk_usage(paths.DATA)
        disk_free_gb, disk_free_pct = disk.free / 1e9, 100.0 * disk.free / disk.total
    except OSError:
        disk_free_gb = disk_free_pct = None
    folder = os.environ.get("BACKUP_DIR", "/var/backups/memestreet")
    backup = {"folder": folder, "found": os.path.isdir(folder), "age_s": None, "copies": 0}
    if backup["found"]:
        subs = [os.path.join(folder, d) for d in os.listdir(folder)]
        subs = [d for d in subs if os.path.isdir(d)]
        backup["copies"] = len(subs)
        if subs:
            backup["age_s"] = time.time() - max(os.path.getmtime(d) for d in subs)
    saved = engine.last_saved_at
    return {"uptime_s": time.time() - STARTED, "memory_mb": memory_mb(), "cpu_seconds": time.process_time(),
            "disk_free_gb": disk_free_gb, "disk_free_pct": disk_free_pct, "state_mb": size("state.json"),
            "charts_mb": size("state.charts.json"), "ledger_mb": size("ledger.db"),
            "saved_ago_s": (time.time() - saved) if saved else None, "backup": backup, "python": sys.version.split()[0]}


# ------------------------------------------------------------------------------------------ learning (learning.py)
class TestAnswer(BaseModel):
    id: str
    choice: int
    lesson: str | None = None        # the lesson this test is an exercise of, and the index of its block
    i: int | None = None
    review: bool = False             # a review answer: remembered, a little XP, never a pass (§10.10)


def learner(x_token):
    """The player behind a token, or None for a visitor: the Learn page works without an account."""
    p = engine.player_for(x_token) if x_token else None
    return None if p is None or getattr(p, "guest", False) else p


def learn_slow(request, x_token, key, interval):
    return not rate_ok(x_token or client_ip(request), key, interval)


@app.get("/api/learn")
async def learn(request: Request, x_token: str = Header("")):
    """The curriculum (with which lessons the player has passed), the chart tests with the player's scores, and the
    challenges when they are on. Public."""
    if learn_slow(request, x_token, "learn", 0.25):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(engine.lessons_view, learner(x_token))


@app.get("/api/learn/lesson/{lesson_id}")
async def learn_lesson(lesson_id: str, x_token: str = Header("")):
    """One lesson to read; a player who opens it has read it. Public: visitors can read the lessons too."""
    data = await run(engine.lesson, lesson_id, learner(x_token))
    return data if data else JSONResponse({"error": "unknown lesson"}, status_code=404)


@app.get("/api/learn/test")
async def learn_test(request: Request, kind: str = "any", example: int = 0, opt: str = "", x_token: str = Header("")):
    """A chart test on a real game chart: the question (answer it with POST), or with `example=1` a lesson's example,
    answer included. Public."""
    if learn_slow(request, x_token, "example" if example else "test", 0.3):     # (a lesson loads one of each at once)
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(engine.drill_example if example else engine.drill_new, kind, (opt[:16].lower() or None))


@app.get("/api/reel/stock/{ticker}")
async def reel_stock(ticker: str, request: Request, tf: str = "1h"):
    """A company and its newest candles, for the reel generator (learning.py `reel_stock`). Public."""
    if learn_slow(request, "", "reel_stock", 0.3):
        return JSONResponse({"error": "slow down"}, status_code=429)
    d = await run(engine.reel_stock, ticker.upper()[:8], tf)
    return d if d else JSONResponse({"error": "unknown stock"}, status_code=404)


@app.post("/api/learn/test")
async def learn_test_answer(b: TestAnswer, request: Request, x_token: str = Header("")):
    """Mark a chart test: right or wrong, the candles that came next, and the player's score for the kind. With `lesson`
    and `i` it is one of that lesson's exercises (§10.10)."""
    if learn_slow(request, x_token, "test_answer", 0.3):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(engine.drill_answer, learner(x_token), b.id, b.choice, b.lesson, b.i, b.review)


class LessonAnswer(BaseModel):
    lesson: str
    i: int
    choice: float                        # a slot for a multiple-choice question, a number for a number question
    review: bool = False


class Placement(BaseModel):
    answers: list = []
    skip: bool = False            # "Start from the beginning": the path shows from now on (rubric v2 A1)


class Goal(BaseModel):
    goal: int


@app.post("/api/learn/goal")
async def learn_goal(b: Goal, x_token: str = Header("")):
    """Pick the daily XP goal: 20, 50 or 100 (§10.10)."""
    res = await with_player(x_token, "learn_goal", engine.set_goal, b.goal, interval=0.5)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.get("/api/learn/review")
async def learn_review(request: Request, x_token: str = Header("")):
    """A review session for the player's weak skills (§10.10): questions from the units missed most and the chart-test
    kinds missed most."""
    if learn_slow(request, x_token, "review", 0.5):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(engine.review_new, learner(x_token))


@app.get("/api/learn/league")
async def learn_league(request: Request, x_token: str = Header("")):
    """This week's learners by XP (§10.10), with the viewer's rank. Public."""
    if learn_slow(request, x_token, "league", 0.5):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(engine.league, learner(x_token))


@app.get("/api/learn/placement")
async def learn_placement(request: Request, x_token: str = Header("")):
    """The placement test: one question per unit, in order, without answers (§10.10). Public."""
    if learn_slow(request, x_token, "placement", 0.5):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(engine.placement_new, learner(x_token))


@app.post("/api/learn/placement")
async def learn_placement_grade(b: Placement, request: Request, x_token: str = Header("")):
    """Grade the placement test: each answer marked, the units known, where the path starts; a player's known units
    are marked passed."""
    if learn_slow(request, x_token, "placement_grade", 0.5):
        return JSONResponse({"error": "slow down"}, status_code=429)
    if b.skip:
        return await run(engine.placement_skip, learner(x_token))
    return await run(engine.placement_grade, learner(x_token), b.answers[:20])


@app.post("/api/learn/answer")
async def learn_answer(b: LessonAnswer, request: Request, x_token: str = Header("")):
    """Answer a lesson's question: right or wrong, the right answer and why; a player's first answer earns XP and may
    pass the lesson (§10.10). Public: a visitor's answer is marked and forgotten."""
    if learn_slow(request, x_token, "learn_answer", 0.2):
        return JSONResponse({"error": "slow down"}, status_code=429)
    choice = int(b.choice) if float(b.choice).is_integer() and 0 <= b.choice <= 8 else b.choice
    return await run(engine.learn_answer, learner(x_token), b.lesson, b.i, choice, b.review)


class OptionBuy(BaseModel):
    ticker: str
    kind: str
    strike: float
    expiry: float
    contracts: float | None = None       # whole contracts of 100 shares (or `amount` MB: as many as it buys)
    amount: float | None = None


class OptionSell(BaseModel):
    id: str
    contracts: float | None = None       # whole contracts, or `fraction` of the position (1: all of it)
    fraction: float = 1.0


@app.get("/api/options/{ticker}")
async def option_chain(ticker: str, exp: float | None = None):
    """One expiry of a stock's option chain (options.py): the strikes nearest the price with each call's and put's bid,
    ask, implied volatility, Greeks and open interest. Public, like the prices; the page asks every second."""
    return await run(engine.option_chain, ticker.upper()[:12], exp)


@app.post("/api/options/buy")
async def option_buy(b: OptionBuy, x_token: str = Header("")):
    res = await with_player(x_token, "opt_buy", engine.buy_option, b.ticker.upper()[:12], b.kind, b.strike, b.expiry,
                            b.amount, b.contracts, interval=0.5)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.post("/api/options/sell")
async def option_sell(b: OptionSell, x_token: str = Header("")):
    res = await with_player(x_token, "opt_sell", engine.sell_option, b.id[:20], b.fraction, b.contracts,
                            interval=0.5)
    return res if isinstance(res, JSONResponse) else acted(res)


def daily_on():
    """The Daily Chart is archived (since 2026-10-24): its code is kept, but its endpoints answer only when the
    `daily_chart` setting is on."""
    if not engine.settings.get("daily_chart"):
        raise HTTPException(404, "not available")


class DailyTrade(BaseModel):
    side: str
    pct: float


VISITOR_RE = re.compile(r"[A-Za-z0-9_-]{16,40}")


async def daily_player(x_token, x_visitor, key, fn, *args, interval=0.25):
    """`with_player`, but a logged-out page may play too, as a visitor: the id its browser made (`X-Visitor`) keeps
    its game apart, off the board, until it signs up (`daily_claim`; 2026-11-01)."""
    if x_token or not VISITOR_RE.fullmatch(x_visitor or ""):
        return await with_player(x_token, key, fn, *args, interval=interval)
    v = SimpleNamespace(token="v:" + x_visitor, name="You", visitor=True)
    if not rate_ok(v.token, key, interval):
        return JSONResponse({"error": "slow down"}, status_code=429)
    return await run(fn, v, *args)


@app.get("/api/daily", dependencies=[Depends(daily_on)])
async def daily_view(x_token: str = Header(""), x_visitor: str = Header("")):
    """The Daily Chart (daily.py): today's board, the last days' winners, and the player's game if they have one."""
    return await daily_player(x_token, x_visitor, "daily", engine.daily_view, interval=0.2)


class DailyStart(BaseModel):
    ref: str = ""             # the tracking link the page was first opened by (?ref=), counted on the admin page


class DailyEvent(BaseModel):
    kind: str


@app.post("/api/daily/start", dependencies=[Depends(daily_on)])
async def daily_start(request: Request, b: DailyStart | None = None, x_token: str = Header(""), x_visitor: str = Header("")):
    if not x_token:                                    # visitors: some games a day from one address, so a new browser id is no free retry
        ip, now = client_ip(request), time.time()      # (200 since 2026-12-21: a school or a phone network shares one address, and player 21 was turned away)
        if limits.count(("daily-visit", ip), 86400, now) >= int(engine.settings.get("daily_visits_per_ip", 200)):
            return {"error": "Create a free account to play today's chart", "need_account": True}
        limits.add(("daily-visit", ip), now)
    return await daily_player(x_token, x_visitor, "daily_start", engine.daily_start, (b.ref if b else "")[:40], interval=1.0)


@app.post("/api/daily/event", dependencies=[Depends(daily_on)])
async def daily_event(b: DailyEvent, x_token: str = Header(""), x_visitor: str = Header("")):
    """A share, a story picture, a challenge link, the sign-up box opened, an archive replay or the help: counted."""
    return await daily_player(x_token, x_visitor, "daily_event", engine.daily_event, b.kind[:20], interval=0.5)


@app.get("/api/daily/history", dependencies=[Depends(daily_on)])
async def daily_history(x_token: str = Header(""), x_visitor: str = Header("")):
    """A member's every game (visitors are asked to make an account)."""
    return await daily_player(x_token, x_visitor, "daily_history", engine.daily_history, interval=0.5)


@app.get("/api/daily/archive", dependencies=[Depends(daily_on)])
async def daily_archive(x_token: str = Header(""), x_visitor: str = Header("")):
    """The past days a member can replay."""
    return await daily_player(x_token, x_visitor, "daily_archive", engine.daily_archive, interval=0.5)


@app.get("/api/daily/past/{number}", dependencies=[Depends(daily_on)])
async def daily_past(number: int, x_token: str = Header(""), x_visitor: str = Header("")):
    """A past day's whole chart and its reveal, for a member's practice replay."""
    return await daily_player(x_token, x_visitor, "daily_past", engine.daily_past, number, interval=0.5)


@app.get("/api/daily/state", dependencies=[Depends(daily_on)])
async def daily_state(since: int = 0, x_token: str = Header(""), x_visitor: str = Header("")):
    """The candles shown so far (from `since`), the cash, the shares and the time left; never a candle still to come."""
    return await daily_player(x_token, x_visitor, "daily_state", engine.daily_poll, since, interval=0.2)


@app.post("/api/daily/trade", dependencies=[Depends(daily_on)])
async def daily_trade(b: DailyTrade, x_token: str = Header(""), x_visitor: str = Header("")):
    return await daily_player(x_token, x_visitor, "daily_trade", engine.daily_trade, b.side[:8], b.pct, interval=0.15)


class BotSave(BaseModel):
    bot: dict


class BotToggle(BaseModel):
    id: str
    on: bool


class BotTest(BaseModel):
    bot: dict
    ticker: str
    timeframe: str = ""
    bars: int = 500
    cash: float = 10000.0


@app.get("/api/bots")
async def bots_list(x_token: str = Header("")):
    """The player's trading bots (Expert, bots.py), with what the rule language offers."""
    return await with_player(x_token, "bots", engine.bots_view)


@app.post("/api/bots/save")
async def bots_save(b: BotSave, x_token: str = Header("")):
    def work(p):
        ok, msg, bid = engine.save_bot(p, b.bot)
        return {"ok": ok, "msg": msg, "id": bid}
    return await with_player(x_token, "bot_save", work, interval=0.5)


@app.post("/api/bots/toggle")
async def bots_toggle(b: BotToggle, x_token: str = Header("")):
    res = await with_player(x_token, "bot_toggle", engine.toggle_bot, b.id[:20], b.on, interval=0.3)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.post("/api/bots/delete")
async def bots_delete(b: Ident, x_token: str = Header("")):
    res = await with_player(x_token, "bot_delete", engine.delete_bot, b.id[:20], interval=0.3)
    return res if isinstance(res, JSONResponse) else acted(res)


@app.post("/api/bots/backtest")
async def bots_backtest(b: BotTest, x_token: str = Header("")):
    """Run a bot over a stock's past candles. The inputs are gathered under the game's lock; the simulation runs in a
    worker thread without it, so a long backtest never holds up the game."""
    res = await with_player(x_token, "backtest", engine.backtest_inputs, b.bot, b.ticker.upper()[:12], b.timeframe,
                            b.bars, b.cash, interval=3.0)
    if isinstance(res, JSONResponse) or "error" in res:
        return res
    try:
        return await asyncio.get_running_loop().run_in_executor(pool, lambda: botlib.run_backtest(**res))
    except botlib.RuleError as e:
        return {"error": str(e)}


@app.get("/api/calendar")
async def calendar():
    """The economic calendar (market_model.py): upcoming releases and rate decisions with their forecasts, the latest
    results and the next earnings reports. Public, like the market itself."""
    return await run(engine.macro_calendar)


@app.get("/api/calendar/month")
async def calendar_month(offset: int = 0):
    """The calendar page's month grid in game days (engine.calendar_month); `offset` months from the current one."""
    return await run(engine.calendar_month, offset)


@app.get("/api/admin/errors")
async def admin_errors(x_admin_key: str = Header("")):
    """What has gone wrong since the server started: each kind of error (where it was raised and what it was) with how
    often, when it was last seen, the last message and its traceback."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return dict(errors.snapshot(), started=STARTED)


@app.get("/api/admin/model")
async def admin_model(x_admin_key: str = Header("")):
    """What the price model is doing behind the scenes: the regime, the hidden economy and how many listings are trending
    or in a range. Never shown to players."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    if engine.model is None:
        return {"on": False}
    data = await run(engine.model.admin_view, engine.now)
    data["on"] = True
    return data


@app.get("/api/health")
async def health():
    """For an outside uptime monitor: 200 while the game is ticking and saving, 503 when it is stuck. Nothing secret in it."""
    now = time.time()
    tick_age = now - perf.get("last_tick_at", STARTED)
    saved = engine.last_saved_at
    saved_ago = (now - saved) if saved else None
    grace = now - STARTED < 180                        # the first save comes after about 30 seconds
    ok = tick_age < 15 and (saved_ago is not None and saved_ago < 300 or grace)
    body = {"ok": ok, "tick_age_s": round(tick_age, 1), "saved_ago_s": None if saved_ago is None else round(saved_ago),
            "uptime_s": round(now - STARTED)}
    return JSONResponse(body, status_code=200 if ok else 503, headers={"Cache-Control": "no-store"})


@app.get("/api/admin/insights")
async def admin_insights(x_admin_key: str = Header("")):
    """The deeper numbers for the admin page (see Engine.admin_insights), the machine's state and who has tried a wrong key."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    data = await run(engine.admin_insights)
    data["ops"] = await run(ops_info)
    now = time.time()
    guests = sum(1 for c in clients.values() if c.token == GUEST_KEY)
    data["connections"] = {"players": len(clients) - guests, "visitors": guests, "gateways": len(gateways),
                            "series": list(online_hist)}
    data["security"] = {"limit": ADMIN_FAIL_LIMIT, "window_s": ADMIN_FAIL_WINDOW,
                         "wrong_last_hour": sum(1 for x in admin_log if x["what"] == "wrong key" and now - x["t"] < 3600),
                         "lockouts_last_hour": sum(1 for x in admin_log if x["what"] == "locked out" and now - x["t"] < 3600),
                         "recent": list(admin_log)[::-1][:15]}
    return data


_visits_cache: dict = {}


@app.get("/api/admin/visits")
async def admin_visits(x_admin_key: str = Header("")):
    """Visitors per day and those from Instagram, from the web server's visit log (visitlog.py; growth plan 2026-11-10).
    Read off the game's lock and kept two minutes: the log only grows."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    if time.time() - _visits_cache.get("t", 0) > 120:
        def read():
            paths = visitlog.log_paths()
            today = time.strftime("%Y-%m-%d", time.gmtime())
            return {"on": bool(paths), "days": visitlog.dashboard(visitlog.count(visitlog.lines_of(paths)), today)}
        _visits_cache.update(t=time.time(), data=await asyncio.to_thread(read))
    return _visits_cache["data"]


@app.get("/api/admin/overview")
async def admin_overview(x_admin_key: str = Header("")):
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    guests = sum(1 for c in clients.values() if c.token == GUEST_KEY)      # logged-out visitors watching the market
    tabs: dict = {}                                                         # who is on: account key -> pages open
    for c in clients.values():
        if c.token != GUEST_KEY:
            tabs[c.token] = tabs.get(c.token, 0) + 1
    data = await run(engine.admin_overview, online=len(clients) - guests, guests=guests, tabs=tabs)
    data["perf"] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in perf.items() if k != "recent"}
    data["perf"]["gateways"] = len(gateways)
    return data


@app.get("/api/admin/daily")
async def admin_daily(x_admin_key: str = Header("")):
    """The Daily Chart in numbers: today, the last 30 days, streaks (daily.py `daily_admin`)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return await run(engine.daily_admin)


class Confirm(BaseModel):
    confirm: str
    restart: bool = False      # daily reset: number the new chart #1


@app.post("/api/admin/daily/reset")
async def admin_daily_reset(b: Confirm, x_admin_key: str = Header("")):
    """Replace today's Daily Chart with a new one (needs the word NEW as confirmation)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    if b.confirm != "NEW":
        return JSONResponse({"ok": False, "msg": "Type NEW to confirm"}, status_code=400)
    ok, msg = await run(engine.daily_reset, b.restart)
    await run(engine.save, False)
    return {"ok": ok, "msg": msg}


@app.get("/api/admin/shop")
async def admin_shop(x_admin_key: str = Header("")):
    """Orders, revenue, Pro members and where the game's MB came from (economy.py)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    data = await run(engine.economy_stats)
    data["mode"] = payments.mode
    return data


@app.post("/api/admin/payment_check")
async def admin_payment_check(x_admin_key: str = Header("")):
    """Run the payment check now (it also runs by itself four times a day while the shop takes real payments)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    if payments.mode != "stripe":
        return {"ok": False, "msg": "Nothing to check: the shop is not taking real payments"}
    r = await check_payments()
    if r["error"]:
        return {"ok": False, "msg": r["error"]}
    return {"ok": True, "msg": f"Checked {r['checked']} paid checkout(s): {len(r['fixed'])} completed now, {len(r['problems'])} problem(s)"}


@app.post("/api/admin/refund")
async def admin_refund(b: Ident, x_admin_key: str = Header("")):
    """After refunding a payment at the provider: take back the MB the player still has, or the Pro time."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    ok, msg = await run(engine.refund_order, b.id)
    logger.info("admin refund %s: %s", b.id, msg)
    if ok:
        await run(engine.save, False)
    return {"ok": ok, "msg": msg}


class ProGrant(BaseModel):
    name: str
    days: float = 0.0
    remove: bool = False
    note: str = ""
    tier: str = "pro"                  # "pro" or "expert"


ADMIN_PRO_DAYS_MAX = 3650             # the most Pro days one admin action can give (ten years; a guard against typos)


@app.post("/api/admin/pro")
async def admin_pro(b: ProGrant, x_admin_key: str = Header("")):
    """Give a player Pro or Expert (`tier`) for a number of days (added to any they have), or take it away (`remove`).
    The player is told, with the note. No MB move, so nothing here touches the ledger; the game saves at once."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    if b.tier not in ("pro", "expert"):
        return JSONResponse({"error": "The tier is pro or expert"}, status_code=400)
    label = "Expert" if b.tier == "expert" else "Pro"
    if not b.remove and not (b.days == b.days and 0 < b.days <= ADMIN_PRO_DAYS_MAX):    # (b.days == b.days is False for NaN)
        return JSONResponse({"error": f"Give a number of days between 0 and {ADMIN_PRO_DAYS_MAX:,}"}, status_code=400)

    def work():
        p = find_player(b.name)
        if not p:
            return None
        ok, msg = engine.admin_pro(p, b.days, b.remove, b.tier)
        note = b.note.strip()[:200]
        if b.remove:
            engine._notify(p, f"An admin ended your Meme Street {label}" + (f": {note}" if note else "."))
        else:
            engine._notify(p, f"An admin gave you {b.days:g} days of Meme Street {label} ({msg})" + (f": {note}" if note else "."))
        engine.save(full=False)
        return (ok, msg, p.name, engine.is_pro(p), (p.pro_until if p.pro_until > engine.now else None), engine.is_expert(p),
                (p.expert_until if engine.is_expert(p) else None))
    got = await run(work)
    if got is None:
        return JSONResponse({"error": "unknown player"}, status_code=404)
    ok, msg, name, pro, until, expert, expert_until = got
    logger.info("admin %s %s %s: %s", b.tier, name, "remove" if b.remove else f"+{b.days:g} days", msg)
    return {"ok": ok, "msg": msg, "pro": pro, "pro_until": until, "expert": expert, "expert_until": expert_until}


@app.get("/api/admin/players")
async def admin_players(x_admin_key: str = Header("")):
    """Every account, newest first (the admin page's Players tab)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return {"players": await run(engine.admin_players)}


@app.get("/api/admin/player/{name}")
async def admin_player(name: str, x_admin_key: str = Header("")):
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    data = await run(engine.admin_player, name)
    if data is None:
        return JSONResponse({"error": "unknown player"}, status_code=404)
    return data


@app.get("/api/admin/chat")
async def admin_chat(x_admin_key: str = Header("")):
    """Recent chat, reports, who is muted and running tournaments, for moderation."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return await run(engine.admin_social)


@app.post("/api/admin/chat/delete")
async def admin_chat_delete(b: MsgId, x_admin_key: str = Header("")):
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    n = await run(engine.delete_chat, b.id, "admin")
    if n:
        broadcast(dumps({"type": "chat_delete", "id": b.id}), members_only=True)
    return {"ok": n > 0, "deleted": n}


@app.post("/api/admin/mute")
async def admin_mute(b: Mute, x_admin_key: str = Header("")):
    """Mute a player's chat for `seconds` (0 lifts the mute)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    ok, msg = await run(engine.mute, b.name, b.seconds, "admin")
    return {"ok": ok, "msg": msg}


class AppealDecision(BaseModel):
    id: int
    decision: str


class ResetGame(BaseModel):
    confirm: str


def do_reset():
    """Back everything up, then start the game over. Runs under the engine lock."""
    return engine.reset_with_backup(os.path.join(paths.BACKUPS, time.strftime("reset-%Y%m%d-%H%M%S")))


@app.post("/api/admin/reset")
async def admin_reset(b: ResetGame, x_admin_key: str = Header("")):
    """Start the game over at Day 1 with everyone on the starting balance. Needs the word RESET as confirmation; the
    old save and ledger are copied into data/backups/ first."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    if b.confirm != "RESET":
        return JSONResponse({"ok": False, "msg": "Type RESET to confirm"}, status_code=400)
    folder = await run(do_reset)
    for conn in list(clients.values()):              # every page reconnects and gets the fresh game
        conn.close(hang_up=True)
    return {"ok": True, "msg": "The game is back at Day 1. The old game was saved to " + os.path.relpath(folder, paths.ROOT)}


@app.get("/api/admin/accounts")
async def admin_accounts(x_admin_key: str = Header("")):
    """How many accounts have passwords and verified email, and which accounts share an address (possible
    multi-accounting)."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    data = await run(engine.account_stats)
    data["mail"] = mailer.status()
    return data


@app.get("/api/admin/mail")
async def admin_mail(x_admin_key: str = Header("")):
    """The mail the game sent recently. In console mode (no SMTP server set) the messages, codes included, are kept
    here so the admin can pass a code on by hand."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return {"status": mailer.status(), "recent": mailer.recent()}


@app.post("/api/admin/email")
async def admin_email(b: AdminEmail, x_admin_key: str = Header("")):
    """Support actions on one account's email: mark it verified (you checked by other means) or remove it."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)

    def work():
        p = find_player(b.name)
        if p is None:
            return None
        if b.action == "verify":
            ok, msg = engine.email_force_verified(p)
        elif b.action == "clear":
            engine.email_clear(p)
            ok, msg = True, "The email address was removed"
        else:
            return False, "Unknown action"
        engine._log_mod("admin", "email_" + b.action, p.name)
        return ok, msg
    got = await run(work)
    if got is None:
        return JSONResponse({"ok": False, "msg": "Unknown player"}, status_code=404)
    await run(engine.save, False)
    return {"ok": got[0], "msg": got[1]}


@app.post("/api/admin/reset_password")
async def admin_reset_password(b: ResetPassword, x_admin_key: str = Header("")):
    """Give a player who forgot their password a temporary one (shown once) and end all their sessions."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    temp = secrets.token_urlsafe(9)
    record = await hashed(temp)
    p = await run(engine.reset_password, b.name, record)
    if p is None:
        return JSONResponse({"ok": False, "msg": "Unknown player"}, status_code=404)
    await run(engine.save, False)
    return {"ok": True, "msg": f"New temporary password for {p.name}: tell them to change it after logging in",
            "password": temp}


@app.post("/api/admin/appeal")
async def admin_appeal(b: AppealDecision, x_admin_key: str = Header("")):
    """Lift or keep the mute of a player who appealed."""
    if not admin_ok(x_admin_key):
        return JSONResponse({"error": "forbidden"}, status_code=403)
    ok, msg = await run(engine.resolve_appeal, b.id, b.decision)
    return {"ok": ok, "msg": msg}


# ------------------------------------------------------------------------------------------ pages
add_pages(app)
