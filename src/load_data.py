"""Loaders for the two chat exports (WhatsApp .txt and Instagram message_1.html).
Both return one DataFrame: ts, who ("Me"/"Friend"), text, platform. Raw files never leave this machine."""
import re, html
import pandas as pd

def _fix(t):  # Instagram exports UTF-8 text decoded as latin-1
    t = html.unescape(t)
    try: return t.encode("latin1").decode("utf8")
    except Exception: return t

def load_whatsapp(path, me):
    pat = re.compile(r"^\[(\d{2}\.\d{2}\.\d{4}), (\d{2}:\d{2}:\d{2})\] ([^:]+): (.*)")
    rows, last = [], None
    for line in open(path, encoding="utf-8"):
        line = line.lstrip("\u200e\ufeff").rstrip("\n")
        m = pat.match(line)
        if m:
            d, t, s, txt = m.groups()
            last = [pd.to_datetime(f"{d} {t}", format="%d.%m.%Y %H:%M:%S"), "Me" if s == me else "Friend", txt, "WhatsApp"]
            rows.append(last)
        elif last:
            last[2] += " " + line
    return pd.DataFrame(rows, columns=["ts", "who", "text", "platform"])

def load_instagram(path, me):
    s = open(path, encoding="utf-8", errors="replace").read()
    rows = []
    for c in s.split("pam _3-95 _2ph- _a6-g uiBoxWhite noborder")[1:]:
        snd = re.search(r'_a6-h _a6-i">(.*?)</h2>', c, re.S)
        ts = re.search(r'_3-94 _a6-o">(.*?)</div>', c, re.S)
        body = re.search(r'_3-95 _a6-p">(.*?)</div><div class="_3-94', c, re.S)
        if not (snd and ts): continue
        b = body.group(1) if body else ""
        txt = re.sub(r"\s+", " ", _fix(re.sub(r"<[^>]+>", " ", b))).strip()
        # normalise media so both platforms share one vocabulary
        if "<audio" in b: txt = "[voice message omitted]"
        elif "<video" in b: txt = "[video omitted]"
        elif "<img" in b and not txt: txt = "[image omitted]"
        who = "Me" if _fix(snd.group(1)).strip() == me else "Friend"
        rows.append([pd.to_datetime(ts.group(1).strip(), format="%b %d, %Y %I:%M %p"), who, txt, "Instagram"])
    return pd.DataFrame(rows, columns=["ts", "who", "text", "platform"])

def load_all(whatsapp_path, instagram_path=None, me="Zainab Abdullah"):
    parts = [load_whatsapp(whatsapp_path, me)]
    if instagram_path: parts.append(load_instagram(instagram_path, me))
    df = pd.concat(parts, ignore_index=True).sort_values("ts", kind="stable").reset_index(drop=True)
    df["voice"] = df.text.str.contains(r"voice message omitted|audio omitted", case=False)
    return df
