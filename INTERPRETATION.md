# Findings and Interpretation

**Course/NetID:** Acc 625, kjsaxton

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

[Does the day-of-week pattern make sense? Does the chart make anything easier to see than the numbers alone?]
Yes it makes sense the number of login attempts drop on the weekend which is expected, and the chart shows the dropoff just as if not more dramatically than the numbers do.
## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]
The username is admin, this is suspicious because it is the highest failure rate (100%) and not the username of an employee.
**Post-termination logins:** [A sentence or two describing what you found.] 4,595 logins by 5 terminated employees (3,413 succeeded). KMathwen54 was terminated in 2013 and logged in throughout 2022.

**Inactive accounts (30+ days, not terminated):** [A sentence or two describing what you found.]
Two employees that are not terminated, AFilon70 and EJeanneau51, have not logged in in 30+ days despite working for the company.
**Non-employee logins:** [A sentence or two describing what you found.]
From the non employee logins China has the most with 220.
## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

Alena Bovaird, because her username, ABovaird72, is present before the first gap on all 13 gap days and she is still employed.
The agent's take:
- Agent's answer:Two-sentence justification:
ABovaird72 appears in the log before the first gap on all 13 gap days, so she was active in the system at the time the missing entries were removed on every one of those days, and she remains employed, so she can still be interviewed and her access reviewed. This makes her a priority lead for follow-up, not a conclusion, because presence in the log shows opportunity and not that she deleted anything.

One additional test: a base-rate comparison.
For every username in the log, count how many of the 13 gap days it appears before the first gap, using only users who were employed on those days (join to the employee data by UserName, with a left join from the log so non-employee usernames stay visible). A skeptical manager's first objection will be that most active employees probably show up before the gap on most days. If many users also score 13 of 13, her pattern is not distinctive. If she is one of a few, or the only one, the lead is much stronger. As a tiebreaker, compare each user's last successful login before each gap, since the closest one is more telling than mere presence earlier that day.

Before running it, I'd confirm what "first gap" means. If it means the first gap on each day, define the cutoff per day. If it means the first gap in the whole log, only one day's data sits before it, and the test needs to be rebuilt around that.

- Do you agree? Yes I agree for the most part, as I am aware it is not a conclusion, but I am pretty confident that she is the top candidate.

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

My baseline was the average logins on the same weekday in the four weeks before and after each holiday (about 8,000–8,450, a normal workday), plus the average weekend day in the same window (about 1,330–1,415). Since the company is closed, I expected each holiday to be far below a workday and at or below a weekend day. Memorial Day (164), Labor Day (169) and Thanksgiving (180) matched that. Independence Day did not with 8,533 attempts, with a normal Monday, being only 73 users. I expected there to be much less logins on holidays, however the bot found that 4th of July had more attempts than a normal monday.

The agent's take:
- Agent's answer: Independence Day (2022-07-04) is the outlier. The other three holidays look like what you'd expect. Memorial Day, Labor Day and Thanksgiving each ran at about 2% of the workday baseline, with 114 to 124 distinct users and failure rates of 18 to 23%, close to the roughly 19% baseline.

July 4 breaks the pattern in three ways:

Volume: 8,533 attempts, which is 103.8% of a normal workday and about 6.4 times the weekend baseline. Most holidays here ran at 2% of a workday.
Few users: only 73 distinct users, against about 418 on a normal workday.
Failures: a 99.12% failure rate, against about 19% normally. That leaves roughly 75 successful logins out of 8,533.

Many failed attempts from few usernames on a day when almost no one is working looks like automated credential guessing (brute force, password spraying or credential stuffing), not employees. I'd investigate it in this order:

Concentration: count attempts per username and per IP address. A handful of IPs or usernames carrying thousands of attempts points to a single attacker or script.
Origin: look at the country, state and latitude/longitude of the failures. Compare them with where employees normally log in from, and look for one source or many (a botnet).
Targets: separate usernames that belong to employees from those that don't, using a left join from the log to the employee data. Guessed names that match no employee suggest enumeration. Look at ex-employees too, since a terminated account that still works would be a serious finding.
The ~75 successes: find which accounts they were, what IPs they came from, and whether they came after long runs of failures on the same account. Those would be possible compromises. I'd then follow those accounts' activity on July 5 and later.
Timing: plot attempts by hour. A flat, round-the-clock pattern or a tight burst means automation. A human-like daytime curve would point elsewhere.
Your audit question: check whether any LogEntry gaps fall on or near July 4, and which usernames succeeded around them. If the attack and the deleted records line up, that changes how much weight to put on any one employee being the deleter.

My read is only that this day deserves scrutiny. The summary can't tell us who was behind it, or whether it was malicious or something benign like a misconfigured integration retrying with bad credentials. The per-IP and per-user breakdown would settle that fastest.
- Do you agree? I do agree, based off of past charts the assumption that these were failed logins by non-employees.

## Part 6 — Travel distance

Your threshold and what the bot flagged: 

[What threshold or rule did you use, and how many pairs did it flag?]
Rule: a pair is flagged if two consecutive US logins by the same user are 100 miles or more apart and the implied speed is over 60 mph, meaning the user couldn't have driven it.

Result: 47 flagged pairs, 0 on the same day.
The agent's take:
- Agent's answer: What separates the two groups

A flagged pair is probably explainable when:

The distance comes from the data, such as a state label that doesn't match its own coordinates, or round-number coordinates that look like a coarse fallback.
The gap leaves enough time to travel (a long gap, and only a few crossings).
The user then stays in the new place instead of snapping back.
The IPs belong to a known VPN or corporate range and always map to the same fixed point.

A pair is worth investigating when:

The implied speed is beyond any real trip (the 8-hour crossings here).
The user shuttles A→B→A→B over weeks instead of relocating.
Failures are mixed in, especially a failure on arrival.
Two distinct IP pools alternate on the same account.
HR or travel records can't corroborate the movement.

Three calls

DGrose49, entries 6248846 → 6249170: dismiss as data noise. Both rows are labeled Kansas. The first has coordinates for Champaign, Illinois, which contradicts its own state, and the second is a round 38.0, -97.0. The 491.8 miles comes from bad coordinates, not movement. Even taken at face value, 60.6 mph over 8 hours is feasible. I'd fix the flag logic to skip pairs where the state matches or the coordinates are placeholders.
MPiddlesden66, 5324631 → 5324938 (June 16–17): investigate, high priority. This is 1,782 miles in 8.1 hours, or 219 mph. The user was logged in at 23:46 in Illinois and at 07:53 in California, with no realistic way to fly between them. The second login was a failure from 173.230.116.243. A failure on arrival fits someone else using the account, or a credential problem on a second device.
MPiddlesden66, 6283303 → 6291573 (Nov 22–23): explainable alone, but I wouldn't clear it. At 23.9 hours and 75 mph it looks like an ordinary flight the day before Thanksgiving. It is one of about 46 Illinois↔California crossings by the same user, though. That is nearly the whole file, and it runs from May through November. Real travel doesn't repeat like that, so the finding is the pattern, not this pair.

In the pattern, every crossing happens overnight and never within a day, and the shortest gap is 8.1 hours. The Illinois side uses many rotating addresses. The California side includes four adjacent 173.230.116.x addresses that share identical coordinates, which looks like one provider, office or VPN block. I'd run an ASN/WHOIS lookup on those before drawing conclusions. The most likely explanations are a shared or compromised account, or a VPN or remote-access setup. I can't tell which from this file.

One assumption to check: the Hours column is only meaningful if all timestamps use the same timezone. A 2-hour Illinois/California mismatch wouldn't change the conclusions, but it's worth confirming.
- Do you agree? [yes/no, and why or why not]
  I agree with everything except that Dgrose49 should be dismissed as data noise.

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
I looked for patterns in unusual login hours, IP addresses shared by many users, days when one person's volume spiked against their own normal, signs of scripted logins, and how failed attempts relate to the next successful one. The one finding is that there's no sign of an account-lockout control. 200 times, a user failed 6 or more times in a row within 30 minutes and then logged in successfully, usually within about 18 seconds (79 users; worst case 11 failures in 5 minutes, then a success 4 seconds later). I think this is worth escalating as a control-design issue, not as an accusation against any user. The additional check would be to get the system's configured lockout setting. If it says to lock after 5 failures, these 200 runs show the control isn't working. If there's no lockout setting at all, it's a missing control.
