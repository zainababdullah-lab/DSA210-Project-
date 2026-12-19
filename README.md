After Midnight: a year of texting, in data

8,800 messages, 177 conversations, and a late-night habit that grew from 3% to 22%. A personal analysis of my own WhatsApp chat with one close contact (Dec 2025 - Dec 2026).

calendar late night

The question

When do we text, who starts the conversation, how fast do we reply, and how has our texting changed over time?

Key findings
Late-night texting grew. Messages sent between 00:00 and 05:00 rose from about 3% to about 22% (first vs. last 3 qualifying months), peaking at 50% in June 2026 (Spearman rho = 0.62, p = 0.054, borderline).
The chat is bursty. Intense stretches (Apr-May and Oct-Dec 2026) are separated by near-silence over the summer. The busiest day had 269 messages, and the longest run of consecutive active days was 22.
Conversations: 177 in total (a new one starts after 6 hours of silence), with a median of 36 messages; the longest lasted 20.9 hours.
Who starts? My friend starts 59% of conversations.
Style differences: I send 3+ messages in a row more often (21.6% of my turns vs 13.2%); 38.8% of my friend's messages are attachments vs 7.8% of mine.
Speed: median reply time is about 20 seconds for both of us.
Message length shows no clear trend (mine: p = 0.60; my friend's: p = 0.08).
My interpretation: <write 2-3 sentences, e.g. what might explain the June 2026 peak. Present it as a hypothesis.>
Rhythm and speed

by hour heatmap weekday vs weekend reply time by hour reply distribution

Conversations and style

starters conversation length style length by hour emojis

Over time

monthly cumulative message length busiest days

Method
Parse the WhatsApp .txt export with regex into (timestamp, sender, text); multi-line messages are merged.
Reply time = gap between one person's last message and the other's first reply (gaps over 6 h excluded); medians are used because reply times are skewed.
A conversation = messages separated by less than 6 hours.
Aggregate by hour, weekday and month (pandas, matplotlib). Trends tested with Spearman rank correlation, using only months with at least 100 messages.
Privacy

The raw chat is not in this repo. Only aggregated charts and counts are published, senders are anonymized ("Me" / "Friend"), and no message text is shown.

Limitations

One chat, about 12 usable months, no causal claims. With so few monthly points, a p-value near 0.05 is only weak evidence.

Reproduce

Put your own WhatsApp export in data/raw/ and run python src/analyze.py data/raw/_chat.txt.
