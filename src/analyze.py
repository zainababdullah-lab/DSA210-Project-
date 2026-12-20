"""WhatsApp chat analysis. Raw chat stays local (data/raw/ is gitignored).
Only aggregated figures/tables are saved. Senders are anonymized."""
import re, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAW = sys.argv[1] if len(sys.argv) > 1 else "data/raw/_chat.txt"
IG = sys.argv[2] if len(sys.argv) > 2 else None      # optional Instagram export (message_1.html)
ME = "Zainab Abdullah"   # <- your name exactly as in the exports

from load_data import load_all
df = load_all(RAW, IG, ME)
df["words"] = df.text.str.split().str.len()
df["hour"], df["dow"], df["month"] = df.ts.dt.hour, df.ts.dt.dayofweek, df.ts.dt.to_period("M")

# reply time: first message of a new sender "streak" vs last message of the other person
df["new_streak"] = df.who != df.who.shift()
df["gap_min"] = (df.ts - df.ts.shift()).dt.total_seconds() / 60
reply = df[df.new_streak & (df.gap_min < 360)]          # ignore gaps > 6h (sleep/offline)

plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
col = {"Me": "#7b3fe4", "Friend": "#f2a33a"}

# 1 messages by hour
h = df.groupby(["hour", "who"]).size().unstack(fill_value=0)
ax = h.plot(kind="bar", stacked=True, color=[col[c] for c in h.columns], figsize=(9, 4), width=.85)
ax.set(title="When do we text? Messages by hour of day", xlabel="Hour", ylabel="Messages")
plt.tight_layout(); plt.savefig("figures/1_messages_by_hour.png"); plt.close()

# 2 heatmap weekday x hour
hm = df.groupby(["dow", "hour"]).size().unstack(fill_value=0).reindex(range(7), fill_value=0)
fig, ax = plt.subplots(figsize=(9, 3.6))
im = ax.imshow(hm.values, aspect="auto", cmap="Purples")
ax.set_yticks(range(7)); ax.set_yticklabels(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])
ax.set_xticks(range(0, 24, 2)); ax.set_title("Activity heatmap: weekday x hour")
fig.colorbar(im, label="Messages"); plt.tight_layout(); plt.savefig("figures/2_heatmap.png"); plt.close()

# 3 median reply time by hour
r = reply.groupby(["hour", "who"]).gap_min.median().unstack()
ax = r.plot(marker="o", color=[col[c] for c in r.columns], figsize=(9, 4))
ax.set(title="Median reply time by hour (replies under 6h)", xlabel="Hour the reply was sent", ylabel="Minutes")
plt.tight_layout(); plt.savefig("figures/3_reply_time_by_hour.png"); plt.close()

# 4 monthly volume
mv = df.groupby(["month", "who"]).size().unstack(fill_value=0)
ax = mv.plot(color=[col[c] for c in mv.columns], figsize=(9, 4), marker="o")
ax.set(title="Messages per month", xlabel="", ylabel="Messages")
plt.tight_layout(); plt.savefig("figures/4_monthly_volume.png"); plt.close()

# summary table (aggregated only)
summary = pd.DataFrame({
    "messages": df.groupby("who").size(),
    "avg_words": df.groupby("who").words.mean().round(1),
    "median_reply_min": reply.groupby("who").gap_min.median().round(1),
})
summary.to_csv("figures/summary.csv")
print(summary)
print("\nPeak hour:", df.hour.value_counts().idxmax(),
      "| Busiest weekday:", ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"][df.dow.value_counts().idxmax()])
print("Total:", len(df), "messages,", df.ts.min().date(), "to", df.ts.max().date())
night = ((df.hour >= 0) & (df.hour < 5)).mean()
print(f"Share of messages sent 00:00-05:00: {night:.1%}")

# ---------- EXTRA ANALYSES ----------
# 5 late-night share (00:00-05:00) per month
MIN_MSGS = 100   # ignore months with too few messages (the chat has a long gap before Dec 2025)
cnt = df.groupby("month").size()
ok = cnt[cnt >= MIN_MSGS].index
df["late"] = (df.hour >= 0) & (df.hour < 5)
late = df[df.month.isin(ok)].groupby("month").late.mean() * 100
ax = late.plot(color="#7b3fe4", marker="o", figsize=(9, 4))
ax.set(title="Share of messages sent between 00:00 and 05:00, by month", xlabel="", ylabel="% of messages")
plt.tight_layout(); plt.savefig("figures/5_late_night_share.png"); plt.close()

# 6 message length over time (monthly mean words, 3-month rolling)
ml = df[df.month.isin(ok)].groupby(["month", "who"]).words.mean().unstack().rolling(3, min_periods=1).mean()
ax = ml.plot(color=[col[c] for c in ml.columns], figsize=(9, 4))
ax.set(title="Average message length over time (3-month rolling)", xlabel="", ylabel="Words per message")
plt.tight_layout(); plt.savefig("figures/6_message_length_trend.png"); plt.close()

# simple trend tests (Spearman rank correlation with time)
from scipy.stats import spearmanr
t = range(len(late)); rho, p = spearmanr(t, late.values)
print(f"\nLate-night share trend: rho={rho:.2f}, p={p:.3g}; first 3 months {late.iloc[:3].mean():.1f}% -> last 3 months {late.iloc[-3:].mean():.1f}%")
for w in ["Me", "Friend"]:
    s = df[(df.who == w) & df.month.isin(ok)].groupby("month").words.mean()
    rho, p = spearmanr(range(len(s)), s.values)
    print(f"Message length trend ({w}): rho={rho:.2f}, p={p:.3g}; {s.iloc[:3].mean():.1f} -> {s.iloc[-3:].mean():.1f} words")
print("Highest late-night month:", late.idxmax(), f"{late.max():.1f}%")

# ================= MORE GRAPHS =================
import numpy as np
DAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
d2 = df[df.ts >= "2025-12-01"].copy()          # the period with real activity

# 7 Reply-time distribution (log scale)
fig, ax = plt.subplots(figsize=(9, 4))
bins = np.logspace(-1.3, np.log10(360), 40)
for w in ["Me", "Friend"]:
    ax.hist(reply[reply.who == w].gap_min.clip(lower=0.05), bins=bins, alpha=.6, color=col[w], label=w)
ax.set_xscale("log"); ax.legend()
ax.set(title="How fast do we reply? (log scale)", xlabel="Minutes to reply", ylabel="Replies")
plt.tight_layout(); plt.savefig("figures/7_reply_time_distribution.png"); plt.close()

# conversations = messages separated by < 6 hours
d2["conv"] = (d2.gap_min.fillna(9999) >= 360).cumsum()
conv = d2.groupby("conv").agg(start=("ts", "min"), end=("ts", "max"), n=("ts", "size"),
                              starter=("who", "first"))
conv["dur_min"] = (conv.end - conv.start).dt.total_seconds() / 60
conv["hour"] = conv.start.dt.hour

# 8 Who starts conversations, by hour
st = conv.groupby(["hour", "starter"]).size().unstack(fill_value=0).reindex(range(24), fill_value=0)
ax = st.plot(kind="bar", stacked=True, color=[col[c] for c in st.columns], figsize=(9, 4), width=.85)
ax.set(title="Who starts the conversation? (by hour)", xlabel="Hour", ylabel="Conversations started")
plt.tight_layout(); plt.savefig("figures/8_conversation_starters.png"); plt.close()

# 9 Conversation length distribution
fig, ax = plt.subplots(figsize=(9, 4))
ax.hist(conv.n.clip(upper=300), bins=40, color="#7b3fe4")
ax.set(title=f"How long are our conversations? ({len(conv)} conversations)",
       xlabel="Messages per conversation (capped at 300)", ylabel="Conversations")
plt.tight_layout(); plt.savefig("figures/9_conversation_length.png"); plt.close()

# 10 Cumulative messages
cum = d2.set_index("ts").groupby("who").resample("D").size().unstack(0).fillna(0).cumsum()
ax = cum.plot(color=[col[c] for c in cum.columns], figsize=(9, 4), lw=2)
ax.set(title="Cumulative messages over time", xlabel="", ylabel="Messages")
plt.tight_layout(); plt.savefig("figures/10_cumulative_messages.png"); plt.close()

# 11 Daily calendar heatmap (GitHub style)
daily = d2.set_index("ts").resample("D").size()
start = daily.index.min() - pd.Timedelta(days=daily.index.min().dayofweek)
grid = np.full((7, ((daily.index.max() - start).days // 7) + 1), np.nan)
for day, v in daily.items():
    off = (day - start).days
    grid[day.dayofweek, off // 7] = v
fig, ax = plt.subplots(figsize=(11, 2.8))
im = ax.imshow(grid, aspect="auto", cmap="Purples", vmax=np.nanpercentile(grid, 97))
ax.set_yticks(range(7)); ax.set_yticklabels(DAYS)
months = pd.date_range(start, daily.index.max(), freq="MS")
ax.set_xticks([(m - start).days // 7 for m in months]); ax.set_xticklabels([m.strftime("%b %y") for m in months])
ax.set_title("Every day of our chat: darker = more messages"); fig.colorbar(im, label="Messages/day")
plt.tight_layout(); plt.savefig("figures/11_daily_calendar.png"); plt.close()

# 12 Top emojis (counts only, no text shown)
emo = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2764]")
from collections import Counter
ec = {w: Counter(c for t in d2[d2.who == w].text for c in emo.findall(t)) for w in ["Me", "Friend"]}
top = [e for e, _ in (ec["Me"] + ec["Friend"]).most_common(10)]
if top:
    edf = pd.DataFrame({w: [ec[w][e] for e in top] for w in ec}, index=top)
    ax = edf.plot(kind="bar", color=[col[c] for c in edf.columns], figsize=(9, 4), width=.8)
    ax.set_xticklabels([f"#{i+1}" for i in range(len(top))], rotation=0)
    ax.set(title="Top 10 emojis (ranked by combined use)", xlabel="Emoji rank", ylabel="Times used")
    plt.tight_layout(); plt.savefig("figures/12_emoji_usage.png"); plt.close()

# 13 Message style: questions, media, long messages, double-texting
d2["question"] = d2.text.str.contains(r"\?")
d2["media"] = d2.text.str.contains(r"omitted|attached|<attached", case=False)
d2["long"] = d2.words >= 20
sid = (d2.who != d2.who.shift()).cumsum().rename("sid")
streak = d2.groupby(sid).agg(who=("who", "first"), n=("who", "size")).reset_index(drop=True)
style = pd.DataFrame({
    "Contains a question mark": d2.groupby("who").question.mean() * 100,
    "Media / attachment": d2.groupby("who").media.mean() * 100,
    "Long message (20+ words)": d2.groupby("who").long.mean() * 100,
    "Sends 3+ messages in a row": streak.groupby("who").n.apply(lambda s: (s >= 3).mean() * 100)}).T
ax = style[["Me", "Friend"]].plot(kind="barh", color=[col["Me"], col["Friend"]], figsize=(9, 4), width=.75)
ax.set(title="Texting style: what share of each person's messages/turns...", xlabel="%")
plt.tight_layout(); plt.savefig("figures/13_texting_style.png"); plt.close()

# 14 Average message length by hour
wh = d2.groupby(["hour", "who"]).words.mean().unstack()
ax = wh.plot(marker="o", color=[col[c] for c in wh.columns], figsize=(9, 4))
ax.set(title="Do we write longer messages at night? (avg words by hour)", xlabel="Hour", ylabel="Words")
plt.tight_layout(); plt.savefig("figures/14_length_by_hour.png"); plt.close()

# 15 Weekday vs weekend
d2["weekend"] = d2.dow >= 5
we = d2.groupby(["hour", "weekend"]).size().unstack(fill_value=0)
we = we / we.sum() * 100
ax = we.rename(columns={False: "Weekday", True: "Weekend"}).plot(figsize=(9, 4), lw=2.5, color=["#7b3fe4", "#e0457b"])
ax.set(title="Daily rhythm: weekday vs weekend (% of that group's messages)", xlabel="Hour", ylabel="%")
plt.tight_layout(); plt.savefig("figures/15_weekday_vs_weekend.png"); plt.close()

# 16 Busiest days + longest silences
top_days = daily.sort_values(ascending=False).head(8)
gaps = d2.ts.diff().dropna()
sil = gaps[gaps > pd.Timedelta(days=2)].dt.total_seconds() / 86400
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
axs[0].barh([d.strftime("%d %b %Y") for d in top_days.index][::-1], top_days.values[::-1], color="#7b3fe4")
axs[0].set_title("Top 8 busiest days (messages)")
if len(sil):
    s = sil.sort_values(ascending=False).head(6)
    axs[1].barh([f"gap {i+1}" for i in range(len(s))][::-1], s.values[::-1], color="#f2a33a")
axs[1].set_title("Longest silences (days)")
plt.tight_layout(); plt.savefig("figures/16_busiest_days_and_silences.png"); plt.close()

# fun facts table
facts = pd.Series({
    "Conversations (6h gap rule)": len(conv),
    "Median messages per conversation": conv.n.median(),
    "Longest conversation (hours)": round(conv.dur_min.max() / 60, 1),
    "Most messages in one day": int(daily.max()),
    "Longest streak of consecutive active days": int(max((len(list(g)) for k, g in __import__("itertools").groupby(daily.gt(0)) if k), default=0)),
    "Who starts more conversations": conv.starter.value_counts().idxmax(),
}, name="value")
facts.to_csv("figures/fun_facts.csv"); print("\n", facts.to_string())
print("Starters:", conv.starter.value_counts(normalize=True).round(2).to_dict())
print(style.round(1).to_string())

# ================= PLATFORM GRAPHS (WhatsApp vs Instagram) =================
if df.platform.nunique() > 1:
    pcol = {"WhatsApp": "#25a244", "Instagram": "#e0457b"}
    e = df[df.ts >= "2025-12-01"].copy()
    # 26 monthly volume by platform: does the "summer gap" disappear?
    mp = e.groupby([e.ts.dt.to_period("M"), "platform"]).size().unstack(fill_value=0)
    ax = mp.plot(kind="bar", stacked=True, color=[pcol[c] for c in mp.columns], figsize=(9, 4), width=.85)
    ax.set_xticklabels([str(m) for m in mp.index], rotation=45, ha="right")
    ax.set(title="Messages per month by platform: the summer is not silent", xlabel="", ylabel="Messages")
    plt.tight_layout(); plt.savefig("figures/26_platform_by_month.png"); plt.close()

    # 27 daily rhythm by platform (share of that platform's messages)
    hp = e.groupby(["hour", "platform"]).size().unstack(fill_value=0); hp = hp / hp.sum() * 100
    ax = hp.plot(figsize=(9, 4), lw=2.5, color=[pcol[c] for c in hp.columns])
    ax.set(title="Daily rhythm by platform (% of that platform's messages)", xlabel="Hour", ylabel="%")
    plt.tight_layout(); plt.savefig("figures/27_platform_rhythm.png"); plt.close()

    # 28 voice notes: share by person and platform
    vs = e.groupby(["platform", "who"]).voice.mean().unstack() * 100
    ax = vs.plot(kind="bar", color=[col[c] for c in vs.columns], figsize=(7, 4), width=.7)
    ax.set_xticklabels(vs.index, rotation=0); ax.set(title="Voice notes: share of each person's messages", xlabel="", ylabel="%")
    plt.tight_layout(); plt.savefig("figures/28_voice_notes.png"); plt.close()

    plat = e.groupby("platform").agg(messages=("ts", "size"), late_night_pct=("hour", lambda h: (h < 5).mean() * 100),
                                     voice_pct=("voice", lambda v: v.mean() * 100), median_words=("words", "median")).round(1)
    plat.to_csv("figures/platform_summary.csv")
    print("\nPLATFORMS\n", plat.to_string()); print("Voice share by person/platform (%):\n", vs.round(1).to_string())
    print("Messages per month by platform:\n", mp.to_string())
