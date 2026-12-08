# Findings and Interpretation

**Course/NetID:** ACC 625, nawatson

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

It does make sense because the login by day are very high throughout the work week, while lower on the weekends. The chart makes it easy to see days of the week with not only the number but a bar to describe it as well. 
## Part 3 — The failure-rate list

Admin is at the top of the username failure list and it's suspicious because the admin should probably have the least amount of failure, and it isn't in the employee file. Also it is at 100% which must mean that we are missing something because rarely is data ever at 100%. We also notice it's in red which means that it is in the an employee files, which raises questions about who is trying to sign in. Also the second highest person has more than two times the amount of username failes which should raise flags about separation of duties at work. 

**Post-termination logins:** This is the highest which is concerning either because they are trying to sign in after being fired to steal company data or if it's an aggregation of people then it means a lot of firings would have gone on which could cause the company some trouble. There was thousands of successful logins by one person and 2,289 attempts were successful which isn't a good sign about security. 

**Inactive accounts (30+ days, not terminated):** Only two attempts of inactive accounts to login both haven't logged in 1 and 1/2 months and the other just over 3 months of being inactive. 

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
- Agent's answer: Independence Day doesn't match. It had 8,533 login attempts, slightly more than a normal Monday, while the other three holidays were at about 2% of normal. That's because one account, EJeanneau51, made 8,445 attempts that day, 8,444 of them from North Korea, and almost all of them failed. Without that account, July 4 was the quietest of the four holidays.

The first thing I'd investigate is whether any of EJeanneau51's attempts succeeded, especially the one US login and whether it came after the North Korea attempts. A success after thousands of failures would mean the account may have been broken into.
- Do you agree? I agree with the 4th of July answer because it does look very suspicious and should riase some red flags which the AI bot points out. It did a good job of flagging the account that was affected and where the attacks were coming from. 

## Part 6 — Travel distance

Your threshold and what the bot flagged:

The travel rule we used was pair gets flagged when the implied speed between two consecutive US logins is over 70 mph. Which it claculated was faster than anyone could reasonably drive, so they would have had to fly and thus caused the bot to flag 46 pairs. 
The agent's take:
- A flagged pair is explainable when the trip could have been made by plane, and the same two locations keep coming up for that user, or the location jump looks like a VPN or imprecise location data. It's worth investigating when the trip couldn't have happened in the time, when one location is new for that user, or when both logins succeeded while the account kept switching between places.

On your chart, all 46 flagged pairs fall below the flight line and are all about 1,800 miles apart. The repeated distance points to the same two locations each time, so most of them are probably travel or a VPN.

- Do you agree? I do agree because it sounds like very logical suggestions to conclude based on how someone travels. It fits the feasibility criteria of it and I beleive therefore that Claude used the right scenario to base it's assumptions off of. 

## Part 7 — What we found on our own

I looked at unusual timing and if it aligned with the timezone that the employee was expected to be in. Claude code found that start times look to be around the same at 9 am except Arizona which only had one 6 am login which is an employee that works an earlier shift most likely to match Eastern timezone or better align with Central time. It seems that cental is the most prominent timezone because that where tha mjority of logins are happening. KMathwen54 was terminated however someone has been using his login for the last 137 days at noon. On July 4th when there was suspect activity at 4 am EJeanneau51 login was used it was 4 am which was a very unusual time for an employee to log in and therefore should be something of note.
