<h1 align="center">After Midnight 🌙</h1>
<p align="center"><b>10 nights produced half of everything we texted after midnight.</b><br>
14,500 messages · WhatsApp + Instagram · Dec 2025 - Dec 2026</p>

### 👉 [**Open the interactive version**](https://zainababdullah-lab.github.io/DSA210-Project-/) (sliders, filters, hover calendar)

![concentration](figures/29_marathon_concentration.png)

> **The question:** is my late-night texting with one close contact a *steady habit*, or *a few marathon nights*?
> **The answer:** marathon nights. All data is my own WhatsApp and Instagram export.

## TL;DR
| | |
|---|---|
| 🌙 **Marathon nights** | Of **2,188** after-midnight messages, the **top 10 nights hold 51%** and the **14 nights with 50+ messages hold 62%** |
| 📊 **Why that is unusual** | The top 10 *days* hold only **21%** of all our messages, so late nights are far more concentrated than texting in general |
| 🛌 **A normal late night** | Just **5 messages** (median). The biggest night had **214**. |
| 🎙️ **Voice notes** | About **35%** of my friend's messages vs **3-6%** of mine |
| 📞 **Who opens the chat?** | My friend starts **59%** of our 276 conversations |

## 1. Every night we texted after midnight
Most dots are quiet nights. The purple ones are the marathons.

![timeline](figures/30_marathon_nights_timeline.png)

**My interpretation:** <what were those marathon nights? Write 2-3 sentences, e.g. "Several fall in exam weeks / during trips..." Frame it as a hypothesis, not a certainty.>

**What about a trend?** The share of messages sent after midnight rose from about 3% to 21% over the year when both apps are pooled (p = 0.028), but it is **not significant within WhatsApp or Instagram alone**, so I treat it as suggestive. The marathon-night pattern is the robust finding.

## 2. Who does what
We write equally short messages (median 3 words each) and reply equally fast (about 13 seconds), but our roles differ.

![starters](figures/8_conversation_starters.png)
![voice notes](figures/28_voice_notes.png)

## 3. Our year at a glance
Each square is a day; darker means more messages. Our chat comes in intense bursts, and the busiest day had **538 messages**.

![calendar](figures/11_daily_calendar.png)
![polar](figures/24_polar_clock.png)

## 4. More charts
<details>
<summary><b>Click to see 20 more visuals</b></summary>

![late night share](figures/5_late_night_share.png)
![platform by month](figures/26_platform_by_month.png)
![clustering](figures/21_clustering.png)
![profiles](figures/22_cluster_profiles.png)
![style](figures/13_texting_style.png)
![heatmap](figures/2_heatmap.png)
![weekday vs weekend](figures/15_weekday_vs_weekend.png)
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
- **Monthly late-night share ~ month (both apps pooled):** +1.7 points per month, R² = 0.40, p = 0.028 (12 months). Not significant within either app alone (WhatsApp p = 0.15, Instagram p = 0.66), so treat it as suggestive.

![regression](figures/19_linear_regression.png)
</details>

---

<details>
<summary><b>Data, method, privacy and limitations</b></summary>

**Data:** my own WhatsApp export (8,800 messages) and Instagram export (5,748 messages), Dec 2025 - Dec 2026, merged into one timeline. I added Instagram because the chat moved apps over the year (July has **0 WhatsApp messages but 1,424 on Instagram**), so a single export would have shown a false gap. Voice notes are counted but the audio is not analysed.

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
