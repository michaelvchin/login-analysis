COURSE = 625
NETID = "nawatson"

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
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
    write_facts(sections)


if __name__ == "__main__":
    main()
