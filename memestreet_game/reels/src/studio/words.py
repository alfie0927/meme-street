"""Numbers as a person says them, for the voice (the captions keep the digits). The owner, 2026-11-27: "the audio is bad, like
say 'one thousand and fifty two' etc for numbers": the voice was handed "$1,052" and read it its own way.

  say("$1,052")          -> "one thousand and fifty-two dollars"
  say("$2.51")           -> "two dollars fifty-one"          say("55 cents") -> "fifty-five cents"
  say("$9.21 billion")   -> "nine point two one billion dollars"
  say("78%")             -> "seventy-eight percent"          say("1,170 points") -> "one thousand one hundred and seventy points"
  a year (1900 to 2099 standing alone) is left for the voice, which says years right.
"""
import re

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def under1000(n):
    h, r = divmod(n, 100); out = []
    if h: out.append(ONES[h] + " hundred")
    if r:
        w = ONES[r] if r < 20 else TENS[r // 10] + ("-" + ONES[r % 10] if r % 10 else "")
        out.append(("and " if h else "") + w)
    return " ".join(out)


def num(n):
    """An integer in British English: 1,052 -> 'one thousand and fifty-two'."""
    if n == 0: return "zero"
    parts, scale = [], ["", " thousand", " million", " billion", " trillion"]; k = 0; groups = []
    while n: n, g = divmod(n, 1000); groups.append(g)
    for k in range(len(groups) - 1, -1, -1):
        g = groups[k]
        if not g: continue
        w = under1000(g)
        if k == 0 and len(groups) > 1 and g < 100: w = "and " + w          # (one thousand AND fifty-two)
        parts.append(w + scale[k])
    return " ".join(parts)          # (no commas: a comma is a pause to the voice, and it stopped for 1.3 s inside "$101,221", 2026-12-01)


def dec(s):
    """'9.21' -> 'nine point two one'."""
    a, b = s.split(".") if "." in s else (s, "")
    return num(int(a.replace(",", ""))) + (" point " + " ".join(ONES[int(c)] for c in b) if b else "")


MONTHS = {"jan": "January", "feb": "February", "mar": "March", "apr": "April", "may": "May", "jun": "June", "jul": "July", "aug": "August", "sep": "September",
          "sept": "September", "oct": "October", "nov": "November", "dec": "December"}
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def ordinal(n):
    """9 -> 'ninth', 21 -> 'twenty-first', 30 -> 'thirtieth'."""
    w = num(n); head, _, last = w.rpartition("-") if "-" in w else w.rpartition(" ")
    last = ORD.get(last) or (last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return (head + ("-" if "-" in w else " ") if head else "") + last


def say(text):
    t = text
    t = re.sub(r"\b(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + r")[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b", lambda m: f"{MONTHS[m[1].lower()[:4] if m[1].lower()[:4] in MONTHS else m[1].lower()[:3]]} {ordinal(int(m[2]))}", t, flags=re.I)      # ("Dec 9", "April 24th" -> "April twenty-fourth")
    t = re.sub(r"\b(\d{1,3})(st|nd|rd|th)\b", lambda m: ordinal(int(m[1])), t)
    t = re.sub(r"(?<![\w$])[-−](?=\$?\d)", "minus ", t)                    # ("-6.1%" -> "minus six point one percent")
    t = re.sub(r"\b(\d+(?:\.\d+)?)x\b", lambda m: f"{dec(m[1])} times", t)        # ("1.5x" -> "one point five times")
    t = re.sub(r"\$(\d[\d,]*(?:\.\d+)?)\s+(thousand|million|billion|trillion)\b", lambda m: f"{dec(m[1])} {m[2]} dollars", t)
    t = re.sub(r"\$(\d[\d,]*)\.(\d\d)\b", lambda m: f"{num(int(m[1].replace(',', '')))} dollar{'s' if m[1] != '1' else ''} {num(int(m[2]))}" if m[2] != "00" else f"{num(int(m[1].replace(',', '')))} dollars", t)
    t = re.sub(r"\$(\d[\d,]*)\b", lambda m: f"{num(int(m[1].replace(',', '')))} dollar{'s' if m[1] != '1' else ''}", t)
    t = re.sub(r"(\d[\d,]*(?:\.\d+)?)%", lambda m: f"{dec(m[1])} percent", t)
    t = re.sub(r"\b(\d+\.\d+)\b", lambda m: dec(m[1]), t)
    t = re.sub(r"\b(\d{1,3}(?:,\d{3})+|\d+)\b", lambda m: m[1] if re.fullmatch(r"(19|20)\d\d", m[1]) else num(int(m[1].replace(",", ""))), t)
    return t


def demo():
    assert num(1052) == "one thousand and fifty-two", num(1052)
    assert num(1170) == "one thousand one hundred and seventy", num(1170)
    assert num(100000) == "one hundred thousand" and num(21912) == "twenty-one thousand nine hundred and twelve", num(21912)
    assert num(1029221) == "one million twenty-nine thousand two hundred and twenty-one", num(1029221)
    assert say("$1,052") == "one thousand and fifty-two dollars", say("$1,052")
    assert say("It hit $3.35.") == "It hit three dollars thirty-five.", say("It hit $3.35.")
    assert say("$9.21 billion") == "nine point two one billion dollars" and say("55 cents") == "fifty-five cents"
    assert say("lost 78% in 2018") == "lost seventy-eight percent in 2018", say("lost 78% in 2018")
    assert say("$100,000") == "one hundred thousand dollars"
    assert say("Your money ended at $101,221.") == "Your money ended at one hundred and one thousand two hundred and twenty-one dollars.", say("Your money ended at $101,221.")
    assert say("Dec 9: down -6.1%, 1.5x") == "December ninth: down minus six point one percent, one point five times", say("Dec 9: down -6.1%, 1.5x")
    assert say("April 24th, then the 21st and January 30") == "April twenty-fourth, then the twenty-first and January thirtieth", say("April 24th, then the 21st and January 30")
    assert say("the 120th day") == "the one hundred and twentieth day", say("the 120th day")
    assert say("in 2017, a 2-for-1") == "in 2017, a two-for-one", say("in 2017, a 2-for-1")
    print("ok")


if __name__ == "__main__":
    demo()
