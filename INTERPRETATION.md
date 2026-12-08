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
- Agent's answer: The data supports DSketch54 as the user whose activity was hidden, not as the person who deleted it, since deleted rows carry no username and removing entries from an authentication log usually requires admin access. The company's logging design requires LogEntry to increase by exactly 1 with no gaps, yet 439 IDs are missing, and the entries on both sides of each gap belong to DSketch54, which indicates the deleted records came from his login activity. That makes him the first lead for follow-up, although the log alone cannot establish who performed the deletion. Before concluding anything, compare his share of all log rows with his share of the rows bordering the gaps: if he is a small share of the log but borders nearly every gap, chance is effectively ruled out; if he is a large share of the log anyway, being next to the gaps means little.
- Do you agree? I agree with it because it has very rationale reasoning and along a similar as mine. Overall though it's deductive reasoning was good, and important to think about all of the facts. 
## Part 5 — Holidays

Your baseline/expectation and what the bot found:

If the company is closed I'd expect very minimal logins, close to 0. However, with that being said I still do expect a few logins from people who want to finish a little bit of work or need to login and complete a little work over the day off. memorial day had 164 logins, Independence day had 8533, labor day had 169 logins, and Thanksgiving had 180. So we saw a pretty normal amount for 3/4 holidays. It did experience fewer than I expected on every holiday outside July 4th. 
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
