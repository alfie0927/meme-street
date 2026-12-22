# GUIDE.md: the method every reel follows (the owner, 2026-12-11: "use this to create the reels. this is the same playbook, just in more detail ... use this from now on to make reels")

Read this after KIT.md and before FORMULA.md. Below the line is the owner's playbook, word for word. Its section numbers
(4.6, 5.1, ...) are the ones the robot's faults name.

## What stays Meme Street's (the owner: "keep our current upload structure and what those reels are supposed to portray"; on the trials, 2026-12-11: one distinct Trial Reel a slot)

The playbook wins on everything (look, script, captions, sound, voice, checks) except these:

1. **The subject and the slot.** 09:00 the story of yesterday's mystery-chart stock, 16:00 one complex market structure
   made easy, 23:30 today's traders (FORMULA.md says what each portrays). The topic is fixed by FORMULA.md, so the
   playbook's section 2 (outlier mining, demand check, topic plan) does not apply; still write the title as the question
   (3.1), 60 characters or fewer, the subject in the first 3 words. Your source for every number is data.json (3.6's
   "Verified" is the robot's number check against it).
2. **One opening, one Trial Reel.** Write one `hooks` entry (the reel's own opening). For 09:00 and 16:00 the robot later
   makes the slot's Trial Reel as a SEPARATE reel from its own brief (6.7: never a variant). 23:30 posts once.
3. **Where it sends the viewer.** The last spoken line, word for word, is the one in the brief (09:00 and 16:00: "This is today's mystery stock. Up or down next? Play it free, link in bio."; 23:30, which has just given today's answer away: "A new mystery chart goes live at midnight. Link in bio."), with
   "memestreet.net" large on screen; then the loop line and the loop shot close the reel (3.4).
   This is the one end line the playbook's "no outro" rule allows.
4. **What the pipeline does, not you.** Sections 1 (accounts, APIs, render stack), 6 (publishing: the queue posts to
   Instagram and YouTube Shorts) and 7 (stats: learn.py and `lab.py compare`) are run by the robot. The voice is made by
   the pipeline from reel.json "say" (numbers as figures; it spells them out, retakes a take the transcriber mishears,
   up to 4 tries, 4.8). Captions are KIT.msCaptions: big, low, no black band (the owner, 2026-12-22; this wins over 4.6, 4.8, 5.x and every other line below about a top line, a band or a matte). The sound bus follows 4.7 from your KIT.sound events (mark
   the key impacts as "boom": they get the riser and the music drop).
5. **What the kit cannot do.** Physics engines and NASA imagery are not in the kit: fake physics with eased curves and
   overshoot (4.5). The "space" and "How Things Work" recipes in section 9 are worked examples of the CRAFT; copy their
   form, never their topics.
6. **The plan.** Write `plan.md` from template 10.1 (beat sheet, question chain, loop check on paper, the scene table with
   its density columns) BEFORE any code, and keep it true to what you build.

The robot measures, every reel: plan.md's scene table (#1 plancheck), text over text and over the caption band (5.1 #3), the stage emptying, jerks and stutter
(#9), frozen or violent stretches (#7), single-frame flashes and brightness (#8), the loop (#10: last frame vs frame 0,
at most 4 of 255, outside the captions), the voice (#5, #6), loudness -14 LUFS and peaks under -1.5 dB (#11), the
length (#12), at least 12 sounds, and the duplicate gate (#13 and 6.7) against every reel of the last 60 days.

---------------------------------------------------------------------------------------------------------------------------

# The complete faceless Shorts / Reels playbook (research -> script -> render -> QA -> publish -> learn)

**Who this is for.** A Claude agent (or a human) with NO access to the original project. You have a computer with Python,
Node, ffmpeg and a browser engine, plus API access to a YouTube channel and an Instagram professional account. Follow the
steps in order. Every step says: the **goal**, the **exact actions**, the **tool** (or how to build it), the **pass
criteria** (numbers you can measure) and the **common failures + fix**.

**What it produces.** Vertical 9:16 videos (1080x1920, 30 fps, 25-65 s) for two kinds of faceless channel:
- **How Things Work (HIW):** realistic 3D explainers of hard everyday technology and clever historical feats.
- **Orbit Notes (space):** realistic NASA-textured scale and what-if questions about famous space objects.
The same method works for any explainer niche. Target: 100k-1M views per Short.

**Where these rules come from.** Two weeks of running two real channels (~60 Shorts posted), frame-by-frame study of
exemplar reels with millions of views, outlier mining of 666 competitor Shorts, retention curves of our own Shorts, and
dated verbatim feedback from the channel owner (called "the operator" here). Numbers quoted are real measurements.

---------------------------------------------------------------------------------------------------------------------------

## Contents
- 0. How to use this playbook (loops, roles, glossary)
- 1. One-time setup (channels, APIs, voice, render stack, folders, state files)
- 2. Research (outliers, hook bank, topic rules, weekly plan, studying exemplars)
- 3. Pre-production (title, beat sheet, question chain, loop rule, script for the ear, fact check)
- 4. Production (scene plan + density, visuals, camera, impacts, text, sound, voice, render)
- 5. QA gates before upload (automated checks, manual watch-through, what never to do)
- 6. Publishing (YouTube slots, metadata, Instagram cross-post, duplicate rules)
- 7. After posting (48 h rule, metrics, daily brief, doubling down, logging lessons)
- 8. Operator taste log + failure -> fix table
- 9. Channel recipes with real beat sheets
- 10. Templates (copy-paste)

---------------------------------------------------------------------------------------------------------------------------

## 0. How to use this playbook

### 0.1 The whole method in one sentence
**A question the viewer needs answered, shown so clearly and smoothly that every second pays off visually, told by a
voice that sounds like a real person, with something new happening on almost every word, ending where it began.**

Every rule serves one of four viewer decisions:
| Decision | When | What wins it |
|---|---|---|
| Stop scrolling | 0-1 s | Frame 0 already shows the hero object, big and moving; the question is spoken from 0.0 s |
| Stay | 1-5 s | A wrong guess or stakes ("Ten? A hundred? Lock in your guess.") so they need the answer |
| Keep watching | every beat | A new visual state every 1-3 s; every line answers one question and opens the next |
| Rewatch / share / comment | the end | A twist, then a seamless loop back to frame 0 (last line flows into the first) |

### 0.2 Golden rules (read before anything else)
1. **Never post a Short that fails a gate.** Not to hit a quota, not "just this once".
2. **Never loosen a threshold to pass a check.** Fix the scene, the framing or the script line.
3. **Copy the CRAFT of proven reels 1:1** (shot rhythm, captions, lighting, structure, SFX). **Never copy** their
   footage, models, script text or music.
4. **Every Short is a distinct story** (different question, structure, payoff, first frame). Template look is fine;
   template content is not (YouTube "inauthentic content" policy, section 6.6).
5. **Do not touch a post for 48 h** after it goes public (section 7.1).
6. **Write every lesson back** into this file (section 7.6) with the date.

### 0.3 Daily loop (checklist; one agent can do all of it)
- [ ] **Morning (30 min): learn.** Pull stats (7.2). Write the popped / flopped / film-next brief (7.3). Adjust today's
      topics (variations of what popped).
- [ ] **Check capacity.** Disk free >= 10 GB (`df -h`), render queue running, API quota left (YouTube units, IG posts).
- [ ] **Pre-production per Short (20-30 min each):** title -> beat sheet -> question chain -> script -> Verified facts ->
      loop check on paper (section 3). Then scene plan + density table (4.1).
- [ ] **Production per Short (35-60 min wall, mostly unattended):** voice (4.8) -> stills sheet (4.9) -> fix look ->
      full render (4.9).
- [ ] **QA per Short (10 min):** all automated gates (5.1) + manual watch-through (5.2) + loop check (5.3).
- [ ] **Publish:** upload to YouTube as private with a scheduled `publishAt` slot (6.1-6.4). The Instagram poster
      picks it up and publishes at the same minute (6.5).
- [ ] **Evening (10 min):** queue status, tomorrow's topics written, lessons logged.

### 0.4 Weekly loop
- [ ] Re-run outlier mining (2.1) for each niche; refresh the hook bank (2.2).
- [ ] Write next week's topic plan (2.4, template 10.6).
- [ ] Weekly research report (template 10.5): what worked, what to change in the recipe, one experiment for next week.
- [ ] Re-check Instagram trial-reel eligibility (6.5) and token expiry (Instagram tokens last 60 days).
- [ ] Audit the channel grid as a stranger would (6.6): are titles and first frames varied?

### 0.5 Roles (if several agents share the work)
| Role | Owns | Hands to |
|---|---|---|
| Researcher | outliers, hook bank, weekly topic plan, daily brief | Writer (topic list with demand proof) |
| Writer | title, beat sheet, question chain, script, Verified section, scene plan | Builder (plan + script, plancheck PASS) |
| Builder | scene code, voice, stills, full render, automated checks | Reviewer (mp4 + check report) |
| Reviewer | manual watch-through, loop check, operator review if required | Publisher (accepted Short) |
| Publisher | metadata, YouTube upload + slot, Instagram cross-post, ledger | Researcher (post ids for stats) |
Rules for several agents: only ONE voice engine process per machine (RAM); one uploader per channel at a time (use a file
lock); never edit a file another agent is editing (rebuild from a clean copy of the repo if needed); the state files
(1.6) are the single source of truth.

### 0.6 Glossary (terms used everywhere below)
| Term | Meaning |
|---|---|
| Short / Reel | A vertical video of up to 3 min (YouTube Short, Instagram Reel). We make 25-65 s. |
| Hero | The one object a shot is about (the smoke alarm, Jupiter). |
| Beat | One narration line/sentence group with one job (hook, shift, proof...). |
| Beat sheet | A table of beats with seconds and jobs. Written before the script. |
| Scene / shot | A scene is the visual block for one beat; a shot is one camera framing inside it. |
| Glide | The camera travels smoothly from shot A's pose to shot B's pose (0.5-0.8 s, eased). Replaces hard cuts. |
| Dissolve | Two live shots rendered and mixed with a fading weight (0.4-0.8 s). Used when the set or state changes. |
| Hard cut | An instant jump between framings. **Banned** (operator: "the cuts are too jerky"). |
| Impact frame | A short eased camera punch-in (>= 4 frames in, ~0.3 s out) + an SFX hit on a key moment. No flash. |
| Ghosting | Making context parts nearly transparent (<= 15 %, <= 6 % while a profile is named) so the explained part is clear. |
| Caption | The spoken words shown on screen (top line, word by word). |
| Label | A tiny thin caps name beside a part ("ANVIL") with a hairline to it. Max 2 on screen. |
| Numeral | One huge number that counts up to its value ("1,331"), with a tiny unit + source line. |
| SFX | Sound effects (pop, whoosh, click, tick, impact, riser...). |
| Bed | The background music track. "Ducked" = turned down under the voice. |
| Riser | A rising tonal swell that peaks exactly on a key moment. |
| Silence drop | The music bed cut to nothing for 0.6 s before a key moment. |
| LUFS / TP | Loudness units (target -14 LUFS integrated) / true peak (target <= -1.5 dBTP). |
| TTS | Text-to-speech (the narrator voice). A "take" is one generated audio clip of one sentence. |
| Splice | The join between two takes. Must be clickless (10 ms fades). |
| Whisper | OpenAI's open speech-recognition model (we use `faster-whisper`, `small.en`, CPU, int8). |
| WER | Word error rate: wrong/missing/extra words divided by script words. |
| Question chain | Each line answers the last open question and opens a new one. |
| Loop rule | The last frame equals frame 0 and the last sentence flows into the first. |
| Outlier | A competitor Short with views >= 20x its channel's subscribers and >= 100k views. |
| Demand check | Proof that a similar Short elsewhere has >= 100k views. |
| Slot | A fixed publish time on the daily grid (e.g. every 2 h 24 min from 00:00 UK). |
| publishAt | YouTube API field: the upload stays private and goes public at this UTC time. |
| Container | Instagram API object created before publishing a Reel; it must reach status FINISHED. |
| Trial reel | An Instagram Reel shown to non-followers first; shared to followers only if it performs. |
| Units / quota | YouTube API cost accounting: 10,000 units/day shared + a separate uploads bucket. |
| APV | Average percentage viewed. "Avg view s" = average view duration in seconds. |
| Swipe-away | Share of Shorts-feed viewers who swiped past instead of watching (YouTube Studio only). |
| Retention curve | Share of viewers still watching at each point (ratio > 1 = rewatching). |

---------------------------------------------------------------------------------------------------------------------------

## 1. One-time setup

### Step 1.1 Create the channels and accounts
**Goal:** one YouTube channel and one Instagram professional account per niche, each with a clean, readable identity.

**Actions:**
1. YouTube: create one channel per niche (a Brand Account under one Google login is fine). Pick a plain name that says
   the niche ("How Things Work", "Orbit Notes"). Turn on the channel features that need phone verification only if a
   human can verify (no throwaway numbers; if blocked, ask the operator).
2. Profile picture: 800x800 PNG, one bold simple shape that still reads at 48 px in a circle (we used a cutaway gear and a
   ringed planet). **The API cannot set it.** A human sets it: studio.youtube.com -> Customization -> Branding ->
   Picture -> Change -> pick the file -> Done -> Publish. Give these exact steps to the operator.
3. Banner: 2560x1440 PNG; all text inside the centred 1546x423 "safe area" (the only part visible on phones). Text = just
   the channel name. Make a preview sheet (TV, desktop, mobile crop) and check the mobile crop. The API CAN set it:
   `POST https://www.googleapis.com/upload/youtube/v3/channelBanners/insert?uploadType=media` (body = PNG bytes) returns
   a `url`; then `GET channels?part=brandingSettings&mine=true`, set `brandingSettings.image.bannerExternalUrl = url`
   and `PUT channels?part=brandingSettings` with the WHOLE brandingSettings object (other fields kept).
4. Instagram: one account per niche, switched to **Professional -> Creator** (or Business). For the Facebook-login API path
   (recommended, 1.3) link each account to its own Facebook Page. Same profile picture as YouTube; bio = one line on
   what the channel explains.
5. Never put a logo, channel name strip or watermark inside the video frame (exemplars have none; it costs clarity).

**Pass:** pfp readable at 48 px; banner text fully inside 1546x423; both platforms show the same identity.

**Failures -> fix:** banner API returns 403/quota -> retry after the Pacific-midnight quota reset; pfp "not applied" ->
it was never published in Studio (step 2, click Publish).

### Step 1.2 YouTube API access (upload, stats, analytics)
**Goal:** a refresh token that can upload, read stats and read analytics, stored encrypted.

**Actions:**
1. Google Cloud console -> new project -> enable **YouTube Data API v3** and **YouTube Analytics API**.
2. OAuth consent screen: External. To move the app from "Testing" to "In production" Google requires a **homepage URL
   and a privacy policy URL** (a two-page static site is enough: what the app does, that it collects no viewer data,
   the Google API limited-use statement). In "Testing" mode refresh tokens expire after 7 days, so publish the app.
3. Create an OAuth client (Desktop or Web with redirect `http://localhost:PORT/`). Scopes (least needed):
   `https://www.googleapis.com/auth/youtube.upload`, `https://www.googleapis.com/auth/youtube.readonly`,
   `https://www.googleapis.com/auth/yt-analytics.readonly` (add `youtube` full scope only if you must edit titles,
   playlists or banners; `youtube.force-ssl` for comment replies).
4. Run the login once locally (browser consent as the channel owner), exchange the code for tokens, store the refresh
   token in an encrypted file (e.g. Fernet with the key in an env var). Never print tokens; never commit them.
5. Write a tiny `access_token()` helper: POST `https://oauth2.googleapis.com/token` with grant_type=refresh_token.

**Quota facts (YouTube, as read from Google's docs 2026-12-01; re-check the quota page if numbers look off):**
| Call | Cost | Notes |
|---|---|---|
| videos.insert (upload) | 1 call in the separate "Video Uploads" bucket (100/day) | channel also has a rolling upload cap: stop on `uploadLimitExceeded` (HTTP 400) and retry later |
| videos.list, channels.list, playlistItems.list | 1 unit per call (50 ids per call) | from the shared 10,000 units/day |
| search.list | 100 units | the expensive one (research) |
| videos.update, thumbnails.set, playlistItems.insert, commentThreads.insert | 50 units | |
| Analytics reports.query | separate Analytics quota | |
- Quota days reset at **midnight Pacific time** (UTC-8 in winter, UTC-7 in summer).
- Log every call with its cost to a quota ledger and refuse a call that would cross your own daily cap (we cap research
  at 4,000 units/day so scheduling and stats always have room).
- New channels: Partner Program needs 1,000 subscribers + 4,000 public watch hours in 12 months, or 1,000 subs + 10M
  Shorts views in 90 days. Shorts-feed watch time does not count toward the 4,000 hours.

**Pass:** `videos.list?mine` style call returns 200; a test upload of a 5 s private clip succeeds and is deleted.

**Failures -> fix:** `invalid_grant` -> refresh token expired or revoked (Testing mode = 7 days; publish the app, log in
again); 403 `quotaExceeded` -> wait for Pacific midnight; uploads forced private -> project not verified (we saw this
lifted for unverified projects from 2026-11-02, but check).

### Step 1.3 Instagram API access (Reels publishing)
**Goal:** a token per account, the Instagram account id, and a working Reel publish.

**Two API paths exist. Use path A if you can.**
| | A. Facebook Login (graph.facebook.com) | B. Instagram Login (graph.instagram.com) |
|---|---|---|
| Token looks like | starts with `EA...` | starts with `IG...` |
| Needs | IG professional account linked to a Facebook Page; Meta app with instagram_content_publish | IG professional account; Meta app with Instagram Login |
| Video upload | **resumable upload of the local file** (no public host) | needs a **public `video_url`** (temporary file host) |
| Account id | `GET /me/accounts?fields=instagram_business_account` or `GET /debug_token` | `GET /me?fields=user_id,username` |

**Actions (path A):**
1. Meta for Developers -> create an app -> add Instagram Graph API + Facebook Login -> generate a long-lived user token
   with `instagram_basic, instagram_content_publish, pages_show_list, pages_read_engagement, instagram_manage_insights`.
   A human must click through the consent (give the operator exact steps if you cannot).
2. Find the IG user id (17-digit number) and store it with the token (encrypted).
3. Check the publish limit: `GET /{ig-user-id}/content_publishing_limit?fields=quota_usage,config` -> **100 API posts per
   24 h** per account.
4. Publish flow (exact):
   1. `POST https://graph.facebook.com/v21.0/{ig-user-id}/media` with `media_type=REELS, upload_type=resumable,
      caption=..., share_to_feed=true` (+ `trial_params={"graduation_strategy":"SS_PERFORMANCE"}` for a trial reel)
      -> returns container id `cid`.
   2. `POST https://rupload.facebook.com/ig-api-upload/v21.0/{cid}` with headers `Authorization: OAuth <token>`,
      `offset: 0`, `file_size: <bytes>`, `Content-Type: application/octet-stream`, body = the mp4 bytes.
   3. Poll `GET /{cid}?fields=status_code,status` every 15 s (max ~10 min) until `FINISHED` (`ERROR`/`EXPIRED` = fail).
   4. Wait until the publish minute, then `POST /{ig-user-id}/media_publish` with `creation_id=cid`.
5. Path B differs only in step 1 (`video_url=<public https url>`, no upload_type) and step 2 (skipped). Use a short-lived
   host (files expire in ~1 h) so the video does not stay public before release.
6. Tokens last **60 days**. Refresh weekly (path B: `GET graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token`;
   path A: exchange for a new long-lived token) and record the save date.

**Facts learned:**
- **No native scheduling** via the API: create the container ~15 min early, then publish at the exact minute the
  YouTube Short goes public.
- **Trial reels need a follower minimum.** Error subcode `2207081` = account below the minimum. Then post as a normal
  Reel, remember the block, and re-try trial reels once a week.
- Never print tokens; redact them from error bodies before logging.

**Pass:** a test Reel publishes and appears on the profile (delete it after); the publish-limit call works.

**Failures -> fix:** `2207081` -> normal reel; container `ERROR` -> re-encode (H.264 high, yuv420p, AAC 48 kHz,
<= 90 s for Reels, 9:16, moov atom at the start: `ffmpeg ... -movflags +faststart`); 190 OAuthException -> token expired,
refresh or re-consent.

### Step 1.4 Voice engine (human-sounding narration)
**Goal:** a narrator a viewer takes for a person, locally, with a licence that allows a monetised channel.

**Decision that won the blind test (operator, 2026-12-08: "voice C sounds the best"):** **Chatterbox 0.1.7 (MIT code
and weights)** cloned from a ~17 s clean reference clip of a permissively licensed voice, `exaggeration=0.75`,
`cfg_weight=0.4`, `temperature=0.8`. It beat Kokoro af_bella (Apache-2.0, "robotic") and Chatterbox's default voice.

**Actions:**
1. Make a separate venv (CPU torch is fine): `python -m venv /opt/vcb && /opt/vcb/bin/pip install torch --index-url
   https://download.pytorch.org/whl/cpu && /opt/vcb/bin/pip install chatterbox-tts==0.1.7`.
2. Reference clip: 15-20 s of clean, energetic narration from a voice whose licence allows commercial use (we used the
   first ~17 s of a Kokoro af_bella narration, Apache-2.0). Never clone a real person without written consent.
3. Speech recognition for checks and captions: `pip install faster-whisper`; model `small.en`, `device="cpu"`,
   `compute_type="int8"`.
4. Fallback voice: Kokoro-82M (`pip install kokoro misaki`), voice af_bella, speed 1.10.
5. Description credit if required: none is legally needed for MIT, but keep a record of engine + licence.

**Costs and limits measured:** ~20 CPU-minutes per NEW minute of audio (~5 min wall on 4 idle cores, ~25 min on a busy
box); ~4.3 GB RAM per process; **run only ONE Chatterbox at a time per machine** (use a file lock such as
`flock /tmp/chatterbox.lock`). Cache every sentence take (re-renders are then free). Pace ~2.9 words/s.

**Pass:** a 3-sentence test reads naturally, Whisper transcribes it with 0 errors, no clicks at joins.

### Step 1.5 Render stack
**Goal:** deterministic 1080x1920 30 fps renders of real 3D scenes on a CPU-only machine.

**Components (all free):**
| Need | Tool | Notes |
|---|---|---|
| 3D scenes | three.js (MIT) in headless Chromium via Playwright | launch args `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` (software WebGL) |
| Frame loop | your own `frame(t)` per scene, stepped at t = n/30 | deterministic: same t -> same image; no `Date.now()`, no random without a seed |
| Supersampling | render at 1.5x (1620x2880) and Lanczos-downscale | anti-aliases thin lines; use 1.0x for drafts |
| Overlay (captions, labels, numerals) | Python + pycairo or Pillow | drawn per frame on top of the 3D frame |
| Encode | ffmpeg: `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -movflags +faststart`, AAC 192k 48 kHz | |
| Space spheres | a Python sphere renderer that maps NASA public-domain equirectangular maps (Blue Marble, Cassini/Juno maps, SDO photos) onto lit spheres | soft key light upper-left, limb darkening, Earth atmosphere rim |
| HDRI / materials | Poly Haven CC0 HDRIs; PBR (MeshStandard/Physical) materials | |
| Audio | numpy + ffmpeg (loudnorm two-pass) | |
Parallelism: 4 Chromium pages in parallel on 4 cores. A 50 s Short at 1.5x takes ~35-50 min.

**Frame cache rule:** cache rendered frames in a directory keyed by a hash of (scene file + kit file + timing). Never
reuse frames from a different hash or a low-res test (stale frames = black flashes).

### Step 1.6 Folders and state files
```
channel/
  docs/
    playbook.md                 # this file (living; you update it)
    research/outliers-<niche>.md, hook-bank.md, topic-plan-week.md, daily-briefs/YYYY-MM-DD.md
    plans/NAME.plan.md          # beat sheet + question chain + scene/density table (template 10.1)
    scripts/NAME.md             # Verified + Narration + Build (template 10.2)
    uploads/NAME.meta.json      # title, description, tags, file, publishAt (template 10.3)
    performance.md, retention.md
  scenes/NAME.js                # three.js scene per Short
  tools/                        # outliers.py, upload.py, instagram.py, voice.py, checks/*.py, render.py
  state/
    uploads.json                # append-only ledger: {t, file, sha256, bytes, id, title, publishAt, privacy}
    quota.json                  # every API call with its cost and time (Pacific day)
    stats.jsonl                 # one line per video per stats pull (views, likes, comments, t)
    queue.json                  # Shorts ready to upload: {id, file, meta, accepted, hold}
    renderq.json                # {id, script, status: ready|rendering|done|failed, reason}
    instagram_posted.json       # per account: {key, id, at, trial, music, fp:[8 frame hashes]}
    music_used.json             # which track each Short used
media (NOT in git): /data/renders/NAME/ (frames, voice.wav, NAME.mp4, NAME.sfx.json, NAME.timing.json)
```
Rules: media never goes into git; state files are written atomically (write tmp, rename); the uploads ledger is
append-only and stores the **sha256 of the exact file uploaded** (used to refuse double uploads and to find the right
file later, see 8.2 "wrong file matched by name").

### Step 1.7 Disk and process hygiene
- Before each render: `df -h /data` must show >= 10 GB free (a 1.5x Short needs ~3-6 GB of frames while building).
- A cleaner deletes build temp dirs older than 6 h and frame caches of Shorts already uploaded.
- Long jobs run detached with a lock file holding the PID; an "ensure" command restarts the job if the PID is dead.
- **Failure seen:** disk fell to ~111 MB free mid-run -> renders and voice cache writes failed silently. Fix: hourly
  cleaner + the free-space check above; write caches with try/except and log failures.

---------------------------------------------------------------------------------------------------------------------------

## 2. Research

### Step 2.1 Outlier mining (weekly, per niche)
**Goal:** find what the feed is rewarding NOW in your niche: Shorts from small channels with huge views.

**Definition:** an **outlier** = a Short published in the **last 90 days** with **views >= 20x its channel's
subscribers** (subscriber floor 1,000 for the ratio) **and views >= 100,000**.

**How to build it (Python, stdlib urllib is enough):**
1. For each seed query: `GET https://www.googleapis.com/youtube/v3/search` with `part=snippet, type=video,
   videoDuration=short, order=viewCount, publishedAfter=<now-90d ISO>, maxResults=50, q=<seed>` (100 units each).
2. Collect video ids; `GET videos?part=statistics,snippet,contentDetails&id=<50 ids>` (1 unit per 50).
3. Collect channel ids; `GET channels?part=statistics&id=<50 ids>` (1 unit per 50).
4. Keep rows where duration <= 180 s, views >= 100,000, views / max(subs, 1,000) >= 20.
5. Sort by the ratio. Output a markdown table: #, title, channel, subs, views, x subs, views/day, age (days), URL.
6. Summaries: most common title words (drop stop words), title styles (question?, number?, "3D/animation" tag?,
   shock word?), which seeds produced outliers.
7. Budget guard: stop before any call that would push the day's total above your cap (we use 4,000 units/day for
   research, so ~10 seeds per niche per run).

**Seed queries that worked:**
| Niche | Seeds (outliers found) |
|---|---|
| HIW | "how things work 3d animation" (22), "how jet engine works" (18), "engineering explained short" (6), "how a cpu works" (3), "how touchscreen works" (2), "how mri works" (1), "how noise cancelling works", "how gps works" |
| Space | "mars rover" (26), "moons of jupiter" (24), "black hole" (22), "solar system facts" (19), "saturn rings" (11), "europa ocean" (3) |

**What our last run found (2026-12-11):** HIW 386 Shorts scanned -> 52 outliers; 37/52 titles are questions; 16/52
contain a number; top topic word "jet engine" (x14). Space 280 scanned -> 101 outliers; 34/101 questions, 27/101 a number;
top words jupiter (23), mars (22), black hole (16-19).

**Pass:** >= 20 outliers per niche with URLs, a pattern summary, and units spent logged.

**Failures -> fix:** quota runs out -> fewer seeds, never more than the cap; results full of off-niche viral junk (dog
videos, anime edits) -> drop them by hand, they still count toward the word stats so read the table, not only the summary;
YouTube refuses video downloads ("Sign in to confirm you're not a bot") -> do NOT evade with cookies or client tricks;
use public still frames (`https://i.ytimg.com/vi/<id>/hq1.jpg`, `hq2.jpg`, `hq3.jpg` = ~25/50/75 %) or public copies on
other platforms.

Free alternative for quick demand checks (no quota): `yt-dlp --flat-playlist --print "%(view_count)s %(title)s"
"ytsearch20:how many earths fit inside jupiter"`.

### Step 2.2 Hook bank (copy the STRUCTURE, never the words)
**Goal:** every title uses a hook structure that has already gone viral in the niche.

Real outliers (views as of 2026-12-11) and how we adapted them:

**How Things Work**
| Pattern | Proven example (views) | Our adaptation |
|---|---|---|
| Counter-intuitive claim about YOU | "Your Fingers Never Actually Touch" (15.7M) | "Nothing you've touched has ever touched you" |
| How X becomes Y (transformation) | "How a Fan Becomes a Jet Engine" (6.6M); "How a Stack of Bricks Becomes a Skyscraper" (2.7M) | "How a fan turns into 100,000 horsepower" |
| How do they do the impossible-looking job | "How Drilling Finds Water Underground" (6.7M); "How Bridge Pillars Are Built in the Middle of the Ocean?" (172k) | cofferdams; Panama Canal locks; Hoover Dam cooled with ice-water pipes |
| You-did-it framing | "How You Accidentally Invented the Mechanical Typewriter" (7.3M) | "How you'd invent the CPU from sand" |
| Respect / fear | "MRI Magnets Are No Joke" (3.7M); "The Blade That Shouldn't Survive" (178k) | MRI; a turbine blade hotter than its melting point |
| Plain "How does X work?" + named mechanism | Wankel engine (3.5M); DC motor (611k); sky-shot firework (1.9M) | touchscreen, induction hob, GPS |
| History paradox question (faceless history channels, one had 9.3M views from 13 Shorts) | "How did 22 orphans save millions of lives?"; "Why pay to keep your future killer alive?" | smallpox vaccine carried in orphans; Apollo 13 square filter in a round hole |

**Space**
| Pattern | Proven example (views) | Our adaptation |
|---|---|---|
| Machine in trouble / survival story | "Why Curiosity May Have to Rip Off Its Own Wheels" (5.2M); "Built for 90 Days... Survived 14 Years" (209k) | Opportunity; Voyager still talking |
| Simple number question about a famous planet | "How fast does Jupiter spin?" (2.9M) | "How Many Earths Fit Inside Jupiter?"; "How Long Does It Take to Get to Mars?" |
| X from different distances / zoom | "Ton 618 from different distances" (8.1M); "Zooming 1000X Into Jupiter" (14.1M) | biggest star vs the Sun |
| What-if catastrophe | "What would happen if Earth fell into a black hole?" (5.2M); "If Sun Become Black Hole" (1.2M) | "What If the Sun Disappeared Right Now?"; "How Small Would Earth Be as a Black Hole?" |
| Fit / scale puzzle | "Which planets fit between Saturn and its rings?" (744k) | all planets between Earth and the Moon |
| Myth-bust | "The 2011 Jupiter Incident Is Fake" (1.5M) | candidate |

**Our own data agrees:** question / scale titles got 1,000-1,250 views at 24 h on a brand-new channel; "Subject: fact"
titles ("Io: The Most Volcanic World We Know") got 12-170. Question titles mean 468 at 24 h (n=10) vs "Subject: hook" 341
vs plain statements 147.

### Step 2.3 Topic selection rules
**Goal:** pick topics that people will stop for AND that we can explain visually.

**Rules:**
1. **Complex but explainable** (operator 2026-12-11: "super interesting but complex topics... something they don't know
   how it works but is also very hard to understand but explained in a simple digestible way"). Good: noise cancelling,
   GPS + relativity, touchscreens, MRI, jet engines, Li-ion batteries exploding, transistors/CPUs, magnetrons, QR error
   correction, induction hobs. Bad: simple gadgets whose answer is obvious.
2. **History-mechanism stories count** ("it can also be things like these"): HOW a real feat or trick worked (smallpox
   vaccine carried by 22 orphans, Panama Canal locks, Enigma, Apollo 13 CO2 fix, Roman concrete, Chernobyl's reactor).
   Title = a paradox question; open on the most surprising image; still show the mechanism one part at a time.
   Mix: ~70 % hard tech, ~30 % history mechanism.
3. **Space:** a scale or what-if question about something everyone knows (Sun, Earth, Moon, Mars, Jupiter, black holes)
   whose answer is a number. Measured: Sun topics mean 764 views at 24 h and Mars rovers 547 vs Saturn moons 114 and
   Jupiter moons 158. Named superlatives the viewer already knows beat named moons they don't (Ganymede, Io, Titan).
4. **Demand check:** a similar Short elsewhere has **>= 100k views** (yt-dlp search or the outlier table). No proof ->
   pick another topic.
5. **Visual check:** can every beat be SHOWN (a part moving, a number counted)? If a beat can only be said, drop it.
6. **Distinct:** not a re-skin of a Short posted in the last 30 days (same question with a swapped noun = no).
7. **Fact check possible:** a primary or reputable source exists for every number (NASA, Wikipedia with citations,
   manufacturer docs, papers).

**Scoring rubric (pick the top scores; ties -> the one with a bigger outlier):**
| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Demand (best similar Short) | < 100k | 100k-1M | > 1M |
| Curiosity (would a normal person ask it?) | no | maybe | yes, instantly |
| Visual payoff (a part acts / a number counts) | talk only | some | every beat |
| Surprise ("it doesn't X, it just Y") | none | mild | strong |
| Fit with what popped this week | none | same niche | variation of a winner |

### Step 2.4 Weekly topic plan
**Goal:** a 7-day list so production never waits for ideas, reshuffled daily by the brief (7.3).

**Actions:** fill template 10.6: per day, N titles (written as the final question), the hook pattern used, the demand
proof (URL + views), and status. Capacity rule: plan only what you can render at full quality (we measured ~35-50 min
render per Short on 4 cores; scene writing is the real bottleneck). Ramp cadence slowly (6.2).

Example (real plan, HIW, one week): freewheel; touchscreen; noise-cancelling; GPS + relativity; induction hob; microwave
magnetron; why Li-ion batteries explode; how a torn QR code still scans; 22 orphans carried the smallpox vaccine; MRI; jet
engine; Apollo 13 filter fix; how a fridge makes cold; how sand does maths; Enigma; camera sensor; Panama Canal lifts ships
over a mountain; Wi-Fi through walls; Roman concrete heals itself; airbag fires in 30 ms; Otis elevator safety brake;
hard-drive head flies 5 nm above the disk; wings lift; contactless card powered by the reader; atomic clock.

### Step 2.5 Study exemplars (when a new reference reel arrives)
**Goal:** turn a reel the operator likes into measurable numbers you can copy.

**Actions:**
1. Download where allowed (`yt-dlp URL`; if a platform asks you to sign in or prove you are not a bot, stop and use
   public stills or ask the operator for the file).
2. Contact sheets: `ffmpeg -i in.mp4 -vf "fps=1,scale=216:-1,tile=6x10" sheet1s.jpg` (1 frame/s) and the first 2 s at
   10 fps: `ffmpeg -t 2 -i in.mp4 -vf "fps=10,scale=216:-1,tile=10x2" first2s.jpg`.
3. Cuts: `ffmpeg -i in.mp4 -vf "select='gt(scene,0.25)',showinfo" -f null -` (note: smooth 3D camera moves are
   under-counted, so also count "picture changes state" by eye on the 1-fps sheet).
4. Transcript + pace: faster-whisper with word timestamps -> words/s, first-word time, sentence length.
5. Measure: hook wording, frame-0 content, hero size (% of frame height), caption size/position/colour, label style,
   numeral style, shot length, change rate, SFX density, ending.
6. Write a gap table "exemplar vs ours" and the top 5 changes ranked by impact/effort.

**What the exemplars measured (use these as defaults):**
| Measure | Value |
|---|---|
| First word | 0.0 s in 5/5 measured space reels |
| Pace | 2.9-3.8 words/s |
| Picture changes state | every 1-2 s (space), every 1-3 s (HIW); never > 4 s on one framing |
| Hard cuts | 0-3 per 50 s in the best 3D reels (change comes from camera motion) |
| Hero size | ~40-65 % of frame height, centred, pure black around it |
| Captions | tiny (~44 px at 1080 w) sentence-case top line at y ~0.17, words appear as spoken |
| Length | HIW hits 45-95 s; space scale questions 13-35 s |

---------------------------------------------------------------------------------------------------------------------------

## 3. Pre-production (paper first; nothing is rendered before this section passes)

Order is fixed: **title -> beat sheet -> question chain -> script -> Verified facts -> loop check on paper -> scene plan
(4.1)**. The title decides whether the topic is worth making at all.

### Step 3.1 Title
**Goal:** a title that makes a scroller need the answer.

**Rules:**
- The title IS the question (or paradox), <= 60 characters, object named in the first 3 words.
  Good: "How Many Earths Fit Inside Jupiter?", "How Does a Smoke Alarm Know There's a Fire?", "What If the Sun
  Disappeared Right Now?". Bad: "Io: The Most Volcanic World We Know" (12-170 views pattern), "X: the Y that Z".
- Use a hook-bank pattern (2.2). Name the pattern in the plan.
- A number in the title is good when the number is the payoff ("in 30 ms", "100,000 horsepower").
- No clickbait the video does not pay off; no "#shorts" needed (YouTube detects vertical <= 3 min).
- Vary title shapes across the channel grid: never 5 "Why does X...?" in a row (6.6).

**Pass:** <= 60 chars; a question or paradox; object in the first 3 words; pattern named; differs in shape from the
last 3 titles on the channel.

### Step 3.2 Beat sheet (write before any script line)
**Goal:** the skeleton that controls retention.

**Template (30-60 s HIW; scale down for 25-35 s space):**
| Beat | Seconds | Job |
|---|---|---|
| 01 HOOK | 0-3 | The question, spoken from 0.0 s, the hero already moving on frame 0. No logo, intro, title card or black frame. |
| 02 WRONG GUESS / PROBLEM | 3-10 | What people assume ("it bends the staple"; "Ten? A hundred? Lock in your guess.") - sets up the twist. |
| 03 SHIFT | 10-16 | "It doesn't X. It just Y." The one-sentence answer that reframes everything. |
| 04 PROOF / PARTS | 16-45 | Part by part: each part = one close shot + one visible action + one result. One huge counting numeral once. |
| 05 PAYOFF / TWIST | last 8-12 | An edge case or surprise ("that's why a dusty alarm goes off with no fire"), then the loop line into the hook. |

**Length targets:** HIW 45-65 s (exemplars 45-95 s); space 25-35 s (scale reels that win are 13-35 s). Our long space
Shorts (41-71 s) lost viewers between 10 % and 25 % on 14 of 25 retention curves.

**Pass:** every beat has seconds and a job; the hook is <= 3 s; the shift lands by ~16 s; the payoff contains a twist.

### Step 3.3 Question chain (the "never a moment to leave" rule)
**Goal:** every line answers the question the previous line opened AND opens a new one.

**Actions:** in the plan, make a table with one row per narration line:
| # | Line | Answers | Opens |
|---|---|---|---|
| 1 | How many Earths could you fit inside Jupiter? | - | how many? |
| 2 | Ten? A hundred? Lock in your guess. | (teases) | which is it? |
| 3 | Jupiter is 11 times wider than Earth. | how big is it? | so 11 Earths? |
| 4 | But that means it's also 11 times taller, and 11 times deeper. | why not 11? | what does that multiply to? |
| 5 | 11, times 11, times 11. That's 1,331 Earths worth of space. | the number | is that the answer? |
| 6 | But round planets can't fill every gap. | no, because... | so what's the real number? |
| 7 | So if Jupiter were a hollow shell, about 1,000 Earths could fit inside. | the real number | anything bigger? |
| 8 | And its Great Red Spot? That one storm is bigger than Earth. | a twist | (loop) |
| 9 | So next time someone asks you, | -> flows into line 1 | how many Earths... |

**Rules:**
- A line that only answers (opens nothing) is a scroll-away point. Rewrite with "but...", "so why...", a held-back
  reveal, or a number that begs a comparison.
- Nothing comes before the hook's question. The last line opens the hook's question again (= loop rule).
- Retention evidence: the drop between 10 % and 25 % of the video (BUILDUP flag) appeared on 14 of 25 of our old Shorts;
  the fix that the retention analysis points to is exactly this chain + one new fact per beat.

**Pass:** every row has a non-empty "Opens" except the last, which opens the hook.

### Step 3.4 Loop rule (operator 2026-12-11: "make it loop. like make it start on one scene and that should be the last scene. the last sentence should flow into the first")
**Goal:** viewers rewatch without noticing the restart (rewatches show as retention > 1.0 at the start of the curve).

**Rules:**
1. **Picture:** the LAST shot IS the FIRST shot: same framing, same object state, same camera pose. End the camera move
   exactly on the opening pose. No fade-out, no end card, no "follow for more", no "Next:" teaser, no long-video plug
   (the "full video on the channel" plug caused an end drop on 17 of 25 of our old Shorts).
   For rotating objects, make the rotation a whole number of turns over the Short (Earth turns exactly twice).
2. **Words:** write the hook as the second half of a sentence that the ending starts. Real examples:
   - "...So next time someone asks you," -> "How many Earths could you fit inside Jupiter?"
   - "So it never sees the fire. It only sees light where darkness should be." -> (hook) "How does the smoke alarm on
     your ceiling know there's a fire?" (callback version: ends answering the hook)
   - Pattern: "...and that's exactly why" -> "a smoke alarm screams before you smell anything."
   Read last + first line aloud as one sentence. It must sound natural.
3. **Audio:** music ends on the bar it starts on; no reverb tail; the last word lands on the final frame.
4. A comment prompt, if any, is on-screen text mid-Short ("COMMENT YOUR GUESS"), never an outro.

**Pass (paper):** last line + first line read as one natural sentence. **Pass (render):** 5.3.

### Step 3.5 Script for the ear
**Goal:** a script that sounds like an energetic human Shorts narrator and that the TTS reads correctly.

**Rules:**
- 3-4 spoken words per second (our voice runs ~2.9 w/s; exemplars 2.9-3.8). Sentences <= 12 words.
- Contractions, "you", questions. One stressed keyword per sentence (it becomes the highlighted caption word; list them
  in the plan's `emphasis:` line).
- One idea per sentence and per shot. One concrete analogy per Short.
- An original take: a comparison or "why it matters" line that is yours (monetisation gate).
- Read it aloud in your head. If it sounds like a textbook, rewrite.

**Numbers and the TTS (bugs we actually hit):**
| Situation | Do this | Why |
|---|---|---|
| Your voice pipeline has a number normaliser (digits -> words before TTS) | write digits in the script ("1,331", "95 decibels") so captions show digits | captions should show digits; speech gets words |
| No normaliser | write words ("one thousand three hundred thirty-one") in the speech text, digits in the caption text | TTS stumbles on digits |
| Years vs counts | the normaliser must say "1610" as "sixteen ten" but "2000 Earths" as "two thousand" (look at the next word: a unit word means a count) | otherwise "nineteen ninety Earths" |
| Plural possessive with a number | avoid: "1,331 Earths' worth". Write "space for 1,331 Earths" | our normaliser turned "Earths'" into "Earths's" (read "Earthses"). Fix: only add 's to SINGULAR names ending in s (Uranus' -> Uranus's); plural possessive "Earths'" -> "Earths" |
| "11 times 11 times 11" | write "11, times 11, times 11." (commas = pauses) | otherwise it rushes |
| Units | write "kilometres" or let the normaliser expand km, %, °C, km/s | "km" read letter by letter |
| Codes like 67P, BH1 | the normaliser splits them: "67 P", "B H 1" | |

**Whisper-friendly wording (the take check uses speech recognition; some words are always misheard):**
- Avoid short words that sound like other words in isolation: "tooth" was heard as "tuce" -> say "notch";
  "Earth" at a sentence start was heard as "urs" -> reword so "Earth" is not the first word after a pause.
- Avoid rare names when a common word works; put rare names in a pronunciation map (respellings such as "Eyeo" for Io).
- Never fix a mishearing by overriding the check; reword the line (5.4).

**Pass:** every sentence <= 12 words; contractions present; emphasis list written; no plural possessive next to a number;
every number in the narration also has a source line in Verified.

### Step 3.6 Fact verification (the "Verified" section)
**Goal:** every claim and number on screen or in the voice is true and sourced.

**Actions:**
1. For every factual sentence, fetch the source page NOW (record the date). Copy the supporting quote **verbatim**.
2. Note which beat each quote supports ("(beat 3)").
3. Show arithmetic explicitly ("11 x 11 x 11 = 1,331"; "37 kBq = 37,000 decays per second because 1 Bq = 1 per second").
4. If you simplify, say how and why ("NASA's hollow-shell figure 1,000 is below 1,331 because spheres leave gaps; best
   packing ~74 %").
5. Imagery: list each image with its source and licence (NASA = public domain; credit "NASA/JPL/Space Science
   Institute" etc.). Music/SFX: CC0 or CC-BY only (CC-BY needs a credit line in the description).
6. Mark illustrations ("parts are an illustration, not to scale") in the description.

**Pass:** every number in Narration appears in a verbatim quote or explicit arithmetic; every URL fetched within 7 days.
**Failure -> fix:** a number you cannot source -> cut the line or replace it with one you can source.

---------------------------------------------------------------------------------------------------------------------------

## 4. Production

### Step 4.1 Scene plan with density targets (the "never boring" engine)
**Goal:** something new happens on almost every word, measured before rendering.

**Actions:** one row per scene (= one beat, 2-6 s) in the plan (template 10.1) with these columns:
`| Scene | t0 | t1 | Words | Key anims | Moves | Components | 3D | Events | Part / shot / camera |`
- **Key anims:** act -> answer -> readable result chains (a pawl clicks and the drum turns; an Earth lands and the counter
  ticks). Count each once.
- **Moves:** distinct KINDS of motion in the scene (camera push, orbit, part slide, rotation, ghost fade, label fade,
  numeral count, impact). The same kind twice counts once.
- **Components:** parts moving or working together (each counted Earth counts).
- **3D:** yes if it is a modelled/lit 3D object, not a flat card.
- **Events:** caption word reveals + label/numeral appearances + SFX cues.

**Required (measured from exemplar reels):**
| What | Required |
|---|---|
| Key animations | >= 3 per scene AND >= 1 per 0.75 s |
| Different kinds of move | >= 4 per scene AND >= 1 per 0.6 s |
| Actions per spoken word ((key anims + moves + events) / words) | >= 2 on every scene, 2.5 average |
| Components working together | >= 12 per scene |
| Scenes with real 3D | >= 50 % (HIW: 100 %) |
| New camera angle | almost every phrase (one eased move or glide), never a drifting camera on a label |

**Calibration:** a beat that NAMES a part may hold the camera still on it (clarity), but the part must still do its job
on screen (>= 1 key animation). Density lives INSIDE the hero (its parts moving), not in clutter around it: **busy hero,
calm frame**. Space has no machine parts: count objects acting (each Earth that lands, each light pulse, each clock tick).

**Tool: plancheck (build it in 40 lines of Python).** Parse the markdown table (header row starts with `| Scene |`),
for each row compute d = t1 - t0 and fail when: key < 3 or key/d < 1.333; moves < 4 or moves/d < 1.667; components < 12;
(key + moves + events)/words < 2. Fail when 3D share < 50 %. Exit 1 on any failure and print each one.

**Honest note:** our own stapler plan FAILED plancheck on most beats (one part held still per beat, 0-1 key anims) and the
fix listed was continuous working motion (spring pusher feeding the strip, handle return spring, paper flexing, a second
staple fired on the callback) and roughly double the SFX/label events. Use the gate to find what to add, never pad numbers.

**Pass:** plancheck exit 0 (or every failing beat is a "naming" beat with >= 1 key animation, listed in the plan).

### Step 4.2 Visual rules (judge every frame on these first)
The #1 rule (operator 2026-12-08): **"the main thing is the actual smoothness of the visuals, and how clear everything is.
the cuts/camera work is smooth and you can see exactly what is going on, down to the fine details."**

| Rule | Measurable spec |
|---|---|
| Dark stage | pure black background (#000). No white sections, no white flashes, no gradients, textured floors or props behind the hero. Mean frame luma <= 0.35; <= 8 % of pixels >= 0.86. Roll highlights off so whites top out ~0.85. Paint big props mid-grey. |
| One subject per shot | the hero fills **45-65 % of frame height** (never < 35 %), centred, sharp. Context parts ghosted to <= 15 % (<= 6 % while a profile/tooth is named). |
| Lighting | product-shot key light + rim light separating the hero from black; no murky or dim shots; no glare blowing out detail (chrome roughness >= 0.25, non-hero faces matte rough ~0.55). |
| Realism | model every part from a reference photo (proportions, seams, screws, vents, labels); PBR materials with real roughness/metalness; soft contact shadows; studio HDRI. No flat saturated colour fills. |
| No fake particles | NO glowing motes, dust, bokeh specks or "firefly" particles, ever (operator: "i hate the weird firefly effect"). Physical particles (steam, sparks, water, smoke) are fine; smoke on black = few large soft low-alpha puffs (alpha <= 0.05), never specks. |
| No text over objects | captions, labels, numerals sit only on empty background (4.6). |
| Inside views | open the case step by step (cover unclips with a small impact, lifts, glides off-frame), then ONE internal part per shot: that part lit + labelled, everything else ghosted to ~20 %, the path (light, air, current) drawn on top as a growing tube with travelling dashes (no particles). Pull back to the whole opened object between internal macro shots ("where am I"). Never zoom into something that blocks the view; x-ray (ghost) whatever is in front. |
| Hands / people | faceless, well-proportioned gloved hand for scale/action (nitrile-blue glove, tapered fingers, ribbed cuff); no mannequin capsule hands. |
| Space look | realistic planets from public-domain NASA maps on pure black, a few faint fixed stars; to scale wherever we say so ("SIZES TO SCALE" tag top-right, tiny source tag top-left "NASA"). |
| Framing language | wide establishing -> close part -> close part -> back to wide. Same in every Short. |

### Step 4.3 Camera: glides, not cuts
**Goal:** zero hard cuts, zero jerks, the camera settled on a part before it is named.

**Rules (numbers):**
- Within a shot: the camera is static or does ONE slow linear drift (push 0.12-0.28 of the distance, orbit 6-22 deg).
- Between shots: if the set and object state are the same -> **GLIDE** over 0.5-0.8 s with smootherstep easing
  (`s(x) = 6x^5 - 15x^4 + 10x^3`, zero velocity and acceleration at both ends). If the set or state changes ->
  **DISSOLVE** 0.4-0.8 s: render both live shots and mix them with the eased weight.
- The camera ARRIVES on a part >= 1.5 s before the narration names it and HOLDS until the sentence ends. While a part is
  named (from 0.4 s after the sentence starts to its end): no cut, turn <= 4 deg total, drift <= 16 % of the look distance.
- Anywhere: between two consecutive frames the camera moves <= 15 % of the look distance and turns <= 8 deg (except
  inside a declared dissolve).
- Never move while a label is on screen.
- Follow a moving part's live world position (e.g. a pawl on a turning hub: hub turns ~4 deg/s while it is named).
- Framing distance: `dist ~ object_width / (0.30 x fill)` with fov ~30 (fill = 0.45-0.65). For a small part:
  `dist ~ part_size / (0.27 x 0.5)`.
- Long thin heroes: 3/4 view, width-limited framing. Big flat props (paper, door): low side profile (elevation 6-8 deg)
  or top-down so they foreshorten.

**How to build a shot rig (three.js):** define shots as `{t, pose(t) -> {pos, look}, body(t) -> set visibility/ghosting/
labels}`. For frame time t: find the current shot; if t is inside a transition window, either interpolate the two poses
with smootherstep (glide) or render shot A and shot B and mix the two images with alpha = smootherstep weight (dissolve).
Make `body()` stateless (it may run 2-3 times per frame). Ramp every state change (ghosting, feature light) from the shot's
start, never as a step.

**Caption-safe framing:** before rendering, sample each shot at 8 times, compute object screen boxes (4.6) and move the
shot down (<= 0.14 of the frame) or dolly out (<= 1.5x) until no object enters the caption band.

### Step 4.4 Impact frames
**Goal:** the key moments hit physically.

**Spec:** 5-7 per Short (space: 4-6), on the key beats only (button bottoms out, alarm fires, the numeral lands, a part
clicks in, the answer appears). Each = an **eased camera zoom punch-in** (zoom +6 %, attack >= 4 frames (0.14 s), release
~0.3 s) + an SFX hit (impact/click/thud/clunk to fit) + optional subtle glow. **No white flash, no chromatic aberration.**
Strength 0.45 (small click) to 1.0 (the big event). Write every impact as a cue `{t, type, impact: true, dur}` into
`NAME.sfx.json` next to the video: the motion and flash checks whitelist ONLY those frames.

### Step 4.5 Motion with weight
- Eased curves only (power2/expo in-out; overshoot on snaps). No linear moves for objects, no teleports.
- Falling/colliding things use physics (closed-form or a physics engine such as rapier/cannon) so they bump, roll, settle.
- Velocity must be continuous: a frame-to-frame velocity jump > 25 % of the local speed is visible stutter (5.1 objdump).
- Fixes for stutter: cubic splines, damped springs, integrate velocity, smooth noise for shake (never a step); extra
  hold/withdraw keyframes so a hand never overshoots into the object.

### Step 4.6 Captions, labels, numerals, and text safety
(The owner, 2026-12-22: captions are now big and low with no black band, drawn by KIT.msCaptions. The caption lines below are kept as history.)
**Captions (copied from the best exemplar, measured frame by frame):**
- One small sentence-case line near the top: y ~0.165-0.17 of the height, ~44 px at 1080 w (58 px max), wrap at 0.6 W,
  max 2 lines.
- Words appear AS SPOKEN (word times from Whisper, 4.8): words already said grey, newest word white, the keyword on a
  pale-blue pill (HIW) / cyan #5CE1FF (space).
- Caption groups of 2-7 words (merge groups shorter than 4 words into a neighbour).
- An opaque black **matte** from the top to y = 0.205 (feathering to clear by 0.27) so the caption always sits on black.
- Space variant: bold all-caps 1-3-word chunks at y 0.70 with a cyan keyword + a top headline (the beat's number or label,
  the answer number yellow and huge with a source line "EARTHS · NASA").

**Labels:** max 2 on screen; tiny thin caps (~25 px) with a hairline to the part, beside it, never on it, never in the
caption band. In a light area use dark ink. A label never moves more than 5 % of the frame width in one frame while its
part is still.

**Numerals:** ONE huge white numeral per Short (two at most), mid-frame on empty black, that COUNTS UP to its value
("210", "6 mm", "1,331", "58,000"); tiny unit + source line under it; an impact on landing. Give the counting numeral a
stable id and put the changing value in a separate field (otherwise the auto-SFX blips on every frame).

**Text safety ("no text should overlap the things in the video"):**
1. Every frame, render the counted meshes flat-white into a tiny buffer (72x128) and take each object's screen box.
   Skip backgrounds (floors, planes >= 150 units, lines/points, additive or opacity <= 0.2 objects).
2. Place labels/numerals only where they have >= 56 px clearance from every box; fade them out if clearance drops to 40 px.
3. Check: FAIL any frame where any visible text rectangle intersects any object box (5.1 layoutcheck). Probe this
   BEFORE rendering by stepping the scene without drawing (seconds instead of minutes).

### Step 4.7 Sound design
**Goal:** sound that shapes attention (retention graph flat instead of a cliff).

**Rules:**
1. **SFX on EVERY visual event:** pop on appear, whoosh on move/transition, click/clunk on contact, tick on counters, hit
   on impacts, the real sound of the event (an alarm = 3 beeps).
2. **Tonal riser into each key moment**, peaking ON the impact, then the hit.
3. **Add silence:** the music bed drops to nothing for **0.6 s** before each key moment (50 ms fades), so the hit and the
   next line land. Voice and SFX are untouched.
4. **Sparse, dynamic music** under the voice; never a dense constant "corporate" bed.
5. A visual change at the moments the voice stresses.
6. **Licences:** CC0 only for SFX (e.g. Openverse with `license=cc0`), music CC0 or CC-BY (credit line in the description).
   Never NC (non-commercial) or ND assets. Keep a manifest: file, source URL, licence, author.
7. Do not reuse the same music track within an account's last 10 Reels (Instagram audio fingerprint, 6.7).

**How to build the SFX bus (numpy):**
- Cue sources: (a) hand cues from the scene (`sfx('clunk', t)`); (b) timeline auto-cues: a whoosh 0.1 s before every beat
  after the first, a low hit at 0 s, a soft riser into the last beat; (c) overlay auto-cues: first appearance of a label ->
  blip, numeral tick -> tick, tracked object stops -> clunk at the contact frame; (d) a riser on every impact cue.
- Merge: sort; drop same-type cues within 0.12 s; cap at 3 cues starting in any 1 s window (drop the lowest priority:
  impact 9 > clunk/thud 8 > crack/alert 7 > whoosh/riser 6 > pop/blip 4 > click 3 > tick 2 > hum 1).
- Levels (peak dB relative to the voice's 95th-percentile short-term peak; calibrated on an exemplar's separated stems):
| Type | dB | Type | dB | Type | dB |
|---|---|---|---|---|---|
| impact | -5 | clunk | -7 | thud / shatter | -8 |
| whoosh | -9 | crack | -9 | whoosh_long | -10 |
| rumble / zap / alert | -11 | riser / downer / pop / switch | -12 | blip / click / open / close | -13 |
| ding | -14 | scrape | -15 | tick / hiss / sparkle | -16 |
  Transients start AT the cue time; swells (whoosh, riser) peak at it. Sustained beds (hiss, hum, rumble) duck 4 dB more
  while the voice speaks.
- Music: duck to **-24 dB under the voice** while speaking, **-15 dB in gaps**; apply the silence drops.
- Master: sum voice + music + SFX, peak-normalise to 0.98, then two-pass ffmpeg `loudnorm` to **-14 LUFS integrated,
  true peak -1.5 dBTP**.
- Proof: render a 15 s audio-only mix of any window before the full build to judge levels by ear.

### Step 4.8 Voice generation procedure
**Goal:** a glitch-free human-sounding narration plus exact word timings.

**Procedure (per Short):**
1. **Lock the script text first** (re-narration costs 5-25 min; probe looks with the old timing meanwhile).
2. Split into chunks: one per sentence; a sentence of <= 2 words joins the next; a sentence > 30 words splits at a comma.
3. Speech text per chunk: apply the number/unit normaliser and the pronunciation map (respellings). Captions keep the
   original text.
4. Cache key = sha1(voice settings version + chunk text). If cached, reuse.
5. Generate a take (seed = hash + try number). Trim leading/trailing silence. Cut any silence inside the sentence longer
   than 0.28 s down to 0.16-0.24 s (model hesitations).
6. **Take check with Whisper** (word timestamps, beam 5, no VAD, `condition_on_previous_text=False`). Normalise both
   sides the same way (numbers spelled out, UK/US spellings, ordinals) and compare with difflib. Reject the take if:
   - word errors > max(1, 8 % of the words) (a 1:1 near-spelling with similarity >= 0.6 is not an error);
   - first word starts > 0.5 s in; or > 0.7 s of audio after the last word;
   - any gap between words > 0.6 s;
   - pace outside 1.6-5.2 words/s (sentences of >= 4 words).
   Retake with a new seed, **up to 4 tries**; keep the best; log a WARNING if even the best fails (then reword, 5.4).
7. Loudness-match each take (speech-frame RMS to a fixed target).
8. Join with the pause model: after a comma 0.10-0.18 s, sentence end 0.22-0.32 s, between scenes 0.32-0.45 s, section
   change 0.45-0.60 s (HIW also inserts 0.65-0.9 s before each part change so the camera can move). Vary within the range.
9. **10 ms fades at every splice and both edges** (hard cuts in not-quite-silent audio click).
10. **Word timings for captions and visuals:** align the script tokens to Whisper's words in SPOKEN form: expand a digit
    token ("1,331") into its spoken words ("one thousand three hundred thirty-one") before matching, then give the
    token the span of those words. Matched words take Whisper's times; a replaced run shares the heard span; a missing
    run is spread over the gap by letter count; times are forced monotonic. (Without this, every number's caption and
    visual cue was mistimed.)
11. Write `NAME.timing.json`: beats with start/end, every word with start/end, caption groups.

**Pass:** every take score 0 (or reworded); dry voice passes the glitch gate (5.1 audio QA); total pace 2.8-3.5 w/s.

### Step 4.9 Render: stills first, then the full build
1. **Stills sheet (~45 s):** render one frame per beat (plus frame 0 and the last frame) into a contact sheet. Compare it
   side by side with the exemplar sheet. Fix the look (size, darkness, labels, text safety) BEFORE a full render.
2. **Pre-render probes (seconds, no drawing):** text-over-object probe, view/occlusion probe, camera-vs-narration probe,
   object-jerk probe (5.1). Fix and re-probe.
3. **Full build:** frames (4 parallel browser pages, supersampled) -> overlay (captions, labels, numerals) -> encode ->
   audio mix -> mux -> contact sheet. Keep `NAME.sfx.json`, `NAME.timing.json`, `NAME.music.json` next to the mp4.
4. Run the render through a queue: one render at a time, forever, with statuses `ready -> rendering -> done | failed
   (+reason)`; a crashed "rendering" entry resumes; a PASS adds the Short to the upload queue.
5. Build from a clean checkout of the code (e.g. `git worktree`) if other agents are editing the tools, so the cached
   voice/timing match the code.

---------------------------------------------------------------------------------------------------------------------------

## 5. QA gates before upload (all must pass)

### Step 5.1 Automated checks (run in this order; each exits 1 on failure)
| # | Check | What it measures | FAIL when | How to build it |
|---|---|---|---|---|
| 1 | **plancheck** | scene density in the plan | any 4.1 threshold missed | parse the plan table (4.1) |
| 2 | **viewcheck** | the labelled part is visible | a labelled part is occluded (> 30 % of its box hidden even after auto x-ray), tiny (< 4 % of the frame) or off-screen for > 0.3 s | step the scene at 108x192 without drawing; per labelled part raycast/compare its box against boxes in front; also warn if the camera is inside an object |
| 3 | **layoutcheck** | text placement | two text rectangles overlap for >= 4 frames; a label covers a part; ANY text rectangle intersects ANY object box in ANY frame; a label jumps > 5 % of frame width in one frame while its part is still | per frame: caption rect + label rects + object boxes (4.6) |
| 4 | **narrcheck** | camera vs narration, hard cuts | while a part is named (0.4 s after sentence start -> end): a cut (jump > 6x the median step and > 1 unit), turn > 4 deg total, drift > 16 % of look distance. Anywhere: per-frame move > 15 % of look distance or turn > 8 deg outside a declared dissolve | dump camera pose per frame (no render) |
| 5 | **audio QA (transcript)** | the finished video says the script | WER > 0.08 after normalising numbers/units/spellings; a pause inside a sentence > 0.9 s, after a comma > 1.15 s, anywhere > 1.6 s (outside the first 3 s / last 8 s); more 0.55 s+ silences than sections + 3 | faster-whisper `small.en` on the final audio; difflib against the "Narration" section |
| 6 | **audio QA (glitch)** | splice clicks, spikes, dead air in the DRY voice | a sample jump > 0.05 (relative to speech RMS) next to inserted digital silence; an isolated sample-step spike against the local level; any silence > 0.6 s not at a planned pause | numpy on voice.wav; planned pauses from the timing file; `ffmpeg -af silencedetect=n=-38dB:d=0.6` |
| 7 | **motioncheck** | frozen or violent stretches | any 0.5 s window below 0.0055 (frozen); > 6 consecutive windows above 0.15; any window above 0.7 | ffmpeg -> crop picture area, scale to 27x28 grey, z-score each frame (subtract mean, divide by std+1), mean abs diff of consecutive frames, averaged per 15-frame window. Impact cues whitelisted for the high tests only |
| 8 | **flashcheck** | single-frame flashes + brightness | a frame differs from BOTH neighbours by > 25 (mean abs diff, 54x96 grey, 0-255) while the neighbours match each other (diff < 0.3x); mean luma > 0.35 or > 8 % pixels >= 0.86 in any frame | ffmpeg rawvideo + numpy; impact cue frames [t - 1 frame, t + dur + 2 frames] whitelisted for flashes only |
| 9 | **objdump** | object stutter | any tracked object's frame-to-frame velocity change > 25 % of its local speed (floors 1 unit/s, 20 deg/s); a scene that tracks no objects also fails | step the scene, sample world position/rotation/scale of tracked objects per frame |
| 10 | **loop check** | frame 0 = last frame | see 5.3 | ffmpeg grabs + numpy |
| 11 | **loudness** | final mix | integrated not within -14 +/- 1 LUFS, or true peak > -1.5 dBTP | `ffmpeg -i v.mp4 -af loudnorm=print_format=json -f null -` |
| 12 | **format** | the file | not 1080x1920, not 30 fps, not H.264 yuv420p, no audio, > 3 min (YouTube) / > 90 s (Instagram Reels via API) | ffprobe |
| 13 | **duplicate** | the file is new | sha256 already in the uploads ledger; or frame fingerprint too close to an earlier post (6.7) | sha256 + dHash |

Calibration notes (so you trust the numbers): truly frozen stretches score 0.001-0.005 in motioncheck, slow-but-alive
drift 0.008-0.012; good voice tracks have splice edge jumps <= 0.003 while injected hard cuts measure 0.64-4.5; the
exemplars' dark frames have 2.6-3.9 % near-white pixels at the 95th percentile.

### Step 5.2 Manual watch-through checklist (full resolution, with sound, every Short)
- [ ] Frame 0: the hero is big, lit and already moving; no black/empty frame; the voice starts at 0.0-0.2 s.
- [ ] First 3 s: the question is clear in sound AND picture.
- [ ] Every cut point: play 3 s around each transition. Glide or dissolve only; no jump, pop, flicker or drift.
- [ ] Every named part: the camera is already there and still; the part is big, sharp and unobstructed.
- [ ] No text over any object in any frame; captions on the black band; max 2 labels.
- [ ] Nothing glows like fireflies; no white flashes; nothing too light.
- [ ] Voice: no clicks, cut syllables, robotic or random pauses; numbers said correctly ("one thousand three hundred
      thirty-one", not "Earthses"); captions and visuals land ON the spoken number.
- [ ] SFX on every visual event; risers into impacts; the 0.6 s silence before key moments is audible; music never buries
      the voice.
- [ ] Last 5 s: the loop (5.3).
- [ ] Facts: every on-screen number matches the Verified section.
- [ ] Compare one still per beat with the exemplar sheet: same darkness, hero size, caption style.

### Step 5.3 Loop check
1. `ffmpeg -i v.mp4 -vf "select=eq(n\,0)" -vframes 1 first.png` and `ffmpeg -sseof -0.05 -i v.mp4 -frames:v 1 last.png`.
2. Put them side by side. Measurable: on 108x192 grey, mean abs difference <= 4/255 (same pose, same object state).
3. Listen: `ffmpeg -sseof -3 -i v.mp4 tail.wav`, `ffmpeg -t 3 -i v.mp4 head.wav`, concatenate, play. The last line must
   flow into the first as one sentence; no reverb tail; no music jump.
**Failure -> fix:** poses differ -> end the last camera move on the exact opening pose (reverse the hook's move); object
rotation differs -> make it a whole number of turns over the total length.

### Step 5.4 Never loosen a gate; fix the scene
| Check fails | Wrong response | Right response |
|---|---|---|
| motioncheck "frozen" on a calm shot | lower the threshold | add mechanism motion (a part working), a slow push 0.2-0.28 + elevation change 6-12 deg, or a same-state glide mid-sentence. Never add particles |
| flashcheck flicker | raise --thr | find the toggling material/visibility at that time; ramp it (see 8.2 visibility bug) |
| impact fails flash/motion | raise limits | declare it as an impact cue (4.4); never a raw light flash |
| layoutcheck onobject | shrink captions | reframe (shot down/dolly out), ghost context parts (<= 0.15), move/retime the label |
| brightness | exempt the frame | darken: no white sets, mid-grey props, highlight roll-off |
| **audio QA: Whisper mishears a correct word** (e.g. "tooth" -> "tuce", "Earth" -> "urs") | override the check | **reword the line** with a synonym or a different word order ("notch" instead of "tooth"), re-narrate that sentence, re-check |
| audio QA: number/unit mismatch ("sixty" vs "60", "megahertz" vs "MHz") | override | add the alias to the normaliser so both sides compare in the same form |
| audio QA: huge WER with clean audio | override | Whisper copied the Title-Case prompt; re-run without an initial prompt |
| glitch flag (splice click / spike / unplanned silence) | override | delete that sentence's cached take and re-narrate; a click at an inserted silence = a missing 10 ms fade |
An override is allowed ONLY for a documented false positive of the checker itself, recorded with the exact flags it covers,
and it expires when the flags change. Mishearings are not false positives of that kind: reword.

### Step 5.5 Operator review gate (if the operator wants it)
For a new channel or a new style, the operator may require approval: an upload queue entry needs `"accepted": true`
before it is uploaded. Send the finished mp4 + the check report + a one-line summary; set `accepted` only after an explicit
yes. (After the operator deleted all early HIW Shorts on 2026-12-10, HIW uploads required acceptance.)

---------------------------------------------------------------------------------------------------------------------------

## 6. Publishing

### Step 6.1 Publish slots (YouTube)
**Goal:** Shorts go public at fixed, spread-out times; nothing collides; each Short gets a fair test.

**Our grid (UK time):** every 1/10 of a day from midnight: 00:00, 02:24, 04:48, 07:12, 09:36, 12:00, 14:24, 16:48,
19:12, 21:36. A channel posting 4/day uses 09:36, 14:24, 16:48, 19:12.

**Slot picker algorithm:** taken = all `publishAt` of active (not deleted, not archived, not replaced) uploads. For day d
from today: for each grid time (converted from UK to UTC: UK = UTC+1 from the last Sunday of March to the last Sunday of
October), skip if taken or less than 2 h from now (25 min if you are sure the file is final); stop at the per-day cap;
return the first free slot. Archived/deleted uploads free their slots.

### Step 6.2 Cadence (how many per day)
- **Data:** posting more cut BOTH per-Short and total reach on our space channel: 5 Shorts/day -> 4,376 and 2,503 total
  views at 24 h; 6-8/day -> 1,006 and 806 total (median per Short fell from 528-1,018 to 98-122). Confounded by topic,
  but the safe reading is: fewer, better Shorts until a style is proven.
- **Ramp:** 1-2/day while a style is unproven (common creator advice: "copy competitor hooks, post 1-2x per day, double
  down on what works") -> 4/day -> 6/day -> 8/day -> 10/day, each step only if (a) every Short passes every gate, (b) every
  Short is a distinct story, (c) per-Short 24 h views did not fall at the previous step.
- A Short posted the same day as a long video it was clipped from must publish AFTER the long.

### Step 6.3 Metadata (META.json; template 10.3)
| Field | Rule |
|---|---|
| title | the question from 3.1 (YouTube max 100 chars; keep <= 60) |
| description | 1-2 lines that restate the question + the answer teaser, then "Sources:" with URLs from Verified, then licence-required credits ONLY (CC-BY music line, image credits like "Jupiter map: NASA/JPL/Space Science Institute"), then "Illustration, not to scale" if true. **No** "made by AI", no tool credits, no voice/engine/font/HDRI boilerplate (operator 2026-12-11: descriptions are "just the description") |
| AI disclosure | through the platform flag: YouTube `status.containsSyntheticMedia = true` (altered/synthetic content); not in the text |
| tags | 5-10: niche words + object + mechanism ("howitworks", "engineering", "3danimation", "smoke alarm", "photoelectric") |
| categoryId | "28" (Science & Technology) |
| defaultLanguage / defaultAudioLanguage | e.g. "en-GB" |
| license | "creativeCommon" (CC BY) if every asset is yours or CC0/public domain; else "youtube" |
| selfDeclaredMadeForKids | false |
| privacyStatus | "private" + `publishAt` (UTC ISO, e.g. "2026-12-11T09:36:00Z") |
| comment prompt | only questions we can honestly answer ("Comment your guess", answered in a pinned reply). Never "comment X and I'll send you..." promises we cannot keep |
Run a description cleaner before upload that drops lines matching AI/tool boilerplate.

### Step 6.4 YouTube upload (resumable)
1. Refuse if the file's sha256 is already in the uploads ledger.
2. `POST https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status` with the JSON body
   (snippet + status) and headers `X-Upload-Content-Length`, `X-Upload-Content-Type: video/mp4` -> `Location` = session URL.
3. `PUT` the file in 8 MiB chunks (multiple of 256 KiB) with `Content-Range: bytes a-b/size`. 308 = continue from the
   `Range` header; 200/201 = done. On a network error, `PUT` with `Content-Range: bytes */size` to ask where it got to;
   back off 2^n s (max 60 s), give up after 5 stalls.
4. Log the call (uploads bucket) and append `{t, file, sha256, bytes, id, title, privacyStatus, publishAt}` to the ledger.
5. Verify: the response says `privacyStatus: private` and the right `publishAt`. Use a lock so only one uploader runs per
   channel (a race once double-scheduled a Short).
6. Stop quietly on `uploadLimitExceeded`; the queue retries next hour.

### Step 6.5 Instagram cross-post at the same minute
1. Every minute, a watcher lists YouTube uploads going public within the next 15 min that are not yet on Instagram.
2. It finds the local file by **sha256 = the ledger's sha256** (never by file name; an older render with the same name
   was once nearly posted).
3. Caption = the YouTube title without "#shorts" + a blank line + 4 niche hashtags (e.g. `#howitworks #engineering
   #3danimation #science`; space: `#space #astronomy #universe #science`).
4. Runs the duplicate gates (6.7), then the publish flow (1.3): container created ~15 min early, waits until FINISHED,
   publishes at the YouTube `publishAt` minute.
5. Trial reel by default (`trial_params={"graduation_strategy":"SS_PERFORMANCE"}`); on subcode 2207081 -> normal reel,
   remember the block for 7 days.
6. Records `{key, id, at, trial, music, fp}` in `instagram_posted.json`. A lock file per Short (valid 3 h) prevents a second
   poster for the same Short.

### Step 6.6 Monetisation gate (YouTube "inauthentic content" policy, renamed from "repetitious content" on 2025-07-15)
YouTube does not monetise "AI-generated content made with generic or unoriginal templates giving the impression of mass
production without adding the creator's original, authentic insights or perspective". Reviewers judge the CHANNEL as a whole
(main theme, most-viewed and newest videos, titles, thumbnails). Therefore every Short must:
- tell its own story (different question, structure and payoff; never the same template with a swapped noun);
- carry an original take (a surprising angle, comparison or "why it matters" line), with sources listed;
- vary titles and first frames across the grid (no "Why Does X...?" x 10 in a row);
- keep a recurring identity (same voice, look, caption style is GOOD: consistency is allowed, copy-paste is not).
Volume never beats originality.

### Step 6.7 Duplicate, fingerprint and music rules (why: Instagram throttling)
**What happened:** another account of the operator got "Your trial reel won't get much reach because it looks like
something you've shared before" on 8 reels that were variants of one template. So:
- NEVER post variants or re-edits of one video; never re-post; never cross-post the same video to BOTH Instagram accounts.
- Never reuse a music track within the account's last 10 Reels.
- Never use the same first frame or title pattern back to back.
- **Frame fingerprint gate (build it):** take 8 evenly spaced frames (at (k+0.5)/8 of the duration), compute a 64-bit
  dHash for each (grey, resize to 9x8, bit = pixel > right neighbour). Refuse the post if >= 3 of the 8 hashes are within
  10 bits (Hamming distance) of the same frames of any earlier post on this account, or if the first frame is within 6 bits.
- Same key already posted on any account -> refuse.

---------------------------------------------------------------------------------------------------------------------------

## 7. After posting

### Step 7.1 The 48 h hands-off rule (and audience hygiene)
- **Do not touch a post for 48 h:** no title, description, thumbnail or privacy edits while the platform is still
  testing it and the numbers jump around. Judge only after 48 h.
- **Never push our Shorts to friends, family or off-niche groups:** off-target viewers teach the algorithm the wrong audience.
- **No self-rewatching** to "boost": repeat views from one viewer count about once and look like low-quality engagement.
- Never delete-and-reupload a Short to "retry" it inside 48 h. Replacing a scheduled (still private) Short with a fixed
  build before it goes public is fine.

### Step 7.2 Metrics to pull and when
| When (after public) | Pull | From |
|---|---|---|
| 2 h | views, likes (like rate = likes / views) | YouTube `videos.list?part=statistics` (1 unit per 50 ids); IG media insights |
| 24 h | views, likes, comments, avg view duration (s), avg % viewed | Data API + YouTube Analytics `reports.query` (metrics `views,averageViewDuration,averageViewPercentage`, filter `video==ID`; data lags 1-3 days, days are Pacific) |
| 48 h | the verdict snapshot: all of the above + "viewed vs swiped away" (Shorts feed) + retention curve | swipe-away is in YouTube Studio only (Analytics -> the Short -> Engagement), not in the API: read it manually or ask the operator for a screenshot; retention curve = Analytics `audienceWatchRatio` by `elapsedVideoTimeRatio` |
| 72 h | views (growth after the test phase), likes, subs gained | Data API + Analytics |
| Instagram 24/48/72 h | views/plays, reach, likes, comments, shares, saves, average watch time | `GET /{media-id}/insights?metric=...` (metric names change between API versions: check the current Reels metric list first) |

**How to compute "views at 24 h" honestly:** take hourly-ish snapshots into `stats.jsonl`; interpolate between two
snapshots up to 12 h apart around publish + 24 h; if no snapshots, fall back to Analytics daily views summed over whole
Pacific days (an upper bound; mark it).

**Retention flags (from the curve):** HOOK = lost > 45 % by 10 % elapsed; BUILDUP = falls > 0.35 between 20 % and 80 %;
PAYOFF = falls > 0.20 between 80 % and 100% or the last 20 % falls faster than the middle.
| Flag | Fix to try next time |
|---|---|
| HOOK | open a loop / surprising true fact in the first 2 s, the object moving on frame 0, no intro |
| BUILDUP | question chain (3.3): end every line on tension; one new fact per beat; a new visual state every 1-2 s |
| PAYOFF | close the opening loop with a real number earlier; keep a stake to the end; no plug/outro; loop rule |

**Benchmarks we observed (new channels, small numbers, use as floors not goals):**
| Metric | Weak | OK | Good |
|---|---|---|---|
| Views at 24 h (brand-new channel) | < 100 | 100-900 | > 1,000 (our best: 1,214) |
| Avg % viewed (40-70 s Short) | < 45 % | 45-60 % | > 60 % (our best: 63 %) |
| Retention at 10 % elapsed | < 0.9 | 0.9-1.05 | > 1.05 (rewatches) |
| Like rate | < 3 % | 3-5 % | > 5 % (first dark-kit HIW Short: 6.7 % at 2 h) |
Target for the method: 100k-1M per Short, which needs the feed to widen the test: high "stayed to watch" (low swipe-away),
APV near or above 70-100 % for short Shorts (loops), and likes/comments/shares.

### Step 7.3 Daily brief: popped / flopped / film next (every morning; template 10.4)
1. Per channel, list Shorts public in the last 72 h with views at 24 h, APV, like rate, retention flags.
2. **Top 3 (popped)** and **bottom 3 (flopped)**, each with the likely reason: topic, title shape, first-3 s (frame 0 +
   hook line), length, retention flag, publish day/time, volume that day.
3. **Film next (3 topics):** variations of whatever popped (same pattern, new object) + 1-2 niche outliers from 2.1
   (other channels' Shorts beating their own median 5x+ in the last 14 days).
4. Feed straight into today's plan (title first).

### Step 7.4 Doubling down
When a Short beats the channel's median 24 h views by >= 3x (or crosses 10k):
- Make 2-3 more Shorts with the SAME hook pattern and topic family, NEW objects (Sun size question popped -> Jupiter,
  black hole, Mars distance). Never a re-edit of the winner (6.7).
- Move them to the next free slots.
- Write down what was different about the winner (topic, title, frame 0, length, pace) in the playbook taste log.
When a whole style flops for 10+ Shorts at a fair cadence, change ONE variable at a time (look, length, title shape) and
measure the next 10 against the previous 10 at 24 h, APV and the 10 % -> 25 % retention drop.

### Step 7.5 Replies and comments
Reply briefly and like a human (short, no sign-off), but never claim to be a person. Answer guess prompts with the
sourced number. Pin the answer comment if the video asked for guesses.

### Step 7.6 Logging lessons back into this playbook
- Every operator comment: quote it verbatim with the date in section 8.1, then turn it into a measurable rule in the
  right step.
- Every new failure: add a row to 8.2 (symptom -> cause -> fix).
- Every result: one line in a research log (date, what, data, result).
- Weekly: re-read the playbook top to bottom and delete rules the data contradicts (note the change with the date).

---------------------------------------------------------------------------------------------------------------------------

## 8. Operator taste log and failure -> fix table

### 8.1 Operator taste log (verbatim, newest first; each quote -> the rule it became)
| Date | Quote | Rule |
|---|---|---|
| 2026-12-11 | "make it loop. like make it start on one scene and that should be the last scene. the last sentence should flow into the first" | Loop rule (3.4, 5.3) |
| 2026-12-11 | "more about super interesting but complex topics. this way people get invested. something they don't know how it works but is also very hard to understand but explained in a simple digestible way" | Topic rule 1 (2.3) |
| 2026-12-11 | "it also doesn't just have to be how items work, it can also be things like these" (with a faceless history channel reel) | History-mechanism topics (2.3 rule 2) |
| 2026-12-11 | "i want to get to posting 10 a day" | Ramp with gates (6.2); never post a failing Short to hit the number |
| 2026-12-11 | descriptions should be just the description (no "made by AI" disclaimers) | 6.3; AI disclosed via the platform flag |
| 2026-12-11 | (Instagram) post every passing Short as a trial reel; never variants, re-posts or the same video on both accounts | 6.5, 6.7 |
| 2026-12-11 | (reference reel) "each line answers one question and opens a new one, so the viewer never gets a moment to leave" | Question chain (3.3) |
| 2026-12-11 | (reference reel) riser into key moments, add silence, avoid a constant corporate bed | Sound rules 2-4 (4.7) |
| 2026-12-11 | (reference reel) don't share to friends/family, don't self-rewatch, don't touch for 48 h | 7.1 |
| 2026-12-11 | Orbit Jupiter Short "mistimed" and "mispronounced '11 times 11 times 11', '1,331 Earths' worth'" | Possessive fix + spoken-form alignment (3.5, 4.8) |
| 2026-12-11 | (after the new space pilot) archived all old space videos: "start again because these are WAY better" | Relaunch in the v2.1 style (9.2) |
| 2026-12-10 | "no text should overlap the things in the video. also i don't like how light it gets. the cuts are too jerky. they should be smooth" | Text safety (4.6), dark stage + brightness gate (4.2, 5.1), glides not cuts (4.3) |
| 2026-12-10 | "they're better, but still could be better. clearer and easier to see" + "i want you to basically copy the examples 1:1 in style" | Clarity rules (4.2): one subject, 45-65 % height, black |
| 2026-12-10 | "for howitworks, delete all current shorts and only start posting once the shorts are accepted and good" | Operator review gate (5.5) |
| 2026-12-10 | "figure out the style for the new orbit notes reels too. currently view count isn't great there." | Space recipe (9.2) |
| 2026-12-08 | "the main thing is the actual smoothness of the visuals, and how clear everything is. the cuts/camera work is smooth and you can see exactly what is going on, down to the fine details. this is what separates a good and an amazing short." | THE #1 rule (4.2) |
| 2026-12-08 | "it's that, and also the smoothness and unglitchyness of the reels and the voice." | Voice glitch gate (5.1 #6) |
| 2026-12-08 | "because the voice sounds human" (why exemplars sell) | Human voice target (1.4) |
| 2026-12-08 | "voice C sounds the best" | Chatterbox cloned, exaggeration 0.75, cfg 0.4 (1.4) |
| 2026-12-08 | "i want the voice on both to be more emphatic, more human like normal shorts and reels are. they feel robotic right now" | Script for the ear (3.5) |
| 2026-12-08 | "it's really good but there could be more. there can be impact frames etc. also some parts are still a bit confusing such as the inside of the smoke detector" | Impact frames (4.4), inside views (4.2) |
| 2026-12-08 | "we need to make professional reels. basically copying 1:1 the exemplars because they are tried and true" | Copy the craft, never the content (0.2) |
| 2026-12-08 | "i hate the weird firefly effect" | No glowing motes ever (4.2) |
| 2026-12-07 | "I want stuff exactly like these examples... visually appealing, the hook and speed" | Exemplar study (2.5) |
| 2026-12-07 | "too much camera movement... the camera doesn't even fully stop on the bit you're explaining" | Arrive 1.5 s early, hold (4.3) |
| 2026-12-07 | "more detail to the animation to depict things more clearly"; "never zoom into stuff that blocks the view" | Realism, auto x-ray (4.2) |
| 2026-12-06/07 | no jerky motion, no black flashes, no frozen frames, no overlaps, no glitches | objdump, flashcheck, motioncheck, layoutcheck (5.1) |

### 8.2 Failure -> fix table (symptom -> cause -> fix)
**Voice and audio**
| Symptom | Cause | Fix |
|---|---|---|
| "1,331 Earths' worth" read as "Earthses" | normaliser added 's to every word ending in s' | only SINGULAR names ending in s get 's (Uranus' -> Uranus's); plural possessive Earths' -> Earths; better: reword ("space for 1,331 Earths") |
| captions/visual cues mistimed around numbers ("11 times 11 times 11", "1,331") | script token "1,331" never matched Whisper's spoken words, so its time was guessed | align in spoken form: expand digit tokens to words before matching (4.8 step 10); re-time cached takes of numeric sentences |
| every sentence with a number retaken 4x | Whisper writes digits ("90 million"), the take text was spelled out | spell Whisper's digits the same way before comparing |
| Whisper mishears a correct word ("tooth" -> "tuce", "Earth" -> "urs") | short/ambiguous word in isolation | reword the line ("notch"; move "Earth" away from the sentence start); never override |
| unplanned silence at a splice (> 0.6 s) | model hesitation or chunk join kept | cut in-sentence silences > 0.28 s to 0.16-0.24 s; glitch gate fails anything > 0.6 s outside planned pauses; re-narrate the sentence |
| click at a join | hard cut in not-quite-silent audio | 10 ms fades at every splice and both edges |
| a "Next:" teaser rushed | no pause before it | >= 0.6 s pause before a teaser (now obsolete: loop rule, no teasers) |
| huge WER with clean audio | Whisper copied the Title-Case prompt | re-run without an initial prompt |
| number/unit words flagged (sixty/60, megahertz/MHz) | normalisation gap | add aliases to the normaliser |
| voice worker killed | out of memory (two Chatterbox processes) | one Chatterbox per machine (file lock); rerun resumes from the sentence cache |
| re-narration mid-session changes the voice | another agent edited the voice tool | build from a clean checkout so cached timing/voice match |

**Picture and motion**
| Symptom | Cause | Fix |
|---|---|---|
| flicker frames / flashcheck flicker | a material or visibility toggle; a counter changing too fast | ramp visibility/opacity over the shot; calm counters (fewer, eased steps) |
| object visible when it should not be / flicker on a mini element | three.js `object.visible` set to a NON-boolean (0, undefined, a number from a ghost factor) | always coerce: `obj.visible = on > 0.01 && !!state.flag`; never assign numbers |
| ghosted part still renders opaque | `transparent` flipped without recompiling | set `material.needsUpdate = true` when `transparent` changes |
| ghosted white part still glows grey | scene is HDR before tone mapping | scale colour by sqrt(k) and envMapIntensity/clearcoat by k too, not just opacity |
| ghost factor pops (objdump) | step function (`k < 1 ? 0.4 : 1`) | ramp every ghost multiplier with the shot |
| black flash frames | stale cached frames from another version | frame cache keyed on scene + kit + timing hash; never reuse low-res test frames |
| one frame black except near objects (full-res only) | software-WebGL depth bug on huge 1-segment planes | give floors/ceilings 48x48 segments |
| hard cuts / jerky shot changes | instant pose jumps | shot rig glides (smootherstep 0.5-0.8 s) / dissolves (4.3); narrcheck fails jumps |
| camera feels linear / motioncheck low after switching to glides | slow drift only, no settle | double the drift on long holds (orbit 14-22 deg, push 0.12-0.2) or add a same-state glide mid-sentence |
| motioncheck low on a round object orbit | orbiting a symmetric disc shows no change | slow push 0.2-0.28 + elevation change 6-12 deg; or cut to a live mechanism shot at the next word |
| hero fills/crops the frame (cm-scale scene, fov 30) | camera too close | dist ~ width / (0.30 x fill) |
| explained part tiny / drifts off-centre on a turning hub | framing fixed while the part moves | follow the part's live world position; hub ~4 deg/s while named |
| part hidden behind its carrier | geometry order | bring the explained part's face proud of the carrier; ghost everything else <= 6 % |
| grey horizon band behind a macro set | floor visible | no floor on macro/cut-away sets; studio floor #000; env intensity <= 0.1 |
| chrome / steel blows out | too bright, too smooth | matte darker steel (rough ~0.55) for non-hero faces, chrome rough >= 0.25, key light -30 % |
| frame too light | white sets, flashes | dark stage everywhere; highlight shoulder to ~0.85; mid-grey props; brightness gate |
| smoke in a beam reads as fireflies | small bright specks | large (2-4 units), soft, low-alpha puffs that brighten only inside the beam |
| hand overshoots into the object | natural spline between hold and fast withdraw | extra hold/withdraw keyframes; check the curve offline |
| mannequin-like hand | capsule geometry | proper glove model (tapered phalanges, cuff, sleeve) |
| numeral/label reappears in a later shot | gated by shot window only | gate each insert by its beat time too |
| SFX blip on every frame of a counting numeral | numeral id changes with its value | stable id, value in a separate field |
| a JS `//` comment pasted mid-line swallowed the rest of the line | scripted edit | comments only at line END; `node --check` the scene after edits |

**Text and layout**
| Symptom | Cause | Fix |
|---|---|---|
| text over an object | label/numeral placed without object boxes | object boxes per frame + placement with 56 px clearance + onobject check (4.6) |
| caption over the hero's top | hero framed into the band | caption-safe shot fit (down <= 0.14, dolly out <= 1.5x) + opaque matte above y 0.205 |
| caption groups outside 4-7 words | short lines | merge short groups into a neighbour; else reword |
| chunky stroked labels | wrong label style | thin 25 px caps + hairline |
| labels unreadable on a light prop | white ink on white | dark ink label on light areas |

**Pipeline, files and publishing**
| Symptom | Cause | Fix |
|---|---|---|
| disk full mid-render (~111 MB free) | frame caches + temp dirs never cleaned | hourly cleaner (temp > 6 h, caches of uploaded Shorts); check >= 10 GB free before each render |
| wrong file nearly posted to Instagram | matched by FILE NAME; an older render had the same name | match by sha256 from the uploads ledger only |
| same Short double-scheduled | two uploaders raced | one uploader per channel (file lock) |
| trial reel refused (subcode 2207081) | account below the follower minimum | post a normal reel; retry trial weekly |
| upload refused `uploadLimitExceeded` | channel's rolling upload cap | stop; the queue retries next hour |
| 403 quotaExceeded | 10k units spent (often research search.list) | cap research (4k/day); wait for Pacific midnight |
| a clip published before its long video | slot picker ignored the parent | clips only in slots after their long's publishAt; refuse otherwise |
| "Sign in to confirm you're not a bot" on downloads | YouTube anti-bot | do not evade; use public stills or other public copies |

---------------------------------------------------------------------------------------------------------------------------

## 9. Channel recipes (with real beat sheets)

### 9.1 How Things Work (3D mechanism explainers)
**Recipe (measured frame by frame from a 96 s exemplar, then corrected by the operator's 2026-12-10 verdict):**
- Length 45-65 s; a new shot or state every 1-3 s; never > 4 s on one framing (except a named part holding).
- Pure black product stage; hero centred 45-65 % of height; realistic PBR; key + rim light; soft contact shadows.
- Structure: question hook naming the object (0-2 s) -> "it doesn't X, it just Y" (by ~7 s) -> parts one by one, each
  with a close shot -> the full event in context (hand presses, alarm fires) -> twist/edge case -> second variant -> one
  huge counting numeral -> callback line that loops.
- Captions: tiny top line, words revealed as spoken, keyword on a pale-blue pill; thin labels; 5-7 eased impacts; SFX on
  every event; voice from 0.0 s.

**Example A: "How Does a Smoke Alarm Know There's a Fire?"** (first Short in the dark kit: 6.7 % like rate at 2 h,
145 views in 5 h on a channel restarted from zero)
| # | Beat | Narration | Picture |
|---|---|---|---|
| 0 | HOOK | How does the smoke alarm on your ceiling know there's a fire? | the alarm on the ceiling, big, slow push |
| 1 | SHIFT | It never looks for flames. It just waits for light where there should be darkness. | cover unclips (small impact), lifts, glides off |
| 2 | PART | Inside is a small dark chamber, open at the sides to let the room's air in. | chamber featured, rest ghosted ~20 %; air path drawn |
| 3 | PART | On one side sits an LED and a lens. Across from it, a photodiode. | LED + lens lit and labelled, then photodiode |
| 4 | PART | The light is aimed away from the photodiode, so in clean air it sees nothing at all. | beam drawn as a growing tube, missing the diode |
| 5 | EVENT | Then smoke drifts in. The particles scatter the light, and some of it bounces onto the photodiode. | soft smoke puffs, scattered rays hit the diode |
| 6 | EVENT | That's enough to trip it. The alarm sounds, at around 95 decibels at three feet. | impact; "95 dB" numeral counts up; 3 beeps |
| 7 | TWIST | But dust scatters light too. That's why a dusty alarm can go off with no fire at all. | dust in the chamber, false alarm |
| 8 | VARIANT | Some alarms use a different trick: a speck of americium, with about 37,000 atoms decaying every second. | ionisation chamber; "37,000" numeral |
| 9 | VARIANT | Its alpha particles ionize the air, so a tiny current flows. When smoke gets in, that current changes. | current path glows, smoke dims it |
| 10 | DETAIL | And the test button checks the power, the electronics and the siren, all in one press. | gloved finger presses the button (impact) |
| 11 | LOOP | So it never sees the fire. It only sees light where darkness should be. | back to the hook pose |

**Example B: "How Does a Stapler Fold the Staple?"** (fastest early growth of the relaunch: ~53 views/h in its first 2.5 h)
| # | t (s) | Beat | Narration | Picture |
|---|---|---|---|---|
| 0 | 0.0-3.1 | HOOK | How does a stapler fold a staple flat behind your paper? | stapler 3/4 -> macro of the finished clinch under the paper |
| 1 | 3.1-7.9 | SHIFT | It doesn't bend anything itself. It just slams the staple straight down onto a little metal plate. | nose profile -> staple slams down, legs hit the plate (impact) |
| 2 | 7.9-12.8 | PROOF | Inside, the staples come glued together in a strip. A full strip holds 210 of them. | housing ghosted; strip close; "210" counts up |
| 3 | 12.8-15.9 | PROOF | The front staple sits right under a thin steel drive blade. | front staple + blade (2 thin labels) |
| 4 | 15.9-20.1 | PROOF | You press down. The paper gets pinched, and the blade hits that front staple. | gloved hand presses; blade hits (impact) |
| 5 | 20.1-23.9 | PROOF | It snaps off the strip, and its legs punch straight through the paper. | macro: snap, legs through paper |
| 6 | 23.9-27.7 | PROOF | Underneath is the anvil, a metal plate with two curved grooves. | anvil alone (rest ghosted) -> one groove close |
| 7 | 27.7-33.5 | PROOF | The legs hit the grooves, slide round the curve, and fold inward. Done. That's your staple. | legs fold inward (impact click) -> clinch from below |
| 8 | 33.5-38.7 | TWIST | Now spin the anvil round. The grooves face the other way, so the legs fold outward. | anvil spins 180 deg; outward fold |
| 9 | 38.7-43.8 | VARIANT | That's called pinning. It holds, but it pulls out easily, so it's only temporary. | pinned staple pulls straight out |
| 10 | 43.8-48.4 | NUMBER | And those legs? On the common office staple, they're only 6 millimetres long. | staple + ruler; "6 mm" counts up (impact) |
| 11 | 48.4-54.0 | LOOP | So the stapler never folds the staple. The little plate under your paper does. | back to the clinch under the paper (= frame 0) |
Note: the original version used a white section for the twist; the operator then banned white sections (2026-12-10), so
build twists on the same dark stage. Its plan also failed the density gate (see 4.1): add continuous working motion.

### 9.2 Orbit Notes (space scale / what-if), recipe v2.1
**Measured references:** channels with median 133k-456k views per Short use realistic 3D planets or real NASA footage on
black, a picture that changes state every 1-2 s, bold 1-3-word captions with one coloured keyword, numbers as big headlines,
source tags. Our old flat-cartoon style on a brown gradient with title cards and 3-6 s holds got 3-1,214 views.

**Recipe:**
- Topic/title: a scale or what-if question about something everyone knows; the answer is a number; title = the question
  (<= 60 chars); demand check >= 100k.
- Length **25-35 s**; ~3.0-3.3 words/s; sentences <= 12 words; first word at 0.0-0.2 s.
- **Frame 0 = the hero, big, already moving** (Earth filling half the frame, turning). No title card, no logo, no empty field.
- Look: realistic planets from public-domain NASA maps, soft key light upper-left, limb darkening, atmosphere rim; pure
  black with a few faint fixed stars; ONE hero per shot, 40-60 % of height; to scale wherever said ("SIZES TO SCALE").
- Rhythm: a new state every 1-2 s; one eased move per shot; scale reveals by pull-back (Earth -> Jupiter -> Sun); soft
  dissolves, no hard cuts.
- Captions: bold all-caps 1-3-word chunks at y 0.70, words as spoken, keyword cyan #5CE1FF; top headline = the number or
  label of the beat (the answer number yellow and huge + source line "EARTHS · NASA"); source tag top-left (tiny caps),
  "SIZES TO SCALE" / "ILLUSTRATION" top-right.
- Numbers: count things on screen (Earths landing one by one: 1..11), then the answer lands huge with an impact.
- 4-6 eased impacts; SFX on every event (pop per object, tick per count, whoosh per transition, riser into the answer).
- Structure: question (0-2.5 s) -> wrong guess + "lock in your guess" -> shift (the surprising mechanism, e.g. width vs
  volume) -> proof built visually -> answer (number + source) -> twist (one more scale fact) -> loop line.
- No "full video on the channel" plug (caused the end drop on 17 of 25 old Shorts); link a long video in the description.
- Fewer, better: 2-4 space Shorts/day while a style is measured.

**Example C: "How Many Earths Fit Inside Jupiter?"** (34.4 s, loop)
| Scene | t (s) | Narration | Picture | Impact |
|---|---|---|---|---|
| 01 hook | 0.00-2.96 | How many Earths could you fit inside Jupiter? | Earth big and turning (frame 0) -> eased pull-back reveals Jupiter; 12 Earths arc in | |
| 02 guess | 2.96-6.18 | Ten? A hundred? Lock in your guess. | Jupiter ghosts to 32 %; 88 more Earths pop in at "hundred"; cyan ring locks; "COMMENT IT BELOW" under "YOUR GUESS?" | |
| 03 wide | 6.18-9.08 | Jupiter is 11 times wider than Earth. | 11 Earths slide across the diameter, counter 1..11 as each lands; bracket | "11x WIDER" 0.6 |
| 04 cube | 9.08-13.36 | But that means it's also 11 times taller, and 11 times deeper. | iso view, ghost Jupiter; a column grows ("taller"), a depth row ("deeper") | |
| 05 count | 13.36-20.81 | 11, times 11, times 11. That's 1,331 Earths worth of space. | 11 -> 11x11 layer -> layers stack; "1,331" lands huge; block keeps turning | "1,331" 1.0 (riser + silence drop) |
| 06 gaps | 20.81-23.44 | But round planets can't fill every gap. | macro: 4 Earths slide together, the gap glows cyan; zoom out, 15 more gaps light | |
| 07 answer | 23.44-28.05 | So if Jupiter were a hollow shell, about 1,000 Earths could fit inside. | Jupiter fades to a hollow shell (cyan rim); Earths stack in bottom-up; "~1,000 EARTHS · NASA" | 1.0 |
| 08 spot | 28.05-32.50 | And its Great Red Spot? That one storm is bigger than Earth. | push-in on the Great Red Spot (Cassini map, to scale); outline traces; Earths slide in beside it | 0.7 |
| 09 loop | 32.50-34.43 | So next time someone asks you, | dissolve to the hook's wide pose; the hook pull-back runs in reverse and lands exactly on frame 0 (Earth turned exactly twice) | |
Verified: NASA Jupiter Facts ("if it were a hollow shell, 1,000 Earths could fit inside"; "11 times wider than Earth";
"Great Red Spot is a giant storm bigger than Earth"); arithmetic 11^3 = 1,331; sphere packing max ~74 %.
Lesson from this Short: the first build said "1,331 Earths' worth" (possessive bug) and its captions were mistimed on the
numbers; both fixed in the voice pipeline (8.2), line reworded, Short rebuilt before it went public.

**Example D: "What If the Sun Disappeared Right Now?"** (25.6 s, loop)
| Scene | t (s) | Job | Picture | Impact |
|---|---|---|---|---|
| 01 hook | 0.00-2.43 | the what-if from 0.0 s | the Sun (NASA SDO photo) big on black, slow eased push-in | |
| 02 guess | 2.43-5.32 | "Instant darkness?" (wrong guess) | a stopwatch ring winds round the Sun; 12 ticks pop; "8 MINUTES" lands | 0.6 |
| 03 light | 5.32-10.47 | shift: light takes time | pull-back to Sun + Earth; 14 light pulses stream down; 150 million km bracket | |
| 04 dark | 10.47-15.09 | proof | the Sun fades to a dashed ghost; the last light still travels; timer 0:00 -> 8:20; Earth dims | 0.8 |
| 05 twist | 15.09-17.73 | "that light is older than you think" | cutaway opens (core, radiative zone) | 0.5 |
| 06 core | 17.73-23.03 | twist proof | a cyan random-walk path draws out from the core; year counter; "170,000 YEARS" | 1.0 |
| 07 loop | 23.03-25.60 | loop line | the cutaway closes; camera eases back to frame 0's Sun (same size, same tags) | |

---------------------------------------------------------------------------------------------------------------------------

## 10. Templates (copy-paste)

### 10.1 plan.md
```markdown
# Plan: NAME "TITLE QUESTION?"
Channel: HIW | space. Hook pattern: <pattern from the hook bank> (proof: <URL>, <views>).
Demand check: <similar Short URL> <views> (>= 100k). Length target: <s>. Script: scripts/NAME.md

## Beat sheet
| Beat | Seconds | Job |
|---|---|---|
| 01 HOOK | 0-3 | question spoken from 0.0 s; frame 0 = <hero, big, moving> |
| 02 WRONG GUESS | 3-10 | <what people assume> |
| 03 SHIFT | 10-16 | "It doesn't <X>. It just <Y>." |
| 04 PROOF | 16-45 | <part 1>, <part 2>, <part 3>; numeral <N unit> |
| 05 PAYOFF / TWIST + LOOP | last 8-12 | <twist>; loop line "<...>" -> hook |

## Question chain
| # | Line | Answers | Opens |
|---|---|---|---|
| 1 | <hook question> | - | <q1> |
| 2 | ... | <q1> | <q2> |
| N | <loop line> | <q(N-1)> | -> hook question |

## Loop check (paper)
Last line + first line read as one sentence: "<last line> <first line>" -> natural? yes/no
Last shot pose = frame 0 pose: <how the last move ends on it>

## Scenes
| Scene | t0 | t1 | Words | Key anims | Moves | Components | 3D | Events | Part / shot / camera |
|---|---|---|---|---|---|---|---|---|---|
| 01 hook | 0.00 | 2.90 | 9 | 4 | 4 | 12 | yes | 20 | <hero> wide -> eased push; <what acts> |

Impacts: <t / what / strength>. SFX: <special cues>. Emphasis words: <list>.
plancheck: PASS | FAIL (<beats + what will be added>)
```

### 10.2 script.md
```markdown
# Title: TITLE QUESTION?
Channel: <HIW | space>. Built with <command>. Plan: plans/NAME.plan.md

## Verified (pages fetched YYYY-MM-DD; quotes copied verbatim)
- <Source name>, <URL>
  - "<verbatim quote>" (beats 2, 3)
  - "<verbatim quote>" (beat 6, numeral 95 dB)
- Arithmetic: <a x b = c>, shown on screen as <...>.
- Simplifications: <what and why>.
- Imagery / models: <source + licence>, <"illustration, not to scale">.
- Music / SFX: <track, source, licence (CC0 / CC-BY + credit line)>.

## Narration
- <hook question?>
- <shift line.>
- <...one bullet per beat; [move] marks a part change pause...>
- <loop line that flows into the hook>

## Build
scene: <scene file>
seed: <n>
emphasis: <keyword, keyword, ...>
title: <slug>

## Content audit
Hook in 2 s naming the object: yes. Shift by ~7 s: yes. Every number spoken + sourced: yes. Loop: yes.
Original take: <the line that is ours>.
```

### 10.3 META.json (YouTube) + Instagram caption
```json
{
  "title": "How Many Earths Fit Inside Jupiter?",
  "description_file": "NAME.description.txt",
  "tags": ["space", "jupiter", "earth", "scale", "astronomy", "science"],
  "categoryId": "28",
  "defaultLanguage": "en-GB",
  "license": "creativeCommon",
  "file": "/data/renders/NAME/NAME.mp4",
  "sha256": "<filled at upload>",
  "publishAt": "auto"
}
```
NAME.description.txt:
```text
Jupiter is 11 times wider than Earth. So how many Earths fit inside? The answer is bigger than most guesses.

Sources:
- NASA Science, Jupiter: Facts: https://science.nasa.gov/jupiter/jupiter-facts/

Images: Earth, NASA Blue Marble. Jupiter map: NASA/JPL/Space Science Institute (PIA07782).
Music: "<track>" by <artist>, CC BY 4.0, <URL>          <- only if CC-BY
Illustration; sizes to scale where stated.
```
Upload status (API): `privacyStatus: private`, `publishAt: <slot UTC>`, `containsSyntheticMedia: true`,
`selfDeclaredMadeForKids: false`.
Instagram caption: `<title without #shorts>\n\n#space #astronomy #universe #science`

### 10.4 Daily brief (popped / flopped / film next)
```markdown
# Daily brief YYYY-MM-DD (<channel>)
Window: Shorts public in the last 72 h. Cadence yesterday: <n>/day. Quota left: YT <units>, IG <posts>.

## Popped (top 3)
| Title | Public (UTC) | Views 24 h | APV | Like rate | Retention flag | Why it likely worked |
|---|---|---|---|---|---|---|

## Flopped (bottom 3)
| Title | Public (UTC) | Views 24 h | APV | Like rate | Retention flag | Likely reason (topic / title / first 3 s / length) |
|---|---|---|---|---|---|---|

## 48 h verdicts (hands-off period over)
| Title | Views 48 h | Swiped away % (Studio) | Verdict | Lesson |
|---|---|---|---|---|

## Film next (3)
1. <title> - variation of <winner> (same pattern, new object) - demand: <URL views>
2. <title> - niche outlier <URL> (<x> its channel median, last 14 days)
3. <title> - <reason>

## Lessons to write into the playbook
- <rule / failure row / taste note, with date>
```

### 10.5 Weekly research report
```markdown
# Weekly research YYYY-Www (<channel>)
## Numbers
Shorts posted <n> (per day <n>). Median views 24 h <n> (last week <n>). Median APV <%>. Best <title> <views>.
Total views 7 d <n>. Subs <+n>. Instagram: median views <n>, trial reels allowed: yes/no.
## Outliers this week (tool run YYYY-MM-DD, units <n>)
Top patterns: <pattern (count)>. New seeds that worked: <...>. Top 5 outliers: <title, views, x subs, URL>.
## What worked / what didn't (evidence)
- <claim> (<n> Shorts, <numbers>)
## Recipe changes (one variable at a time)
- Change: <...>. Measure next week by: <metric vs baseline>.
## Experiment next week
Hypothesis: <...>. Pass bar: <metric >= value over >= 10 Shorts>. Kill bar: <...>.
## Topic plan next week -> topic-plan-week.md
```

### 10.6 Weekly topic plan
```markdown
# <Channel> topic plan YYYY-MM-DD to YYYY-MM-DD (reshuffled daily by the brief)
Capacity: <n> Shorts/day (render ~<min> each). Mix: ~70 % hard tech / ~30 % history mechanism (HIW) | famous-object scale/what-if (space).
| Day | Title (question) | Hook pattern | Demand proof (URL, views) | Status |
|---|---|---|---|---|
| Mon | How a Fan Turns Into 100,000 Horsepower | How X becomes Y | <URL> 6.6M | plan |
```

### 10.7 Per-Short QA report (attach to the upload queue entry)
```markdown
# QA NAME (build <hash>, YYYY-MM-DD)
plancheck PASS | viewcheck PASS | layoutcheck PASS | narrcheck PASS | audio QA WER 0.02 PASS | glitch PASS (max edge 0.003)
motioncheck PASS (min 0.011, max 0.41) | flashcheck PASS (max luma 0.21, white 1.9 %) | objdump PASS | loop PASS (diff 2.1/255)
loudness -14.0 LUFS, TP -1.6 | format 1080x1920 30 fps H.264 | duplicate: sha new, fingerprint clear
Manual watch: done (notes: ...). Accepted by operator: yes/no/not required.
```

---------------------------------------------------------------------------------------------------------------------------

*Living document. Update protocol: when the operator gives feedback, a reference reel arrives, or a rule or fix changes,
edit the right step, add the quote to 8.1 and the failure to 8.2, with the date, in the same session.*
