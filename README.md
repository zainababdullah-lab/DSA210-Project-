# After Midnight: a year of texting, in data

> **8,800 messages, 177 conversations, and a late-night habit that grew from 3% to 22%.**
> A personal analysis of my own WhatsApp chat with one close contact (Dec 2025 - Dec 2026).

![calendar](figures/11_daily_calendar.png)
![late night](figures/5_late_night_share.png)

## The question
When do we text, who starts the conversation, how fast do we reply, and how has our texting changed over time?

## Key findings
- **Late-night texting grew.** Messages sent between 00:00 and 05:00 rose from about **3%** to about **22%** (first vs. last 3 qualifying months), peaking at **50% in June 2026** (Spearman rho = 0.62, p = 0.054, borderline).
- **The chat is bursty.** Intense stretches (Apr-May and Oct-Dec 2026) are separated by near-silence over the summer. The busiest day had **269 messages**, and the longest run of consecutive active days was **22**.
- **Conversations:** 177 in total (a new one starts after 6 hours of silence), with a median of **36 messages**; the longest lasted **20.9 hours**.
- **Who starts?** My friend starts **59%** of conversations.
- **Style differences:** I send 3+ messages in a row more often (**21.6%** of my turns vs **13.2%**); **38.8%** of my friend's messages are attachments vs **7.8%** of mine.
- **Speed:** median reply time is about **15-17 seconds** for both of us.
- **Message length** shows no clear trend (mine: p = 0.60; my friend's: p = 0.08).
- **My interpretation:** <write 2-3 sentences, e.g. what might explain the June 2026 peak. Present it as a hypothesis.>

## Statistical analysis
Script: [`src/stats_analysis.py`](src/stats_analysis.py). Period analysed: Dec 2025 - Dec 2026. Significance level 0.05, plus a Bonferroni correction (0.05 / 6 = 0.0083) for the six hypothesis tests.

### 1. Descriptive statistics and outliers
| | Me | Friend |
|---|---|---|
| Words per message: mean / **median** | 12.2 / **3** | 5.1 / **2** |
| Words per message: variance | 51,572 | 2,072 |
| Reply time (min): mean / **median** | 4.2 / **0.28** | 6.4 / **0.23** |
| Reply time: skewness | 9.3 | 6.9 |
| IQR outliers (words, replies) | 7.2%, 14.5% | 8.7%, 15.0% |

The **mean is misleading** here: a few pasted texts of thousands of words inflate it (the median is only 2-3 words), so the analysis uses medians and rank-based tests.

![boxplots](figures/17_boxplots.png)

### 2. Central Limit Theorem
Reply times are extremely skewed (skewness 7.9), but the means of 5,000 random samples of 30 replies are close to normal (skewness 1.4), as the CLT predicts.

![clt](figures/18_clt_demo.png)

### 3. Sampling: bootstrap 95% confidence intervals (2,000 resamples)
| Statistic | Me | Friend |
|---|---|---|
| Median reply (min) | 0.28 [0.27, 0.30] | 0.23 [0.23, 0.25] |
| Late-night share (%) | 17.0 [15.9, 18.1] | 15.3 [14.2, 16.4] |
| Mean words | 12.2 [6.4, 19.4] | 5.1 [4.1, 6.7] |

![ci](figures/20_bootstrap_ci.png)

### 4. Hypothesis tests
| Hypothesis (H0 = no difference) | Test | p-value | Result |
|---|---|---|---|
| H1: message length differs (median 3 vs 2 words) | Mann-Whitney U | 4.6e-04 | Reject H0 |
| H2: reply speed differs (0.28 vs 0.23 min) | Mann-Whitney U | 1.7e-03 | Reject H0 |
| H3: conversation starts are 50/50 (friend starts 59%) | Binomial exact | 0.024 | Reject at 0.05, **not** after Bonferroni |
| H4: late-night share differs weekday vs weekend (14.1% vs 23.1%) | Chi-square | 3.9e-22 | Reject H0 |
| H5: attachment share differs (7.8% vs 38.8%) | Chi-square | 2.5e-266 | Reject H0 |
| H6: reply time differs by time of day | Kruskal-Wallis | 0.75 | **Fail to reject** |

Statistically significant does not always mean practically large: H1 and H2 are real but tiny differences (1 word, 3 seconds). H4 and H5 are the large effects.

### 5. Linear regression
- **My daily messages ~ friend's daily messages:** slope = 1.22, **R² = 0.89**, p < 1e-60 (126 days). On days my friend sends 10 more messages, I send about 12 more. This shows the back-and-forth of conversation, not causation.
- **Monthly late-night share ~ month:** +2.6 percentage points per month, R² = 0.24, **p = 0.15** (10 months). The upward trend is suggestive but **not statistically significant** (a Spearman test gave p = 0.054).

![regression](figures/19_linear_regression.png)

### 6. Clustering: what kinds of days do we have?
K-means on 5 daily features (messages, late-night share, friend's share, average words, attachment share), standardized. The silhouette score picks **k = 3** (0.37, moderate separation).

| Cluster | Days | Messages/day | Late-night share | Avg words |
|---|---|---|---|---|
| Daytime days | 103 | 69 | 3% | 6.3 |
| Night-owl days | 19 | 83 | 67% | 4.3 |
| Long-text days | 4 | 24 | 0% | 175 |

![clustering](figures/21_clustering.png)
![profiles](figures/22_cluster_profiles.png)

### 7. More views
![correlation](figures/23_correlation_heatmap.png)
![polar](figures/24_polar_clock.png)
![weekday](figures/25_weekday_bars.png)

## Rhythm and speed
![by hour](figures/1_messages_by_hour.png)
![heatmap](figures/2_heatmap.png)
![weekday vs weekend](figures/15_weekday_vs_weekend.png)
![reply time by hour](figures/3_reply_time_by_hour.png)
![reply distribution](figures/7_reply_time_distribution.png)

## Conversations and style
![starters](figures/8_conversation_starters.png)
![conversation length](figures/9_conversation_length.png)
![style](figures/13_texting_style.png)
![length by hour](figures/14_length_by_hour.png)
![emojis](figures/12_emoji_usage.png)

## Over time
![monthly](figures/4_monthly_volume.png)
![cumulative](figures/10_cumulative_messages.png)
![message length](figures/6_message_length_trend.png)
![busiest days](figures/16_busiest_days_and_silences.png)

## Method
1. Parse the WhatsApp `.txt` export with regex into (timestamp, sender, text); multi-line messages are merged.
2. Reply time = gap between one person's last message and the other's first reply (gaps over 6 h excluded); medians are used because reply times are skewed.
3. A *conversation* = messages separated by less than 6 hours.
4. Aggregate by hour, weekday and month (pandas, matplotlib). Trends tested with Spearman rank correlation, using only months with at least 100 messages.

## Privacy
The raw chat is **not** in this repo. Only aggregated charts and counts are published, senders are anonymized ("Me" / "Friend"), and no message text is shown.

## Limitations
One chat, about 12 usable months, no causal claims. Messages within a conversation are not independent, so the p-values are optimistic. Very long pasted messages distort means, so medians are used. With so few monthly points, a p-value near 0.05 is only weak evidence.

## Reproduce
Put your own WhatsApp export in `data/raw/` and run `python src/analyze.py data/raw/_chat.txt` and `python src/stats_analysis.py data/raw/_chat.txt` (needs pandas, matplotlib, scipy, scikit-learn).

