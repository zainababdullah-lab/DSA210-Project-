"""Statistical analysis for the DSA210 project (descriptive stats, box plots, CLT, bootstrap,
hypothesis tests, linear regression, clustering). Raw chat stays local; only aggregates are saved."""
import re, sys, itertools
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

RAW = sys.argv[1] if len(sys.argv) > 1 else "data/raw/_chat.txt"
ME = "Zainab Abdullah"           # your name exactly as in the export
START = "2025-12-01"             # period with real activity
rng = np.random.default_rng(42)

# ---------- 1. load & prepare ----------
pat = re.compile(r"^\[(\d{2}\.\d{2}\.\d{4}), (\d{2}:\d{2}:\d{2})\] ([^:]+): (.*)")
rows, last = [], None
for line in open(RAW, encoding="utf-8"):
    line = line.lstrip("\u200e\ufeff").rstrip("\n")
    m = pat.match(line)
    if m:
        d, t, s, txt = m.groups()
        last = [pd.to_datetime(f"{d} {t}", format="%d.%m.%Y %H:%M:%S"), "Me" if s == ME else "Friend", txt]
        rows.append(last)
    elif last:
        last[2] += " " + line
df = pd.DataFrame(rows, columns=["ts", "who", "text"]).sort_values("ts").reset_index(drop=True)
df["words"] = df.text.str.split().str.len()
df["hour"], df["dow"], df["date"] = df.ts.dt.hour, df.ts.dt.dayofweek, df.ts.dt.normalize()
df["media"] = df.text.str.contains(r"omitted|attached", case=False)
df["late"] = df.hour < 5
df["new_streak"] = df.who != df.who.shift()
df["gap_min"] = (df.ts - df.ts.shift()).dt.total_seconds() / 60
d2 = df[df.ts >= START].copy()
reply = df[(df.ts >= START) & df.new_streak & (df.gap_min < 360)].copy()
reply["block"] = pd.cut(reply.hour, [-1, 5, 11, 17, 23], labels=["Night 00-05", "Morning 06-11", "Afternoon 12-17", "Evening 18-23"])
d2["conv"] = (d2.gap_min.fillna(9999) >= 360).cumsum()
conv = d2.groupby("conv").agg(starter=("who", "first"), n=("ts", "size"))

col = {"Me": "#7b3fe4", "Friend": "#f2a33a"}
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
log = []
def say(s=""): print(s); log.append(s)

# ---------- 2. descriptive statistics (mean, variance, outliers) ----------
def describe(x):
    q1, q3 = x.quantile([.25, .75]); iqr = q3 - q1
    out = ((x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)).mean() * 100
    return pd.Series({"n": len(x), "mean": x.mean(), "median": x.median(), "variance": x.var(),
                      "std": x.std(), "skewness": stats.skew(x), "IQR_outliers_%": out})
desc = pd.concat({
    "words per message": d2.groupby("who").words.apply(describe).unstack(),
    "reply time (min)": reply.groupby("who").gap_min.apply(describe).unstack()}).round(2)
desc.to_csv("figures/descriptive_stats.csv"); say("DESCRIPTIVE STATISTICS\n" + desc.to_string())

# ---------- 3. box plots ----------
fig, axs = plt.subplots(1, 3, figsize=(12, 4.2))
bp = axs[0].boxplot([d2[d2.who == w].words.clip(lower=1) for w in col], tick_labels=list(col), patch_artist=True,
                    flierprops=dict(marker=".", ms=2, alpha=.3))
for p, c in zip(bp["boxes"], col.values()): p.set_facecolor(c); p.set_alpha(.7)
axs[0].set_yscale("log"); axs[0].set(title="Words per message", ylabel="Words (log scale)")
bp = axs[1].boxplot([reply[reply.who == w].gap_min.clip(lower=.02) for w in col], tick_labels=list(col), patch_artist=True,
                    flierprops=dict(marker=".", ms=2, alpha=.3))
for p, c in zip(bp["boxes"], col.values()): p.set_facecolor(c); p.set_alpha(.7)
axs[1].set_yscale("log"); axs[1].set(title="Reply time", ylabel="Minutes (log scale)")
blocks = list(reply.block.cat.categories)
bp = axs[2].boxplot([reply[reply.block == b].gap_min.clip(lower=.02) for b in blocks], tick_labels=[b.split()[0] for b in blocks],
                    patch_artist=True, flierprops=dict(marker=".", ms=2, alpha=.3))
for p in bp["boxes"]: p.set_facecolor("#7b3fe4"); p.set_alpha(.6)
axs[2].set_yscale("log"); axs[2].set(title="Reply time by time of day", ylabel="Minutes (log scale)")
fig.suptitle("Box-and-whisker plots: medians, spread and outliers", y=1.02)
plt.tight_layout(); plt.savefig("figures/17_boxplots.png", bbox_inches="tight"); plt.close()

# ---------- 4. distribution + Central Limit Theorem ----------
x = reply.gap_min.values; n = 30
means = np.array([rng.choice(x, n).mean() for _ in range(5000)])
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
axs[0].hist(np.clip(x, 0, 60), bins=60, color="#7b3fe4"); axs[0].set(title=f"Raw reply times: strongly skewed (skew = {stats.skew(x):.1f})", xlabel="Minutes (clipped at 60)", ylabel="Replies")
axs[1].hist(means, bins=50, density=True, color="#f2a33a", alpha=.8, label="Means of 5,000 samples (n = 30)")
g = np.linspace(means.min(), means.max(), 200)
axs[1].plot(g, stats.norm.pdf(g, x.mean(), x.std() / np.sqrt(n)), "k--", label="Normal (CLT prediction)")
axs[1].set(title=f"Sample means look normal (skew = {stats.skew(means):.2f})", xlabel="Sample mean (minutes)"); axs[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("figures/18_clt_demo.png"); plt.close()
say(f"\nCLT: raw reply-time skewness {stats.skew(x):.2f} -> skewness of sample means (n=30) {stats.skew(means):.2f}")

# ---------- 5. daily features ----------
daily = d2.groupby("date").agg(total=("ts", "size"), me=("who", lambda s: (s == "Me").sum()),
                               late=("late", "mean"), words=("words", "mean"), media=("media", "mean"))
daily["friend"] = daily.total - daily.me
daily["friend_share"] = daily.friend / daily.total
daily["log_total"] = np.log1p(daily.total)
daily = daily[daily.total >= 5]

# ---------- 6. linear regression ----------
r1 = stats.linregress(daily.friend, daily.me)
mo = d2.assign(month=d2.ts.dt.to_period("M")).groupby("month").agg(n=("ts", "size"), late=("late", "mean"))
mo = mo[mo.n >= 100]; mo["t"] = range(len(mo)); mo["late"] *= 100
r2 = stats.linregress(mo.t, mo.late)
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
axs[0].scatter(daily.friend, daily.me, alpha=.45, color="#7b3fe4", s=22)
xs = np.linspace(0, daily.friend.max(), 50); axs[0].plot(xs, r1.intercept + r1.slope * xs, "k-", lw=2)
axs[0].set(title="Do I text more on days my friend texts more?", xlabel="Friend's messages per day", ylabel="My messages per day")
axs[0].text(.04, .9, f"y = {r1.slope:.2f}x + {r1.intercept:.1f}\nR² = {r1.rvalue**2:.2f}, p = {r1.pvalue:.1e}", transform=axs[0].transAxes, va="top")
axs[1].scatter(mo.t, mo.late, color="#f2a33a", s=50, zorder=3)
xs = np.linspace(0, mo.t.max(), 50); axs[1].plot(xs, r2.intercept + r2.slope * xs, "k-", lw=2)
axs[1].set_xticks(mo.t); axs[1].set_xticklabels([str(m) for m in mo.index], rotation=45, ha="right", fontsize=8)
axs[1].set(title="Late-night share trend (monthly)", ylabel="% of messages 00:00-05:00")
axs[1].text(.04, .9, f"slope = {r2.slope:.2f} pts/month\nR² = {r2.rvalue**2:.2f}, p = {r2.pvalue:.3f}", transform=axs[1].transAxes, va="top")
plt.tight_layout(); plt.savefig("figures/19_linear_regression.png"); plt.close()
say(f"\nREGRESSION 1 (my daily msgs ~ friend's daily msgs): slope={r1.slope:.3f}, R2={r1.rvalue**2:.3f}, p={r1.pvalue:.2e}, n={len(daily)} days")
say(f"REGRESSION 2 (monthly late-night % ~ month): slope={r2.slope:.2f} pts/month, R2={r2.rvalue**2:.3f}, p={r2.pvalue:.4f}, n={len(mo)} months")

# ---------- 7. bootstrap confidence intervals (sampling) ----------
def boot(arr, f, B=2000):
    return np.percentile([f(rng.choice(arr, len(arr))) for _ in range(B)], [2.5, 97.5])
ci = {}
for w in col:
    ci[f"{w}: median reply (min)"] = (reply[reply.who == w].gap_min.median(), *boot(reply[reply.who == w].gap_min.values, np.median))
    ci[f"{w}: late-night %"] = (d2[d2.who == w].late.mean() * 100, *(boot(d2[d2.who == w].late.values.astype(float), np.mean) * 100))
    ci[f"{w}: mean words"] = (d2[d2.who == w].words.mean(), *boot(d2[d2.who == w].words.values.astype(float), np.mean))
fig, axs = plt.subplots(1, 3, figsize=(12, 3.6))
for ax, key in zip(axs, ["median reply (min)", "late-night %", "mean words"]):
    for i, w in enumerate(col):
        est, lo, hi = ci[f"{w}: {key}"]
        ax.errorbar(est, i, xerr=[[est - lo], [hi - est]], fmt="o", color=col[w], capsize=5, ms=8)
    ax.set_yticks([0, 1]); ax.set_yticklabels(list(col)); ax.set_ylim(-.6, 1.6); ax.set_title(key)
fig.suptitle("Bootstrap 95% confidence intervals (2,000 resamples)", y=1.03)
plt.tight_layout(); plt.savefig("figures/20_bootstrap_ci.png", bbox_inches="tight"); plt.close()
say("\nBOOTSTRAP 95% CIs\n" + "\n".join(f"  {k}: {v[0]:.2f} [{v[1]:.2f}, {v[2]:.2f}]" for k, v in ci.items()))

# ---------- 8. hypothesis tests ----------
tests = []
def add(name, h0, test, stat, p, note):
    tests.append(dict(hypothesis=name, H0=h0, test=test, statistic=round(float(stat), 3), p_value=float(p), effect=note))
a, b = d2[d2.who == "Me"].words, d2[d2.who == "Friend"].words
u = stats.mannwhitneyu(a, b); add("H1 message length differs", "same distribution of words/message", "Mann-Whitney U", u.statistic, u.pvalue, f"median {a.median():.0f} vs {b.median():.0f} words")
a, b = reply[reply.who == "Me"].gap_min, reply[reply.who == "Friend"].gap_min
u = stats.mannwhitneyu(a, b); add("H2 reply speed differs", "same distribution of reply times", "Mann-Whitney U", u.statistic, u.pvalue, f"median {a.median():.2f} vs {b.median():.2f} min")
k = (conv.starter == "Friend").sum(); bt = stats.binomtest(int(k), len(conv), .5)
add("H3 conversation starts are 50/50", "P(friend starts) = 0.5", "Binomial exact test", k, bt.pvalue, f"friend starts {k}/{len(conv)} = {k/len(conv):.0%}")
tab = pd.crosstab(d2.dow >= 5, d2.late); c = stats.chi2_contingency(tab)
add("H4 late-night share differs weekday vs weekend", "late-night share independent of weekend", "Chi-square independence", c[0], c[1],
    f"weekday {d2[d2.dow<5].late.mean():.1%} vs weekend {d2[d2.dow>=5].late.mean():.1%}")
tab = pd.crosstab(d2.who, d2.media); c = stats.chi2_contingency(tab)
add("H5 attachment share differs", "attachment share independent of sender", "Chi-square independence", c[0], c[1],
    f"me {d2[d2.who=='Me'].media.mean():.1%} vs friend {d2[d2.who=='Friend'].media.mean():.1%}")
kw = stats.kruskal(*[reply[reply.block == bl].gap_min for bl in blocks])
add("H6 reply time differs by time of day", "same reply-time distribution in all 4 blocks", "Kruskal-Wallis", kw.statistic, kw.pvalue,
    "medians: " + ", ".join(f"{bl.split()[0]} {reply[reply.block==bl].gap_min.median():.2f}" for bl in blocks))
T = pd.DataFrame(tests); T["sig_0.05"] = T.p_value < .05; T["sig_Bonferroni(0.0083)"] = T.p_value < .05 / 6
T["p_value"] = T.p_value.map(lambda p: f"{p:.2e}"); T.to_csv("figures/hypothesis_tests.csv", index=False)
say("\nHYPOTHESIS TESTS\n" + T[["hypothesis", "test", "p_value", "effect", "sig_0.05", "sig_Bonferroni(0.0083)"]].to_string(index=False))

# ---------- 9. clustering: what kinds of days do we have? ----------
feats = ["log_total", "late", "friend_share", "words", "media"]
X = StandardScaler().fit_transform(daily[feats])
sil = {k: silhouette_score(X, KMeans(k, n_init=10, random_state=0).fit_predict(X)) for k in range(2, 7)}
K = max(sil, key=sil.get); km = KMeans(K, n_init=10, random_state=0).fit(X); daily["cluster"] = km.labels_
order = daily.groupby("cluster").total.mean().sort_values().index.tolist()
cl = daily.groupby("cluster")[["words", "late"]].mean()
names = {c: "Daytime days" for c in cl.index}
names[cl.words.idxmax()] = "Long-text days"                     # a few days dominated by very long messages
names[cl.drop(cl.words.idxmax()).late.idxmax()] = "Night-owl days"  # most messages after midnight
daily["type"] = daily.cluster.map(names)
pal = ["#7b3fe4", "#f2a33a", "#0e8a8a", "#e0457b", "#7a8794", "#3a7bd5"]
pc = PCA(2).fit_transform(X)
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.5, 1]})
for i, c in enumerate(order): axs[0].scatter(*pc[daily.cluster.values == c].T, color=pal[i], alpha=.7, s=30, label=f"{names[c]} (n={int((daily.cluster==c).sum())})")
axs[0].legend(); axs[0].set(title=f"K-means (k = {K}): types of days, projected with PCA", xlabel="PC1", ylabel="PC2")
axs[1].bar(list(sil), list(sil.values()), color=["#7b3fe4" if k == K else "#c9c9d6" for k in sil])
axs[1].set(title="Choosing k: silhouette score", xlabel="k", ylabel="Silhouette")
plt.tight_layout(); plt.savefig("figures/21_clustering.png"); plt.close()
prof = daily.groupby("type")[["total", "late", "friend_share", "words", "media"]].mean()
prof.columns = ["Messages/day", "Late-night share", "Friend's share", "Avg words", "Attachment share"]
z = (prof - prof.mean()) / prof.std(ddof=0)
fig, ax = plt.subplots(figsize=(8, 2 + .6 * K)); im = ax.imshow(z.values, cmap="PuOr_r", vmin=-2, vmax=2, aspect="auto")
ax.set_xticks(range(5)); ax.set_xticklabels(prof.columns, rotation=20, ha="right"); ax.set_yticks(range(K)); ax.set_yticklabels(prof.index)
for i in range(K):
    for j in range(5): ax.text(j, i, f"{prof.values[i, j]:.2f}", ha="center", va="center", fontsize=9)
ax.set_title("What defines each type of day (colour = above/below average)"); plt.tight_layout(); plt.savefig("figures/22_cluster_profiles.png"); plt.close()
say(f"\nCLUSTERING: best k = {K} (silhouette {sil[K]:.2f}); silhouettes: " + ", ".join(f"k={k}: {v:.2f}" for k, v in sil.items()))
say(prof.round(2).assign(days=daily.type.value_counts()).to_string())

# ---------- 10. correlation heatmap ----------
cm = daily[["total", "late", "friend_share", "words", "media"]].corr()
cm.index = cm.columns = ["Messages/day", "Late-night share", "Friend's share", "Avg words", "Attachment share"]
fig, ax = plt.subplots(figsize=(6.5, 5)); im = ax.imshow(cm, cmap="PuOr_r", vmin=-1, vmax=1)
ax.set_xticks(range(5)); ax.set_xticklabels(cm.columns, rotation=30, ha="right"); ax.set_yticks(range(5)); ax.set_yticklabels(cm.columns)
for i in range(5):
    for j in range(5): ax.text(j, i, f"{cm.values[i, j]:.2f}", ha="center", va="center", fontsize=9)
ax.set_title("Correlation between daily features (Pearson)"); fig.colorbar(im); plt.tight_layout(); plt.savefig("figures/23_correlation_heatmap.png"); plt.close()
say("\nCORRELATIONS (daily)\n" + cm.round(2).to_string())

# ---------- 11. polar chart (cycle) + weekday bars ----------
cnt = d2.groupby("hour").size().reindex(range(24), fill_value=0)
fig = plt.figure(figsize=(5.5, 5.5)); ax = plt.subplot(projection="polar")
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
ax.bar(np.arange(24) * 2 * np.pi / 24, cnt.values, width=2 * np.pi / 24 * .9, color="#7b3fe4", alpha=.85)
ax.set_xticks(np.arange(0, 24, 3) * 2 * np.pi / 24); ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 3)])
ax.set_title("A 24-hour clock of our messages", pad=18); plt.tight_layout(); plt.savefig("figures/24_polar_clock.png"); plt.close()
wd = d2.groupby(["dow", "who"]).size().unstack(fill_value=0)
ax = wd.plot(kind="bar", color=[col[c] for c in wd.columns], figsize=(8, 4), width=.8)
ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], rotation=0); ax.set(title="Messages by weekday", xlabel="", ylabel="Messages")
plt.tight_layout(); plt.savefig("figures/25_weekday_bars.png"); plt.close()

open("figures/stats_report.txt", "w").write("\n".join(log))
