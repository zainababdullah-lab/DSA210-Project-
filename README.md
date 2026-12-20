<h1 align="center">After Midnight 🌙</h1>
<p align="center"><b>A year of texting, in data.</b><br>
14,500 messages · 2 apps · 1 "silent" summer that wasn't · a night-owl habit that grew 7x</p>

![calendar](figures/11_daily_calendar.png)

> I analysed my own WhatsApp and Instagram chats with one close contact (Dec 2025 - Dec 2026) to answer one question: **did our texting drift toward the night?** Spoiler: yes, and the data had a few surprises on the way.

## TL;DR
| | |
|---|---|
| 🌙 **Night shift** | Messages sent between midnight and 5 am went from **3% → 21%** over the year |
| 🔀 **The plot twist** | The "silent" summer was just me switching apps: **0 WhatsApp messages in July, 1,424 on Instagram** |
| 🎙️ **Voice-note person** | About **35%** of my friend's messages are voice notes, vs **3-6%** of mine |
| 📞 **Who opens the chat?** | My friend starts **59%** of our 276 conversations |
| ⚡ **Speed** | We both reply in about **13 seconds** (median) |
| 🔥 **Record day** | **538 messages** in a single day; longest daily streak: **29 days** |

---

## 1. The plot twist: the summer was not silent
My first analysis (WhatsApp only) showed the chat going dead in July. Then I added my Instagram export, and the gap vanished. **A single-source analysis would have told a wrong story.**

![platform by month](figures/26_platform_by_month.png)

## 2. The night shift
The share of messages sent between 00:00 and 05:00 grew from about **3%** to about **21%** (first vs last three months with enough data).
It's statistically significant: Spearman rho = 0.60, p = 0.039; regression slope +1.7 points per month, R² = 0.40, p = 0.028.

![late night](figures/5_late_night_share.png)

**My interpretation:** <write 2-3 sentences here: why do you think this happened? Call it a hypothesis, e.g. "One possible explanation is...">

## 3. Who does what
We write equally short messages (median 3 words each) and reply equally fast, but our styles differ.

| | Me | Friend |
|---|---|---|
| Starts the conversation | 41% | **59%** |
| Messages that are voice notes | 3-6% | **34-36%** |
| Sends 3+ messages in a row | **22%** of turns | 18% |

![starters](figures/8_conversation_starters.png)
![voice notes](figures/28_voice_notes.png)
![style](figures/13_texting_style.png)

## 4. A day in our life
Our chat has a clock. It peaks around **1 pm**, and **Sunday** is the busiest day of the week.

![polar](figures/24_polar_clock.png)
![heatmap](figures/2_heatmap.png)
![weekday vs weekend](figures/15_weekday_vs_weekend.png)

## 5. Four kinds of days
K-means clustering on daily features finds four types of days: **burst days** (about 105 messages, the most common), **typical days** (about 38), **night-owl days** (71% of messages after midnight) and a handful of **long-text days** where one huge pasted message dominates.

![clustering](figures/21_clustering.png)
![profiles](figures/22_cluster_profiles.png)

*(Honest note: the clusters overlap, with a silhouette score of only 0.27, so read them as rough descriptions.)*

## 6. More charts
<details>
<summary><b>Click to see 13 more visuals</b></summary>

![by hour](figures/1_messages_by_hour.png)
![platform rhythm](figures/27_platform_rhythm.png)
![reply time by hour](figures/3_reply_time_by_hour.png)
![reply distribution](figures/7_reply_time_distribution.png)
![conversation length](figures/9_conversation_length.png)
![length by hour](figures/14_length_by_hour.png)
![emojis](figures/12_emoji_usage.png)
![monthly](figures/4_monthly_volume.png)
![cumulative](figures/10_cumulative_messages.png)
![message length](figures/6_message_length_trend.png)
![busiest days](figures/16_busiest_days_and_silences.png)
![weekday bars](figures/25_weekday_bars.png)
![correlation](figures/23_correlation_heatmap.png)

</details>

---

## 🔬 The statistics behind it
Everything below uses concepts from the course. Significance level 0.05, with a Bonferroni correction (0.0083) for six tests. Code: [`src/stats_analysis.py`](src/stats_analysis.py).

<details>
<summary><b>Descriptive statistics, outliers and box plots</b></summary>

| | Me | Friend |
|---|---|---|
| Words per message: mean / **median** | 10.3 / **3** | 6.0 / **3** |
| Words per message: variance | 32,853 | 1,322 |
| Reply time (min): mean / **median** | 5.3 / **0.23** | 6.8 / **0.22** |
| IQR outliers (words, replies) | 6.2%, 12.2% | 10.1%, 13.0% |

The **mean is misleading**: a few pasted texts of thousands of words inflate it, while the median is 3. So I use medians and rank-based tests.

![boxplots](figures/17_boxplots.png)
</details>

<details>
<summary><b>Central Limit Theorem and bootstrap confidence intervals</b></summary>

Reply times are extremely skewed (skewness 7.3), but the means of 5,000 samples of 30 replies are close to normal (skewness 1.4), as the CLT predicts.

![clt](figures/18_clt_demo.png)

Bootstrap 95% confidence intervals (2,000 resamples):

| Statistic | Me | Friend |
|---|---|---|
| Median reply (min) | 0.23 [0.22, 0.25] | 0.22 [0.20, 0.23] |
| Late-night share (%) | 15.6 [14.7, 16.4] | 14.5 [13.7, 15.3] |
| Mean words | 10.3 [6.5, 14.9] | 6.0 [5.3, 7.0] |

![ci](figures/20_bootstrap_ci.png)
</details>

<details>
<summary><b>Six hypothesis tests</b></summary>

| Hypothesis (H0 = no difference) | Test | p-value | Result |
|---|---|---|---|
| H1: message length differs (median 3 vs 3) | Mann-Whitney U | 0.43 | Fail to reject |
| H2: reply speed differs (0.23 vs 0.22 min) | Mann-Whitney U | 0.63 | Fail to reject |
| H3: conversation starts are 50/50 (friend 59%) | Binomial exact | 0.003 | Reject H0 |
| H4: late-night share differs weekday vs weekend (14.6% vs 16.0%) | Chi-square | 0.031 | Reject at 0.05, not after Bonferroni; tiny effect |
| H5: attachment share differs (7.3% vs 36.6%, mostly voice notes) | Chi-square | < 1e-300 | Reject H0 |
| H6: reply time differs by time of day | Kruskal-Wallis | 3e-27 | Reject H0 (afternoons are fastest) |

Significant does not always mean large: H4 and H6 are real but small, while H3 and H5 are the big effects.
</details>

<details>
<summary><b>Linear regression</b></summary>

- **My daily messages ~ friend's daily messages:** slope 0.98, **R² = 0.90**, p < 1e-90 (193 days). It shows the back-and-forth of conversation, not causation.
- **Monthly late-night share ~ month:** +1.7 points per month, R² = 0.40, p = 0.028 (12 months).

![regression](figures/19_linear_regression.png)
</details>

---

<details>
<summary><b>Data, method, privacy and limitations</b></summary>

**Data:** my own WhatsApp export (8,800 messages) and Instagram export (5,748 messages), Dec 2025 - Dec 2026, merged into one timeline. Voice notes are counted but the audio is not analysed.

**Method:** parse both exports ([`src/load_data.py`](src/load_data.py)); reply time = gap between one person's last message and the other's reply (gaps over 6 h excluded); a conversation = messages separated by less than 6 h; trends use only months with at least 100 messages. Tools: pandas, matplotlib, SciPy, scikit-learn.

**Privacy:** the raw chats are **not** in this repo. Only aggregated charts and tables are published, senders are anonymised and no message text is shown.

**Limitations:** one person's chats, about 12 usable months, no causal claims. Messages within a conversation are not independent, so p-values are optimistic. Pasted long messages distort means, so medians are used. Cluster separation is weak. Timestamps are in local time.

**Reproduce:**
```
pip install pandas matplotlib scipy scikit-learn
python src/analyze.py data/raw/_chat.txt data/raw/message_1.html
python src/stats_analysis.py data/raw/_chat.txt data/raw/message_1.html
```
</details>
