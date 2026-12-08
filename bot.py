COURSE = 625
NETID = "nawatson"

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Fixed "today" for every staleness / how-long-ago question.
TODAY = pd.Timestamp("2022-12-01")

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
CHART_DIR = BASE_DIR / "charts"
FACTS_PATH = BASE_DIR / "FACTS.md"

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_data():
    """Load both files with real date types. Blank cells stay null (NaT/NaN)."""
    log = pd.read_csv(DATA_DIR / "login_log.csv.gz")
    log["Date"] = pd.to_datetime(log["Date"], format="%Y-%m-%d")

    emp = pd.read_csv(DATA_DIR / "employee_data.csv")
    emp["StartDate"] = pd.to_datetime(emp["StartDate"], format="%m/%d/%Y")
    emp["EndDate"] = pd.to_datetime(emp["EndDate"], format="%m/%d/%Y")
    return log, emp


def part2_login_overview(log, emp):
    """Part 2: totals, failure rate, day-of-week pattern + chart, attempts per active employee-day."""
    # a. Total attempts — log only, no join.
    total = len(log)

    # b. Failure percentage — log only, no join.
    failures = int((log["LoginSuccess"] == "Failure").sum())
    fail_pct = round(failures / total * 100, 2)

    # c. Attempts by day of week — log only, no join.
    dow = (log["Date"].dt.day_name()
           .value_counts()
           .reindex(DAY_ORDER, fill_value=0))
    CHART_DIR.mkdir(exist_ok=True)
    chart_path = CHART_DIR / "logins_by_day_of_week.png"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(dow.index, dow.values, color="#4C72B0")
    ax.set_title("Login attempts by day of week (May 1 – Nov 30, 2022)")
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    for i, v in enumerate(dow.values):
        ax.text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    # d. Avg attempts per employee per ACTIVE day.
    # Inner join log -> employees: "per employee" excludes non-employee accounts (Admin).
    # An active day = a (user, date) pair with at least one attempt (success or failure).
    emp_log = log.merge(emp[["UserName"]], on="UserName", how="inner")
    per_user_day = emp_log.groupby(["UserName", "Date"]).size()
    avg_per_active_day = round(per_user_day.mean(), 2)
    n_emp_active = per_user_day.index.get_level_values("UserName").nunique()

    dow_table = "\n".join(["| Day | Attempts |", "|---|---:|"] +
                          [f"| {d} | {v:,} |" for d, v in dow.items()])
    body = "\n".join([
        f"- **a. Total login attempts:** {total:,}",
        f"- **b. Failed logins:** {failures:,} of {total:,} = **{fail_pct:.2f}%**",
        "- **c. Login attempts by day of week:**",
        "",
        dow_table,
        "",
        f"![Login attempts by day of week](charts/{chart_path.name})",
        "",
        f"- **d. Average login attempts per employee per active day:** **{avg_per_active_day:.2f}** "
        f"({len(emp_log):,} attempts by {n_emp_active} employees across {len(per_user_day):,} "
        f"employee-days with at least one attempt; non-employee usernames excluded: "
        f"{len(log) - len(emp_log):,} attempts)",
    ])
    return "Part 2 — Login overview", body


def part3_employee_logins_and_failure_rates(log, emp):
    """Part 3: per-employee success/failure counts (CSV) + failure-rate ranking for every log username."""
    # --- Per-employee counts: EMPLOYEE file LEFT JOIN log aggregates ---
    # Every employee keeps a row. An employee with no log rows genuinely made 0 attempts,
    # so the COUNT is 0 (a count of zero events), not an unknown value.
    counts = (log.groupby(["UserName", "LoginSuccess"]).size()
                 .unstack(fill_value=0)
                 .reindex(columns=["Success", "Failure"], fill_value=0)
                 .rename(columns={"Success": "SuccessfulLogins", "Failure": "FailedLogins"})
                 .reset_index())
    emp_logins = emp[["UserName", "FirstName", "LastName"]].merge(counts, on="UserName", how="left")
    emp_logins[["SuccessfulLogins", "FailedLogins"]] = (
        emp_logins[["SuccessfulLogins", "FailedLogins"]].fillna(0).astype(int))
    # Name stays null if either part is missing (none are today) — never an empty-string fake.
    emp_logins["EmployeeName"] = emp_logins["FirstName"] + " " + emp_logins["LastName"]
    emp_logins = (emp_logins[["UserName", "EmployeeName", "SuccessfulLogins", "FailedLogins"]]
                  .sort_values(["SuccessfulLogins", "UserName"], ascending=[False, True]))
    emp_logins.to_csv(BASE_DIR / "employee_logins.csv", index=False)
    n_no_logins = int(((emp_logins.SuccessfulLogins + emp_logins.FailedLogins) == 0).sum())

    # --- Failure rate for every username in the LOG (log only, no join; Admin included) ---
    # Only usernames with >=1 attempt, so the denominator is never 0 and no rate is null.
    rates = counts.copy()
    rates["TotalAttempts"] = rates.SuccessfulLogins + rates.FailedLogins
    rates["FailureRate"] = rates.FailedLogins / rates.TotalAttempts
    rates["IsEmployee"] = rates.UserName.isin(emp.UserName)
    rates = rates.sort_values(["FailureRate", "TotalAttempts"], ascending=[False, False])
    top = rates.head(15)
    overall = (log.LoginSuccess == "Failure").mean()
    median_rate = rates.FailureRate.median()

    # Chart: horizontal bars (long usernames read cleanly), overall rate as a reference line.
    chart_path = CHART_DIR / "top15_failure_rate.png"
    CHART_DIR.mkdir(exist_ok=True)
    plot = top.iloc[::-1]
    colors = ["#C44E52" if not e else "#4C72B0" for e in plot.IsEmployee]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(plot.UserName, plot.FailureRate * 100, color=colors)
    ax.axvline(overall * 100, color="#555", ls="--", lw=1)
    ax.text(overall * 100, len(plot) - 0.4, f"  all-logins rate {overall*100:.2f}%",
            fontsize=8, color="#555", va="bottom")
    for y, (r, n) in enumerate(zip(plot.FailureRate, plot.TotalAttempts)):
        ax.text(r * 100, y, f" {r*100:.2f}%  (n={n:,})", va="center", fontsize=8)
    ax.set_xlabel("Failure rate (% of that username's attempts)")
    ax.set_xlim(0, 100)
    ax.set_title("Top 15 usernames by login failure rate\n(red = not in employee file)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    table = ["| # | UserName | Employee? | Failed | Total | Failure rate |",
             "|---:|---|---|---:|---:|---:|"]
    for i, r in enumerate(top.itertuples(), 1):
        table.append(f"| {i} | {r.UserName} | {'yes' if r.IsEmployee else '**no**'} | "
                     f"{r.FailedLogins:,} | {r.TotalAttempts:,} | {r.FailureRate*100:.2f}% |")
    body = "\n".join([
        f"- **employee_logins.csv:** {len(emp_logins):,} rows (one per employee in employee_data.csv; "
        f"{n_no_logins:,} of them have 0 attempts in the log)",
        f"- **Failure-rate ranking:** {len(rates):,} usernames with at least one attempt "
        f"(median rate {median_rate*100:.2f}%; all-logins rate {overall*100:.2f}%). Top 15:",
        "",
        *table,
        "",
        f"![Top 15 usernames by login failure rate](charts/{chart_path.name})",
    ])
    return "Part 3 — Employee logins and failure rates", body


def part3_post_termination_logins(log, emp):
    """Logins dated 1+ days after the employee's EndDate (log INNER JOIN employees)."""
    m = log.merge(emp, on="UserName", how="inner")
    # Null EndDate = still employed: never compared, never flagged (null is not zero).
    days_after = (m["Date"] - m["EndDate"]).dt.days
    pt = m[m["EndDate"].notna() & (days_after >= 1)].copy()
    pt["EmployeeName"] = pt["FirstName"] + " " + pt["LastName"]
    pt = pt.rename(columns={"Date": "LoginDate"}).sort_values("LogEntry")
    out = pt[["LogEntry", "EmployeeName", "EndDate", "LoginDate", "LoginSuccess"]].copy()
    out["EndDate"] = out["EndDate"].dt.strftime("%Y-%m-%d")
    out["LoginDate"] = out["LoginDate"].dt.strftime("%Y-%m-%d")
    out.to_csv(BASE_DIR / "post_termination_logins.csv", index=False)

    by_emp = (pt.groupby(["UserName", "EmployeeName"])
                .agg(StartDate=("StartDate", "first"), EndDate=("EndDate", "first"),
                     FirstAfter=("LoginDate", "min"), LastAfter=("LoginDate", "max"),
                     Attempts=("LogEntry", "size"),
                     Successes=("LoginSuccess", lambda s: int((s == "Success").sum())))
                .reset_index().sort_values("Attempts", ascending=False))
    fmt = lambda d: "null" if pd.isna(d) else d.strftime("%Y-%m-%d")
    summary = ["| UserName | EmployeeName | StartDate | EndDate | First login after | Last login after | Attempts | Successful |",
               "|---|---|---|---|---|---|---:|---:|"]
    for r in by_emp.itertuples():
        summary.append(f"| {r.UserName} | {r.EmployeeName} | {fmt(r.StartDate)} | {fmt(r.EndDate)} | "
                       f"{fmt(r.FirstAfter)} | {fmt(r.LastAfter)} | {r.Attempts:,} | {r.Successes:,} |")
    first20 = ["| LogEntry | EmployeeName | EndDate | LoginDate | LoginSuccess |", "|---:|---|---|---|---|"]
    first20 += [f"| {r.LogEntry} | {r.EmployeeName} | {r.EndDate} | {r.LoginDate} | {r.LoginSuccess} |"
                for r in out.head(20).itertuples()]
    n_succ = int((out.LoginSuccess == "Success").sum())
    body = "\n".join([
        f"- **Post-termination logins (LoginDate ≥ EndDate + 1 day):** {len(out):,} attempts "
        f"({n_succ:,} successful, {len(out) - n_succ:,} failed) by {len(by_emp)} former employees.",
        "- Full list (sorted by LogEntry): `post_termination_logins.csv`.",
        "",
        "Per-employee summary:",
        "",
        *summary,
        "",
        "First 20 rows by LogEntry:",
        "",
        *first20,
    ])
    return "Part 3 — Post-termination logins", body


def part3_inactive_accounts(log, emp):
    """Not-terminated employees with >=1 login whose last login is 30+ days before TODAY."""
    active = emp[emp["EndDate"].isna()]
    last = log.groupby("UserName")["Date"].max().rename("LastLoginDate").reset_index()
    # INNER join: the question limits this to employees with at least one login in the data.
    a = active.merge(last, on="UserName", how="inner")
    a["TimeToLogin"] = (TODAY - a["LastLoginDate"]).dt.days
    flagged = a[a["TimeToLogin"] >= 30].sort_values("TimeToLogin", ascending=False)
    table = ["| UserName | LastLoginDate | TimeToLogin (days) |", "|---|---|---:|"]
    table += [f"| {r.UserName} | {r.LastLoginDate:%Y-%m-%d} | {r.TimeToLogin} |" for r in flagged.itertuples()]
    never = int((~active["UserName"].isin(log["UserName"])).sum())
    body = "\n".join([
        f"- Not-terminated employees with at least one login: {len(a):,}. "
        f"Last attempt 30+ days before {TODAY:%Y-%m-%d}: **{len(flagged)}**.",
        "",
        *table,
        "",
        f"- Out of scope by the question's wording, reported separately: {never:,} not-terminated "
        f"employees have **no** login in the data at all (their last login is null, not 0 days).",
    ])
    return "Part 3 — Inactive accounts (30+ days, not terminated)", body


def part3_non_employee_logins(log, emp):
    """Log rows whose UserName has no match in the employee file (left anti-join)."""
    ne = log[~log["UserName"].isin(emp["UserName"])]
    succ = int((ne["LoginSuccess"] == "Success").sum())
    fail = int((ne["LoginSuccess"] == "Failure").sum())
    by_user = ne["UserName"].value_counts()
    by_country = ne.loc[ne["LoginSuccess"] == "Failure", "Country"].value_counts()
    table = ["| Country | Failed attempts |", "|---|---:|"]
    table += [f"| {c} | {n:,} |" for c, n in by_country.items()]
    body = "\n".join([
        f"- **Attempts with no matching employee username:** {len(ne):,} "
        f"(usernames: {', '.join(f'{u} ({n:,})' for u, n in by_user.items())})",
        f"- **Succeeded:** {succ:,} · **Failed:** {fail:,}",
        f"- **Failures by country** ({by_country.size} countries):",
        "",
        *table,
    ])
    return "Part 3 — Non-employee logins", body


def part4_missing_log_entries(log, emp):
    """Part 4a: every LogEntry number missing between the first and last ID (log only, no join)."""
    ids = log["LogEntry"].sort_values()
    expected = pd.RangeIndex(ids.min(), ids.max() + 1)
    missing = expected.difference(ids)  # already ascending
    pd.DataFrame({"MissingLogEntry": missing}).to_csv(BASE_DIR / "missing_log_entries.csv", index=False)

    # Describe the gaps (a gap = a run of consecutive missing numbers).
    s = log.sort_values("LogEntry").reset_index(drop=True)
    gap_size = (s["LogEntry"].shift(-1) - s["LogEntry"] - 1)
    gaps = gap_size[gap_size > 0].astype(int)
    sizes = ", ".join(f"{k} missing: {v} gaps" for k, v in gaps.value_counts().sort_index().items())
    body = "\n".join([
        f"- **LogEntry range:** {ids.min():,} to {ids.max():,}, so {len(expected):,} numbers expected; "
        f"{len(ids):,} present ({ids.duplicated().sum()} duplicates).",
        f"- **Total missing LogEntry numbers: {len(missing):,}** in {len(gaps):,} gaps ({sizes}).",
        f"- First missing: {missing.min():,} · Last missing: {missing.max():,}.",
        f"- Full list, sorted ascending: `missing_log_entries.csv` ({len(missing):,} rows).",
    ])
    return "Part 4 — Data integrity: missing LogEntry numbers", body


def part4_deletion_candidate(log, emp):
    """Part 4b: whose login records were deleted? Evidence-based ranking (log + employee LEFT lookup)."""
    s = log.sort_values("LogEntry").reset_index(drop=True)
    gap_size = s["LogEntry"].shift(-1) - s["LogEntry"] - 1
    before = s[gap_size > 0].assign(GapSize=gap_size[gap_size > 0].astype(int))
    per_day = (before.groupby("Date")
                     .agg(Gaps=("GapSize", "size"), Missing=("GapSize", "sum"),
                          FirstGapAfter=("LoginTime", "min"), LastGapAfter=("LoginTime", "max")))
    gap_dates = set(per_day.index)

    # Test 1 — absence: a user whose rows were deleted should have NO surviving rows on gap dates,
    # despite being a regular (active on >= 100 days). Run on all gap dates and on each cluster.
    active_days = log.groupby("UserName")["Date"].apply(set)
    regular = active_days[active_days.apply(len) >= 100]
    def absent_rank(dates):
        return (pd.DataFrame({"ActiveDays": regular.apply(len),
                              "Absent": regular.apply(lambda d: len(dates - d))})
                  .sort_values(["Absent", "ActiveDays"], ascending=[False, False]))
    rank = absent_rank(gap_dates)
    cand = rank.index[0]
    clusters = {"May–June": {d for d in gap_dates if d.month < 7},
                "August": {d for d in gap_dates if d.month >= 7}}
    cluster_lines = []
    for name, ds in clusters.items():
        r = absent_rank(ds)
        cluster_lines.append(f"  - {name} ({len(ds)} dates): {r.index[0]} absent on {r.iloc[0].Absent}; "
                             f"next highest {r.index[1]} on {r.iloc[1].Absent}.")

    # Test 2 — fingerprint: do the gaps look like the candidate's normal day (start time, volume)?
    c = log[log.UserName == cand]
    c_day = c.groupby("Date").agg(n=("LogEntry", "size"), first=("LoginTime", "min"))
    c_first_sorted = sorted(c_day["first"])

    # Test 3 — alternative actor: who was online in the 30 min before each day's first gap, and is
    # that more than their normal presence at that time of day?
    t = pd.to_timedelta(log["LoginTime"])
    start = pd.to_timedelta(per_day["FirstGapAfter"])
    near = pd.Series(0, index=active_days.index)
    for d, t0 in start.items():
        mask = (log.Date == d) & (t <= t0) & (t >= t0 - pd.Timedelta("30min"))
        near[log.loc[mask, "UserName"].unique()] += 1
    noon = (t >= pd.Timedelta("11:20:00")) & (t <= pd.Timedelta("11:55:00"))
    noon_days = log[noon].groupby("UserName")["Date"].nunique()
    alt = near.sort_values(ascending=False).head(3)
    alt_lines = [f"  - {u}: online before the gaps on {n} of {len(gap_dates)} gap dates; online "
                 f"11:20–11:55 on {noon_days.get(u, 0)} of {len(active_days[u])} active days overall "
                 f"({noon_days.get(u, 0) / len(active_days[u]) * 100:.0f}%) — normal for them."
                 for u, n in alt.items()]

    # Employee lookup (LEFT: candidate keeps a row even if not in the employee file; nulls stay null).
    erow = pd.DataFrame({"UserName": [cand]}).merge(emp, on="UserName", how="left").iloc[0]
    name = None if pd.isna(erow.FirstName) else f"{erow.FirstName} {erow.LastName}"
    status = "still employed (EndDate null)" if pd.isna(erow.EndDate) else f"EndDate {erow.EndDate:%Y-%m-%d}"

    # Chart: candidate's surviving daily logins vs missing entries per day.
    chart_path = CHART_DIR / "missing_entries_vs_candidate.png"
    CHART_DIR.mkdir(exist_ok=True)
    days = pd.date_range(log.Date.min(), log.Date.max())
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(days, c_day["n"].reindex(days, fill_value=0), width=1, color="#4C72B0",
           label=f"{cand}: surviving login attempts")
    ax.bar(days, per_day["Missing"].reindex(days, fill_value=0), width=1, color="#C44E52",
           label="Missing LogEntry numbers")
    ax.set_title(f"Missing log entries fill the days {cand} has no records")
    ax.set_ylabel("Count per day")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    days_tbl = ["| Date | Day | Gaps | Missing entries | Gap window (first → last) |",
                "|---|---|---:|---:|---|"]
    days_tbl += [f"| {d:%Y-%m-%d} | {d:%a} | {r.Gaps} | {r.Missing} | {r.FirstGapAfter} → {r.LastGapAfter} |"
                 for d, r in per_day.iterrows()]
    top = [f"| UserName | Active days | Gap dates with no records (of {len(gap_dates)}) |", "|---|---:|---:|"]
    top += [f"| {u} | {r.ActiveDays} | {r.Absent} |" for u, r in rank.head(5).iterrows()]
    body = "\n".join([
        f"- **The gaps fall on only {len(gap_dates)} dates** ({min(gap_dates):%Y-%m-%d} to "
        f"{max(gap_dates):%Y-%m-%d}), always starting around midday:",
        "",
        *days_tbl,
        "",
        f"- **Test 1: absence.** Regular users ({len(regular)} with 100+ active days) ranked by gap dates "
        "with no surviving records:",
        "",
        *top,
        "",
        *cluster_lines,
        f"- **Test 2: fingerprint.** {cand}'s surviving days start {c_first_sorted[0]}–{c_first_sorted[-1]} "
        f"(median {c_first_sorted[len(c_first_sorted) // 2]}); gaps start "
        f"{per_day.FirstGapAfter.min()}–{per_day.FirstGapAfter.max()}. {cand} averages "
        f"{c_day['n'].mean():.2f} attempts per active day (range {c_day['n'].min()}–{c_day['n'].max()}); "
        f"missing entries average {per_day.Missing.mean():.2f} per gap date "
        f"(range {per_day.Missing.min()}–{per_day.Missing.max()}).",
        "- **Test 3: alternative actor.** Users most often online in the 30 minutes before a day's gaps begin:",
        *alt_lines,
        "",
        f"- **Most likely candidate: {cand}** ({name or 'not in employee file'}; {status}). "
        "The deleted records appear to be this user's own logins. Limit: the log shows *whose* records "
        "were removed, not *who* removed them; confirming the actor needs database audit/change logs.",
        "",
        f"![Missing entries vs {cand} daily logins](charts/{chart_path.name})",
    ])
    return "Part 4 — Who most likely deleted the records", body


HOLIDAYS = {
    "Memorial Day": "2022-05-30",
    "Independence Day": "2022-07-04",
    "Labor Day": "2022-09-05",
    "Thanksgiving": "2022-11-24",
}


def part5_holidays(log, emp):
    """Part 5: holiday login volume vs. two baselines (log only, no join)."""
    hol = {pd.Timestamp(d): n for n, d in HOLIDAYS.items()}
    # Every calendar day in the range, so a day with no logins counts as a real 0 attempts.
    days = pd.date_range(log.Date.min(), log.Date.max())
    daily = log.groupby("Date").size().reindex(days, fill_value=0)
    dow = pd.Series(days.day_name(), index=days)
    normal = daily[~daily.index.isin(hol)]          # baselines exclude all four holidays
    normal_dow = dow[normal.index]

    rows = []
    for d, name in hol.items():
        x = log[log.Date == d]
        wd = d.day_name()
        same = normal[normal_dow == wd]             # same weekday, non-holiday = "if we were open"
        sun = normal[normal_dow == "Sunday"]        # quietest normal day = "if we were closed"
        top_user = x.UserName.value_counts()
        tu, tn = (top_user.index[0], int(top_user.iloc[0])) if len(top_user) else (None, None)
        excl = len(x) - (tn or 0)
        rows.append({
            "Holiday": name, "Date": f"{d:%Y-%m-%d}", "DayOfWeek": wd,
            "LoginAttempts": len(x),
            "Successful": int((x.LoginSuccess == "Success").sum()),
            "Failed": int((x.LoginSuccess == "Failure").sum()),
            "UniqueUsers": x.UserName.nunique(),
            "NonUSAttempts": int((x.Country != "United States").sum()),
            "SameWeekdayAvg": round(same.mean(), 2), "SameWeekdayMin": int(same.min()),
            "SameWeekdayN": len(same),
            "PctOfSameWeekdayAvg": round(len(x) / same.mean() * 100, 2),
            "SundayAvg": round(sun.mean(), 2),
            "PctOfSundayAvg": round(len(x) / sun.mean() * 100, 2),
            "TopUser": tu, "TopUserAttempts": tn,
            "TopUserCountries": None if tu is None else
                ", ".join(f"{c} ({n:,})" for c, n in x[x.UserName == tu].Country.value_counts().items()),
            "AttemptsExclTopUser": excl,
            "PctOfSundayAvgExclTopUser": round(excl / sun.mean() * 100, 2),
            "FewerThanExpected": len(x) < same.mean(),
        })
    out = pd.DataFrame(rows)
    out.to_csv(BASE_DIR / "holiday_summary.csv", index=False)

    # Chart: one group per holiday — actual vs. the "open" and "closed" baselines, side by side.
    chart_path = CHART_DIR / "holiday_vs_baseline.png"
    CHART_DIR.mkdir(exist_ok=True)
    series = [("Actual attempts on the holiday", "LoginAttempts", "#C44E52"),
              ("Expected if open: same-weekday avg", "SameWeekdayAvg", "#4C72B0"),
              ("Expected if closed: Sunday avg", "SundayAvg", "#8C8C8C")]
    x = range(len(out))
    w = 0.27
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, (label, col, color) in enumerate(series):
        pos = [p + (i - 1) * w for p in x]
        ax.bar(pos, out[col], w, label=label, color=color)
        for p, v in zip(pos, out[col]):
            ax.text(p, v, f"{v:,.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"{r.Holiday}\n{r.Date} ({r.DayOfWeek[:3]})" for r in out.itertuples()])
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_title("Holiday login attempts vs. expected baselines")
    ax.set_ylim(0, out[[c for _, c, _ in series]].to_numpy().max() * 1.08)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    tbl = ["| Holiday | Date | Day | Attempts | Same-weekday avg | % of it | Sunday avg | % of it | Top user (attempts) |",
           "|---|---|---|---:|---:|---:|---:|---:|---|"]
    tbl += [f"| {r.Holiday} | {r.Date} | {r.DayOfWeek[:3]} | {r.LoginAttempts:,} | {r.SameWeekdayAvg:,.2f} | "
            f"{r.PctOfSameWeekdayAvg:.2f}% | {r.SundayAvg:,.2f} | {r.PctOfSundayAvg:.2f}% | "
            f"{r.TopUser} ({r.TopUserAttempts:,}) |" for r in out.itertuples()]
    spike = out[out.PctOfSundayAvg > 100]
    notes = [f"- **{r.Holiday} anomaly:** {r.LoginAttempts:,} attempts ({r.Failed:,} failed, "
             f"{r.NonUSAttempts:,} from outside the US). {r.TopUser} alone made {r.TopUserAttempts:,} "
             f"[{r.TopUserCountries}]. Excluding {r.TopUser}: {r.AttemptsExclTopUser:,} attempts "
             f"({r.PctOfSundayAvgExclTopUser:.2f}% of a normal Sunday)." for r in spike.itertuples()]
    for r in spike.itertuples():
        b = log[(log.Date == pd.Timestamp(r.Date)) & (log.UserName == r.TopUser)].sort_values("LogEntry")
        foreign = b[b.Country != "United States"]
        ok = b[b.LoginSuccess == "Success"]
        notes.append(f"  - {r.TopUser}'s burst: {len(foreign):,} non-US attempts from {foreign.IPAddress.nunique()} "
                     f"IP addresses between {foreign.LoginTime.min()} and {foreign.LoginTime.max()}, "
                     f"{int((foreign.LoginSuccess == 'Success').sum())} successful. "
                     + (f"Successful login(s) that day: " + "; ".join(
                         f"LogEntry {o.LogEntry} at {o.LoginTime} from {o.Country} ({o.IPAddress})"
                         for o in ok.itertuples()) + "." if len(ok) else "No successful login that day."))
    body = "\n".join([
        "- **Expectation:** the company is closed, so each holiday should be far below a normal day of the "
        "same weekday (the \"open\" baseline) and roughly at or below a normal Sunday, the quietest "
        "day of the week (the \"closed\" baseline). Both baselines exclude all four holidays.",
        "",
        *tbl,
        "",
        *notes,
        "- Full comparison: `holiday_summary.csv`.",
        "",
        f"![Holiday login attempts vs. expected baselines](charts/{chart_path.name})",
    ])
    return "Part 5 — Holidays", body


# Part 6 thresholds (judgment calls, stated in FACTS.md).
MAX_DRIVE_MPH = 70          # sustained highway speed; straight-line miles understate road miles, so lenient
FLIGHT_MPH = 500            # commercial cruise speed
FLIGHT_OVERHEAD_HRS = 3     # getting to/through/from airports


def haversine_miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in miles between two lat/long points (arrays OK)."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 3958.8 * np.arcsin(np.sqrt(a))


def part6_travel_distance(log, emp):
    """Part 6: distance vs. time between each username's consecutive U.S. logins (log; LEFT lookup for names)."""
    us = log[log["Country"] == "United States"].copy()
    us["LoginDateTime"] = us["Date"] + pd.to_timedelta(us["LoginTime"])
    us = us.sort_values(["UserName", "LoginDateTime", "LogEntry"])
    g = us.groupby("UserName")
    cols = ["LogEntry", "LoginDateTime", "LoginSuccess", "IPAddress", "Latitude", "Longitude", "State"]
    for c in cols:
        us["Prev" + c] = g[c].shift()
    # First U.S. login per user has no predecessor -> no pair (left null, not treated as 0 miles).
    p = us[us["PrevLogEntry"].notna()].copy()
    p["PrevLogEntry"] = p["PrevLogEntry"].astype(int)
    p["Miles"] = haversine_miles(p.PrevLatitude, p.PrevLongitude, p.Latitude, p.Longitude)
    p["Hours"] = (p.LoginDateTime - p.PrevLoginDateTime).dt.total_seconds() / 3600
    # Speed is undefined (null) when no time passed; never divide by 0 or call it 0 mph.
    p["ImpliedMPH"] = p.Miles / p.Hours.where(p.Hours > 0)
    p["SameDay"] = p.LoginDateTime.dt.date == p.PrevLoginDateTime.dt.date
    p["MinHoursByAir"] = p.Miles / FLIGHT_MPH + FLIGHT_OVERHEAD_HRS
    p["PossibleByAir"] = p.Hours >= p.MinHoursByAir

    moved = p[p.Miles > 0]
    flag = moved[(moved.ImpliedMPH > MAX_DRIVE_MPH) | ((moved.Hours <= 0) & (moved.Miles > 0))].copy()
    flag_idx = flag.index
    flag["Reason"] = np.where(
        ~flag.PossibleByAir,
        "Faster than driving AND faster than a commercial flight incl. airport time",
        "Faster than driving; only possible by flying")
    flag = flag.merge(emp[["UserName", "FirstName", "LastName"]], on="UserName", how="left")
    flag["EmployeeName"] = flag.FirstName + " " + flag.LastName   # stays null if not an employee
    out = flag[["UserName", "EmployeeName",
                "PrevLogEntry", "PrevLoginDateTime", "PrevLoginSuccess", "PrevState", "PrevIPAddress",
                "PrevLatitude", "PrevLongitude",
                "LogEntry", "LoginDateTime", "LoginSuccess", "State", "IPAddress", "Latitude", "Longitude",
                "Miles", "Hours", "ImpliedMPH", "MinHoursByAir", "PossibleByAir", "SameDay", "Reason"]
               ].sort_values(["UserName", "LogEntry"])
    out = out.round({"Miles": 2, "Hours": 2, "ImpliedMPH": 2, "MinHoursByAir": 2})
    out.to_csv(BASE_DIR / "distance_flags.csv", index=False)

    # Chart: every pair that moved — time between logins vs. distance, with the two travel limits.
    chart_path = CHART_DIR / "distance_vs_time.png"
    CHART_DIR.mkdir(exist_ok=True)
    # Plot pairs that moved >= 1 mile; sub-mile "moves" are coordinate rounding noise and squash the axis.
    pts = moved[(moved.Hours > 0) & (moved.Miles >= 1)]
    is_flag = pts.index.isin(flag_idx)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(pts.Hours[~is_flag], pts.Miles[~is_flag], s=4, alpha=0.25, color="#8C8C8C",
               label=f"Not flagged ({(~is_flag).sum():,} pairs moving 1+ mile)", rasterized=True)
    ax.scatter(pts.Hours[is_flag], pts.Miles[is_flag], s=22, color="#C44E52",
               label=f"Flagged: > {MAX_DRIVE_MPH} mph ({is_flag.sum():,} pairs)")
    hrs = np.logspace(np.log10(pts.Hours.min()), np.log10(pts.Hours.max()), 200)
    ax.plot(hrs, MAX_DRIVE_MPH * hrs, color="#4C72B0", lw=1.5,
            label=f"Driving limit ({MAX_DRIVE_MPH} mph)")
    fh = hrs[hrs > FLIGHT_OVERHEAD_HRS]
    ax.plot(fh, FLIGHT_MPH * (fh - FLIGHT_OVERHEAD_HRS), color="#4C72B0", lw=1.5, ls="--",
            label=f"Flight limit ({FLIGHT_MPH} mph + {FLIGHT_OVERHEAD_HRS} h airport time)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(pts.Hours.min() * 0.8, pts.Hours.max() * 1.2)
    ax.set_ylim(0.8, pts.Miles.max() * 3)
    ax.set_xlabel("Hours between consecutive U.S. logins (log scale)")
    ax.set_ylabel("Straight-line miles between them (log scale)")
    ax.set_title("Distance vs. time between each user's consecutive U.S. logins\n"
                 "(above the solid line = faster than driving; above the dashed line = faster than flying)")
    ax.legend(frameon=True, framealpha=0.9, fontsize=8, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    # Context: how fast does everyone else move? (so the threshold is visibly not cherry-picked)
    long_moves = moved[moved.Miles > 300]
    others = moved[~moved.UserName.isin(out.UserName.unique())]
    by_user = (out.groupby(["UserName", "EmployeeName"], dropna=False)
                  .agg(Pairs=("LogEntry", "size"), MaxMPH=("ImpliedMPH", "max"),
                       MinHours=("Hours", "min"), SameDay=("SameDay", "sum"),
                       ImpossibleByAir=("PossibleByAir", lambda s: int((~s).sum())))
                  .reset_index())
    user_tbl = ["| UserName | EmployeeName | Flagged pairs | Max mph | Shortest gap (h) | Same-day | Impossible even by air |",
                "|---|---|---:|---:|---:|---:|---:|"]
    user_tbl += [f"| {r.UserName} | {r.EmployeeName} | {r.Pairs} | {r.MaxMPH:,.2f} | {r.MinHours:.2f} | "
                 f"{r.SameDay} | {r.ImpossibleByAir} |" for r in by_user.itertuples()]
    states = []
    for u in out.UserName.unique():
        uu = us[us.UserName == u]
        sw = int((p[p.UserName == u].State != p[p.UserName == u].PrevState).sum())
        multi = int((uu.groupby("Date").State.nunique() > 1).sum())
        states.append(f"  - {u}: U.S. logins by state {uu.State.value_counts().to_dict()}; switches state "
                      f"{sw} times across {uu.Date.nunique()} active days; days with logins from 2+ states: {multi}.")
    body = "\n".join([
        "- **Expectation:** a person can't be faster than travel allows. Driving tops out around "
        f"**{MAX_DRIVE_MPH} mph** (lenient, since straight-line miles understate road miles). Anything faster "
        f"requires a flight, which needs at least miles ÷ {FLIGHT_MPH} mph + {FLIGHT_OVERHEAD_HRS} h of airport time. "
        f"**A pair is flagged if its implied speed exceeds {MAX_DRIVE_MPH} mph** (or it moved in zero time); "
        "the CSV also says whether even a flight could explain it.",
        f"- **Pairs examined:** {len(p):,} consecutive U.S. login pairs across {p.UserName.nunique()} usernames; "
        f"{len(moved):,} involve any change in location; {len(long_moves):,} are 300+ miles.",
        f"- **Fastest pair among non-flagged users:** {others.ImpliedMPH.max():,.2f} mph.",
        f"- **Flagged pairs: {len(out):,}** · **on the same day: {int(out.SameDay.sum())}** · "
        f"impossible even by air: {int((~out.PossibleByAir).sum())}.",
        "",
        *user_tbl,
        "",
        *states,
        "- Caveat: LoginTime has no time zone. If times are local, cross-time-zone gaps shift by up to the zone "
        "difference.",
        "- Full list: `distance_flags.csv`.",
        "",
        f"![Distance vs. time between consecutive U.S. logins](charts/{chart_path.name})",
    ])
    return "Part 6 — Travel distance between consecutive U.S. logins", body


def write_facts(sections):
    """Rebuild FACTS.md from scratch on every run."""
    lines = [f"# FACTS — ACC {COURSE}, {NETID}", "",
             "_Generated by bot.py on every run. Do not hand-edit._", ""]
    for title, body in sections:
        lines += [f"## {title}", "", body, ""]
    FACTS_PATH.write_text("\n".join(lines))


def main():
    log, emp = load_data()
    sections = []
    sections.append(part2_login_overview(log, emp))
    sections.append(part3_employee_logins_and_failure_rates(log, emp))
    sections.append(part3_post_termination_logins(log, emp))
    sections.append(part3_inactive_accounts(log, emp))
    sections.append(part3_non_employee_logins(log, emp))
    sections.append(part4_missing_log_entries(log, emp))
    sections.append(part4_deletion_candidate(log, emp))
    sections.append(part5_holidays(log, emp))
    sections.append(part6_travel_distance(log, emp))
    write_facts(sections)


if __name__ == "__main__":
    main()
