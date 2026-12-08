# Findings and Interpretation

**Course/NetID:** ACC 625, nawatson

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

It does make sense because the login by day are very high throughout the work week, while lower on the weekends. The chart makes it easy to see days of the week with not only the number but a bar to describe it as well. 
## Part 3 — The failure-rate list

Admin is at the top of the username failure list and it's uspicious because teh amin should probably have the least amount of failures. Also it is at 100% which must mean that we are missing something because rarely is data ever at 100%. We also notice it's in red which means that it is in the an employee files, which raises questions about who is trying to sign in. Also the second highest person has more than two times the amount of username failes which should raise flags about separation of duties at work. 

**Post-termination logins:** This is the highest which is concernign either because they are trying to sign in after being fired to steal company data or if it's an aggregation of people then it means a lot of firings would have gone on which could cause the company some trouble. There was thousands of successful logins by one person and 2,289 attempts were successful which isn't a good sign about security. 

**Inactive accounts (30+ days, not terminated):** Only two attempts of inactive accounts to login both seem to be successful and was about 1 and 1/2 months and just over 3 months of being inactive. 

**Non-employee logins:** 1,277 attempts and zero were sucessful. It looks to be hackers as 0 login attempts were from US most 220 are from China, and the there was 41 other countires that had attempts. 

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

DSketch54 because the 439 records shown to be deleted are his which means that he has something to gain from the act of something getting deleted. 

The agent's take:
- Agent's answer: Earlier I identified a candidate for who most likely deleted login records: DSketch54 (David Sketch). All 439 missing LogEntry numbers fall on the 13 dates when DSketch54, normally one of the most active users, has no surviving records, and they match DSketch54's usual noon start time and ~34-attempts-per-day volume, so the deleted records appear to be DSketch54's own logins. Write a two-sentence justification a reasonably skeptical audit manager would accept, and one additional test you'd run before concluding anything.
- Do you agree? [yes/no, and why or why not]

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

[What did you expect, and what did the bot compute?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 6 — Travel distance

Your threshold and what the bot flagged:

[What threshold or rule did you use, and how many pairs did it flag?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
