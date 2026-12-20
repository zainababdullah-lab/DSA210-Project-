# After Midnight: a year of texting, in data

> **14,500 messages across WhatsApp and Instagram, a "silent" summer that wasn't, and a late-night habit that grew from 3% to 21%.**
> A personal analysis of my own chats with one close contact (Dec 2025 - Dec 2026).

**Start here:** the [daily calendar](figures/11_daily_calendar.png), the [platform switch](figures/26_platform_by_month.png) and the [late-night trend](figures/5_late_night_share.png) tell the story in 30 seconds.

![platform by month](figures/26_platform_by_month.png)
![calendar](figures/11_daily_calendar.png)
![late night](figures/5_late_night_share.png)

## The question
**Headline hypothesis:** our texting shifted toward late nights over the year. Supporting questions: when do we text, who starts conversations, how fast do we reply, and does it differ across platforms?

## Data
| Source | Messages | Period |
|---|---|---|
| WhatsApp export (.txt) | 8,800 | Dec 2025 - Dec 2026 |
| Instagram export (.html) | 5,748 | Dec 2025 - Dec 2026 |

Both exports are my own. Timestamps are in local time and the two platforms are merged into one timeline. Voice notes are counted (1,187 on Instagram) but their audio files are not analysed. **The raw files are not in this repo** (privacy); only aggregated charts and tables are published, senders are anonymised ("Me" / "Friend") and no message text is shown.

## Key findings
- **The summer was not silent, I just switched apps.** WhatsApp has **0 messages in July**, but Instagram has **1,424**. A WhatsApp-only analysis would have wrongly shown a gap.
- **Late-night texting grew.** The share of messages sent 00:00-05:00 rose from about **3%** to about **21%** (first vs. last 3 qualifying months). Spearman rho = 0.60, p = 0.039; linear regression +1.7 percentage points per month, R² = 0.40, p = 0.028 (12 months).
- **Friend starts more conversations:** **59%** of 276 conversations (p = 0.003, survives the Bonferroni correction).
- **Voice notes are my friend's thing:** about **34-36%** of my friend's messages are voice notes vs **3-6%** of mine.
- **We are equally fast and equally brief:** median **3 words** per message each (p = 0.43) and median reply time about **13-14 seconds** each (p = 0.63).
- **We reply fastest in the afternoon** (median 0.17 min) and slowest at night and in the evening (0.27 min), p = 3e-27, a small but clear effect.
- **Bursty chat:** the busiest day had **538 messages**, the longest run of consecutive active days was **29**, and the median conversation has **27.5 messages**.
- **My interpretation:** <write 2-3 sentences, e.g. why late-night texting grew. Present it as a hypothesis.>

## Statistical analysis
Script: [`src/stats_analysis.py`](src/stats_analysis.py). Significance level 0.05, with a Bonferroni correction (0.05 / 6 = 0.0083) for the six hypothesis tests.

### 1. Descriptive statistics and outliers
| | Me | Friend |
|---|---|---|
| Words per message: mean / **median** | 10.3 / **3** | 6.0 / **3** |
| Words per message: variance | 32,853 | 1,322 |
| Reply time (min): mean / **median** | 5.3 / **0.23** | 6.8 / **0.22** |
| Reply time: skewness | 7.8 | 6.9 |
| IQR outliers (words, replies) | 6.2%, 12.2% | 10.1%, 13.0% |

The **mean is misleading** here: a few pasted texts with thousands of words inflate it, while the median is 3 words. The analysis therefore uses medians and rank-based tests.

![boxplots](figures/17_boxplots.png)

### 2. Central Limit Theorem
Reply times are extremely skewed (skewness 7.3), but the means of 5,000 random samples of 30 replies are close to normal (skewness 1.4), as the CLT predicts.

![clt](figures/18_clt_demo.png)

### 3. Sampling: bootstrap 95% confidence intervals (2,000 resamples)
| Statistic | Me | Friend |
|---|---|---|
| Median reply (min) | 0.23 [0.22, 0.25] | 0.22 [0.20, 0.23] |
| Late-night share (%) | 15.6 [14.7, 16.4] | 14.5 [13.7, 15.3] |
| Mean words | 10.3 [6.5, 14.9] | 6.0 [5.3, 7.0] |

![ci](figures/20_bootstrap_ci.png)

### 4. Hypothesis tests
| Hypothesis (H0 = no difference) | Test | p-value | Result |
|---|---|---|---|
| H1: message length differs (median 3 vs 3 words) | Mann-Whitney U | 0.43 | **Fail to reject** |
| H2: reply speed differs (0.23 vs 0.22 min) | Mann-Whitney U | 0.63 | **Fail to reject** |
| H3: conversation starts are 50/50 (friend starts 59%) | Binomial exact | 0.003 | Reject H0 |
| H4: late-night share differs weekday vs weekend (14.6% vs 16.0%) | Chi-square | 0.031 | Reject at 0.05, **not** after Bonferroni; tiny effect |
| H5: attachment share differs (7.3% vs 36.6%, mostly voice notes) | Chi-square | < 1e-300 | Reject H0 |
| H6: reply time differs by time of day | Kruskal-Wallis | 3e-27 | Reject H0 |

Statistically significant does not always mean practically large: H4 and H6 are real but small, while H3 and H5 are the large effects.

### 5. Linear regression
- **My daily messages ~ friend's daily messages:** slope = 0.98, **R² = 0.90**, p < 1e-90 (193 days). On days my friend sends 10 more messages, I send about 10 more. This shows the back-and-forth of conversation, not causation.
- **Monthly late-night share ~ month:** +1.7 percentage points per month, R² = 0.40, **p = 0.028** (12 months).

![regression](figures/19_linear_regression.png)

### 6. Clustering: what kinds of days do we have?
K-means on 5 standardised daily features (messages, late-night share, friend's share, average words, attachment share). The silhouette score picks **k = 4**, but only barely (0.27 vs 0.26 for k = 3), so the clusters overlap and should be read as rough descriptions.

| Cluster | Days | Messages/day | Late-night share | Avg words |
|---|---|---|---|---|
| Burst days | 95 | 105 | 6% | 6.7 |
| Typical days | 66 | 38 | 5% | 7.5 |
| Night-owl days | 27 | 68 | 71% | 8.1 |
| Long-text days | 5 | 24 | 0% | 127 |

![clustering](figures/21_clustering.png)
![profiles](figures/22_cluster_profiles.png)

### 7. More views
![correlation](figures/23_correlation_heatmap.png)
![polar](figures/24_polar_clock.png)
![weekday](figures/25_weekday_bars.png)

## Platform comparison
![rhythm by platform](figures/27_platform_rhythm.png)
![voice notes](figures/28_voice_notes.png)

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
1. Parse both exports ([`src/load_data.py`](src/load_data.py)) into (timestamp, sender, text, platform). Multi-line messages are merged, and Instagram text encoding is repaired.
2. Reply time = gap between one person's last message and the other's first reply (gaps over 6 h excluded). Medians are used because reply times are skewed.
3. A *conversation* = messages separated by less than 6 hours, across both platforms.
4. Aggregate by hour, weekday and month (pandas, matplotlib). Tests, regression, bootstrap and clustering use SciPy and scikit-learn; trends use only months with at least 100 messages.

## Limitations
One person's chats, about 12 usable months, no causal claims. Messages within a conversation are not independent, so the p-values are optimistic. Very long pasted messages distort means, so medians are used. Cluster separation is weak (silhouette 0.27). Voice-note audio was not analysed.

## Reproduce
Put your own exports in `data/raw/` and run:
```
pip install pandas matplotlib scipy scikit-learn
python src/analyze.py data/raw/_chat.txt data/raw/message_1.html
python src/stats_analysis.py data/raw/_chat.txt data/raw/message_1.html
```
