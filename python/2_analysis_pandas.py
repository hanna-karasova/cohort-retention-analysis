"""
Task 2 (verification): the SQL analysis repeated in pandas

Usage:
    python 2_analysis_pandas.py employees_cleaned.csv

Input is the file produced by 1_clean_employees.py. Results are printed and saved
to analysis_pandas_results.xlsx (one sheet per query).

The script repeats the 8 SQL queries from Task 2 in pandas to compare the two
tools, and adds three calculations that are not in the SQL:
  9.  scenario with / without outliers (salary above the IQR fence set aside)
  10. relationship between tenure and salary (correlation and trend slope)
  11. company-wide gender pay gap, with and without outliers

Definitions are the same as in SQL:
- "active" means employment_status == "Active"
- blank (invalid) salaries are excluded from AVG / SUM / MIN / MAX,
  but the employee still counts in headcount
- tenure is measured as of 2026-10-30, the same date as in the cleaning script
  and the dashboard
"""
import sys
import datetime as dt
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "employees_cleaned.csv"
AS_OF = pd.Timestamp(dt.date(2026, 10, 30))
OUT = "analysis_pandas_results.xlsx"

df = pd.read_csv(SRC, parse_dates=["hire_date"])
active = df[df.employment_status == "Active"].copy()
results = {}                                # sheet name -> result table


def show(key, title, table):
    """print a result and keep it for the Excel export"""
    print(f"\n=== {title} ===")
    print(table.to_string(index=False))
    results[key] = table


# ---------------------------------------------------------------- 1. active employees
q1 = (active[["employee_id", "full_name", "department_name", "job_title",
              "salary", "city", "hire_date"]]
      .sort_values(["department_name", "salary"], ascending=[True, False]))
show("q1_active", f"1. Active employees ({len(q1)} rows, first 10 shown)", q1.head(10))
results["q1_active"] = q1                    # the Excel file keeps the full list

# ---------------------------------------------------------------- 2. department statistics
q2 = (active.groupby("department_name")
      .agg(active_headcount=("employee_id", "size"),   # size also counts rows with a blank salary
           avg_salary=("salary", "mean"),
           min_salary=("salary", "min"),
           max_salary=("salary", "max"),
           fop=("salary", "sum"))
      .round({"avg_salary": 0})
      .sort_values("fop", ascending=False)
      .reset_index())
show("q2_departments", "2. Headcount, salary statistics and payroll (FOP) by department", q2)

# ---------------------------------------------------------------- 3. payroll by city + share
q3 = (active.groupby("city")
      .agg(active_headcount=("employee_id", "size"),
           fop=("salary", "sum"),
           avg_salary=("salary", "mean"))
      .sort_values("fop", ascending=False)
      .reset_index())
q3["avg_salary"] = q3.avg_salary.round(0)
q3["fop_share_pct"] = (100 * q3.fop / q3.fop.sum()).round(1)   # same idea as SUM(...) OVER ()
show("q3_cities", "3. Payroll and average salary by city", q3)

# ---------------------------------------------------------------- 4. below the average for the job title
# transform("mean") puts the job-title average on every row, like AVG() OVER (PARTITION BY ...)
a = active.dropna(subset=["salary"]).copy()
a["avg_title_salary"] = a.groupby("job_title").salary.transform("mean")
q4 = a[a.salary < a.avg_title_salary].copy()
q4["diff"] = q4.salary - q4.avg_title_salary
q4["diff_pct"] = (100 * q4["diff"] / q4.avg_title_salary).round(1)
q4[["avg_title_salary", "diff"]] = q4[["avg_title_salary", "diff"]].round(0)
q4 = (q4[["employee_id", "full_name", "department_name", "job_title",
          "salary", "avg_title_salary", "diff", "diff_pct"]]
      .sort_values("diff_pct"))
show("q4_below_title_avg", f"4. Salary below the job-title average ({len(q4)} rows, first 10 shown)", q4.head(10))
results["q4_below_title_avg"] = q4

# ---------------------------------------------------------------- 5. gender pay gap by department
mf = active[active.gender.isin(["Male", "Female"])]
counts = mf.pivot_table(index="department_name", columns="gender",
                        values="employee_id", aggfunc="size")
means = mf.pivot_table(index="department_name", columns="gender",
                       values="salary", aggfunc="mean")
q5 = pd.DataFrame({
    "n_male": counts["Male"], "n_female": counts["Female"],
    "avg_salary_male": means["Male"].round(0), "avg_salary_female": means["Female"].round(0),
    "gap_pct": (100 * (means["Male"] - means["Female"]) / means["Male"]).round(1),
}).sort_values("gap_pct", ascending=False).reset_index()
show("q5_gender_gap", "5. Gender pay gap by department (positive = men earn more)", q5)

# ---------------------------------------------------------------- 6. hiring by quarter
h = df.dropna(subset=["hire_date"])
q6 = (h.groupby(h.hire_date.dt.to_period("Q").astype(str).str.replace("Q", "-Q"))
      .size().rename("hires").reset_index()
      .rename(columns={"hire_date": "hire_quarter"}))
show("q6_hires_quarter", f"6. Hiring by quarter ({len(q6)} quarters, first 8 shown)", q6.head(8))
results["q6_hires_quarter"] = q6

# ---------------------------------------------------------------- 7. top-3 job titles by payroll
q7 = (active.groupby("job_title")
      .agg(active_headcount=("employee_id", "size"),
           fop=("salary", "sum"), avg_salary=("salary", "mean"))
      .nlargest(3, "fop").round({"avg_salary": 0}).reset_index())
show("q7_top3_titles", "7. Top-3 job titles by total payroll", q7)

# ---------------------------------------------------------------- 8. salary outliers (IQR)
# quantile() interpolates the same way as Excel QUARTILE.INC
v = df.salary.dropna()
q_1, q_3 = v.quantile([0.25, 0.75])
iqr = q_3 - q_1
upper, extreme, lower = q_3 + 1.5 * iqr, q_3 + 3 * iqr, q_1 - 1.5 * iqr
q8 = df[(df.salary > upper) | (df.salary < lower)][
    ["employee_id", "full_name", "job_title", "employment_status", "salary"]].copy()
q8["outlier_type"] = q8.salary.map(lambda s: "extreme high" if s > extreme else "high")
q8 = q8.sort_values("salary", ascending=False)
print(f"\nIQR: Q1={q_1:,.0f}  Q3={q_3:,.0f}  IQR={iqr:,.0f}  "
      f"upper fence={upper:,.0f}  extreme={extreme:,.0f}  lower fence={lower:,.0f}")
show("q8_outliers", "8. Salary outliers (IQR rule)", q8)

# ================================================================ EXTRA CALCULATIONS
# ---------------------------------------------------------------- 9. with / without outliers
no_out = active[~(active.salary > upper)]          # blank salaries stay in, as in SQL


def scenario(d):
    s = d.salary
    return {"fop": s.sum(), "avg_salary": round(s.mean()), "median_salary": s.median(),
            "avg_salary_IT": round(d[d.department_name == "IT"].salary.mean()),
            "avg_salary_Odesa": round(d[d.city == "Odesa"].salary.mean())}


q9 = pd.DataFrame({"with_outliers": scenario(active), "without_outliers": scenario(no_out)})
q9["change_pct"] = (100 * (q9.without_outliers / q9.with_outliers - 1)).round(1)
q9 = q9.reset_index().rename(columns={"index": "metric"})
show("q9_outlier_scenario", f"9. Active employees with and without outliers (salary above {upper:,.0f} set aside)", q9)

# ---------------------------------------------------------------- 10. tenure vs salary
t = active.dropna(subset=["salary", "hire_date"]).copy()
t["tenure_years"] = (AS_OF - t.hire_date).dt.days / 365.25


def tenure_link(d):
    r = d.tenure_years.corr(d.salary)                              # Pearson correlation
    slope = d.tenure_years.cov(d.salary) / d.tenure_years.var()    # trend-line slope, UAH per year
    return {"employees": len(d), "correlation_r": round(r, 3), "slope_uah_per_year": round(slope)}


q10 = pd.DataFrame([{"scenario": "with outliers", **tenure_link(t)},
                    {"scenario": "without outliers", **tenure_link(t[t.salary <= upper])}])
print(f"\nAverage tenure of active employees: {((AS_OF - active.hire_date).dt.days / 365.25).mean():.1f} years")
show("q10_tenure_salary", "10. Tenure vs salary (active employees)", q10)

# ---------------------------------------------------------------- 11. company-wide gender gap
def company_gap(d):
    m = d[d.gender == "Male"].salary.mean()
    f = d[d.gender == "Female"].salary.mean()
    return {"avg_male": round(m), "avg_female": round(f), "gap_pct": round(100 * (m - f) / m, 1)}


q11 = pd.DataFrame([{"scenario": "with outliers", **company_gap(active)},
                    {"scenario": "without outliers", **company_gap(no_out)}])
show("q11_company_gender_gap", "11. Company-wide gender pay gap (active employees)", q11)

# ---------------------------------------------------------------- save
with pd.ExcelWriter(OUT) as xw:
    for name, table in results.items():
        table.to_excel(xw, sheet_name=name[:31], index=False)
print(f"\nDone: {len(results)} tables -> {OUT}")
