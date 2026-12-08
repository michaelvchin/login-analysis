# Findings and Interpretation

**Course/NetID:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

The pattern mostly makes sense for a business workforce: Monday–Friday are all ~232K–252K attempts and the weekend drops sharply, which is what you'd expect if people log in when they work. The range has 30–31 of each weekday, so the counts are comparable. Two things are less expected. First, Saturday (59,952) is about 2.7× Sunday (22,234). Some Saturday work is plausible, but the gap is large enough to check who is logging in on Saturdays. Second, Monday's failure rate is 22.17% versus about 19.2–19.4% every other day, which could be people forgetting passwords after the weekend or something else. The chart makes the weekday-versus-weekend split obvious at a glance, as well as how small Sunday is. In the table those are just seven similar-looking six-digit numbers. The chart doesn't help with the small differences between weekdays. The table is better for that, so FACTS.md keeps both.

## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]

**Post-termination logins:** [A sentence or two describing what you found.]

**Inactive accounts (30+ days, not terminated):** [A sentence or two describing what you found.]

**Non-employee logins:** [A sentence or two describing what you found.]

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

DSketch54 because the 439 records shown to be deleted are his which means that he has something to gain from the act of something getting deleted.

The agent's take:
- Agent's answer: [paste it]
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
