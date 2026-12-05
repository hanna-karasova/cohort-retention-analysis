# HR Compensation Analysis: from Raw Data to Recommendations

> An end-to-end analysis of employee pay data for an HR Director: **business understanding → data collection → cleaning → EDA → analysis (SQL) → statistical modelling → Power BI dashboard → reporting and recommendations.**
> Junior Data Analyst technical assignment (GoIT).

**Tools:** Google Sheets (formulas) · SQL (SQLite, DBeaver) · Power BI + DAX · Python (pandas, used for cross-checking)

[![LinkedIn post](https://img.shields.io/badge/LinkedIn-carousel%20post-0A66C2?logo=linkedin)](https://lnkd.in/p/e25FMTFv)

![HR Compensation Dashboard](dashboard/screenshots/dashboard_overview.png)

> **Note:** This is an educational project. The dataset is synthetic, provided by GoIT for a training assignment; all names and figures are fictional. Publishing the work on GitHub and LinkedIn is permitted by GoIT.

## 📑 Contents

- [Key results](#-key-results)
- [The analytics process at a glance](#-the-analytics-process-at-a-glance)
- [Business context](#-business-context)
- [Summary for the HR Director](#-summary-for-the-hr-director)
- [How each stage was done](#-how-each-stage-was-done)
- [Limitations & Next Steps](#-limitations--next-steps)
- [Repository structure](#-repository-structure) · [How to reproduce](#-how-to-reproduce) · [Links](#-links)
- [Tools Used](#-tools-used) · [Author](#-author)

---

## 📊 Key results

| Metric (active employees) | Default view | Without the 6 outliers |
|---|---|---|
| Active employees | 156 | 146 (also excludes 4 with no valid salary) |
| Payroll (FOP) | 7,840,000 UAH | 6,919,000 UAH (−12%) |
| Average salary | 51,579 UAH | 47,390 UAH (−8%) |
| Median salary | 45,000 UAH | 44,000 UAH |
| Average tenure | 5.3 years | 5.3 years |

Tenure and pay are unrelated (r ≈ −0.05), the gender gap flips direction by department, and six salaries above 87,000 UAH change payroll by 12%. Details in the [summary](#-summary-for-the-hr-director).

---

## 🧭 The analytics process at a glance

| Stage | What I did | Main tool | Where to look |
|---|---|---|---|
| **1. Business understanding** | Turned an open brief ("analyse the data") into concrete questions an HR Director would ask | n/a | [Business context](#-business-context) |
| **2. Data collection** | Received a raw export of 200 employee records and a reference table of accepted spellings | Google Sheets | `data/raw/` |
| **3. Data cleaning** | Standardised text fields, parsed salaries and five date formats, reconciled IDs and departments, flagged questionable records. Every change is logged | **Spreadsheet formulas** (checked with Python) | `docs/HR_Compensation_Analysis.xlsx` (`cleaned_formulas`, `cleaning_log`), `data/cleaned/` |
| **4. Exploratory analysis (EDA)** | Profiled rows, types, blanks and distinct values; compared mean with median; looked at salary distribution and outliers | Google Sheets, SQL | `data_profile` sheet, `sql/` |
| **5. Data analysis** | Eight SQL queries: active staff, payroll by department and city, below-average pay by title, gender pay gap, hiring trend, top job titles, outliers | **SQL** (checked with pandas) | `sql/task2_queries.sql` |
| **6. Statistical modelling** | IQR outlier rule, with / without outlier scenarios, correlation and least-squares trend of salary vs tenure | SQL, DAX | [Modelling](#-6-statistical-modelling) |
| **7. Visualisation** | Interactive HR dashboard: 6 KPIs, 6 charts, 4 filters and an outlier toggle | **Power BI** | `dashboard/` |
| **8. Reporting** | Written summary for the HR Director, plus a LinkedIn carousel | Google Sheets, PDF | [Summary](#-summary-for-the-hr-director), `docs/linkedin_carousel.pdf` |
| **9. Recommendations** | Three prioritised next steps for the HR team | n/a | [Recommendations](#-recommendations--next-steps) |

Predictive machine-learning models were outside the scope of this assignment, which asked for a descriptive analysis.

---

## 🎯 Business context

The assignment did not state a business problem. It asked to clean the data, answer eight SQL questions and build a dashboard. I therefore framed the work around the questions an **HR Director** would want answered from a pay dataset:

1. How large is the workforce and the payroll, and where is the payroll concentrated?
2. Who is paid below the norm for their role?
3. Is pay linked to tenure, or to job title?
4. Is there a gender pay gap?
5. **Can these numbers be trusted?** This question turned out to matter most, because a handful of values and a lot of messy entries can change the answers.

---

## 📝 Summary for the HR Director

Basis: 199 records after removing 1 exact duplicate; figures are for **active** employees unless stated; salaries in UAH (assumed). Dashboard KPIs: 156 active employees, payroll (FOP) 7,840,000 UAH, average salary 51,579, median 45,000, average tenure 5.3 years.

### Key findings

1. **Workforce and payroll.** 156 of 199 records are active (78%); 31 are terminated and 12 on leave. The average salary (51,579) is well above the median (45,000), so a few high salaries pull the mean up.

2. **A few extreme values drive the headline numbers.** With the IQR rule the upper fence is 87,000 UAH. Six salaries sit above it, and two are extreme: 300,000 (Data Analyst, IT) and 250,000 (Recruiter, HR). Calculating both scenarios, with and without outliers:
   - Payroll: 7.84M → 6.92M UAH (−12%)
   - Average salary: 51,579 → 47,390 UAH (−8%); median 45,000 → 44,000
   - Average salary in IT: 71,393 → 60,240 UAH (−16%); IT stays the largest payroll (1.51M, about 22%)
   - Odesa goes from the highest-paid city (64,440) to the middle of the list (50,864, third of six)

3. **Pay is not tied to tenure.** Correlation between tenure and salary is about −0.05 and the trend line is flat (−516 UAH per year with all data, −241 without outliers). Pay follows the role instead: among active staff the median is about 30,000 for Customer Support and Payroll Specialists versus 74,000–79,000 for Software Engineers and Finance Managers.

4. **The gender gap is small overall and unstable by department.** With all data, average pay is almost identical (women 51,420 vs men 51,439); without outliers men earn about 5% more (47,893 vs 45,479). By department the picture flips:
   - With all data, women in HR earn about 47% less than men, while women in IT earn about 58% more than men.
   - Without outliers, the gaps shrink to 14.5% (HR, women earn less) and 8% (IT, women earn more).

   With only 3–11 people per group, one salary can flip the conclusion, so these numbers are not evidence of unequal pay.

5. **Location and department differences are largely role mix.** Odesa has the highest average (64,440) and payroll share (20.5%) but drops to 50,864 without outliers; Dnipro (42,103) and Lviv (43,913) are the lowest. Marketing (37,667) and Operations (41,000) are the lowest-paid departments. 77 active employees earn below their job-title average, partly because outliers raise those averages.

### What this may mean for the company

Compensation looks driven by job title rather than seniority, so long-serving employees in lower-paid roles may have no clear pay progression. That is a possible retention risk, and 31 records are already terminated. Headline payroll and department comparisons are not reliable until the extreme salaries are verified, and gender or city differences cannot yet be treated as evidence of unequal pay.

### Limitations and data quality

- **Small sample:** 199 records and 3–11 people per gender per department; averages move a lot when one person is added or removed.
- **Outliers unverified:** 6 salaries above 87,000 (2 extreme) and 6 invalid (blank, zero or negative) salaries are not confirmed as errors or real. Invalid values were left empty, not estimated.
- **Ambiguous dates:** 37 slash-format hire dates (for example 01/06/2022) could be day/month or month/day. Day/month was assumed, which affects tenure and the hiring trend. 3 dates were invalid and left empty.
- **Missing or invalid fields:** 27 blank genders (set to "Not specified"), 18 blank performance scores, and 43 scores of 0 or 6 outside an assumed 1–5 scale (kept and flagged). Performance was not used in the conclusions.
- **IDs and departments:** E1010 is used by 3 people, 1 ID is invalid and 2 are missing; 3 rows had conflicting department id and name, resolved by job title (an assumption). The data is a current snapshot, so there are no attrition rates or pay trends over time.
- **Other assumptions:** currency is UAH; tenure is measured to 30 Oct 2026; "Tech" = IT and "Legl" = Legal; inactive = Terminated.

### Additional data that would help

Job level or grade and salary bands; employment type and FTE; bonuses and total compensation; salary history and date of last raise; termination date and reason (for attrition); a documented performance scale and review history; manager and team; market salary benchmarks by role and city; education and prior experience.

### ✅ Recommendations / next steps

1. **Verify the data first.** Confirm with payroll the 6 salaries above 87,000 (especially E1173 and E1095), the 6 invalid salaries, the duplicate and missing IDs and the 37 ambiguous hire dates, then re-run the analysis. A quick win, about a week.
2. **Run a pay-equity and pay-band review by role.** Compare pay within the same job title and grade, not across departments, with a statistical check that controls for title, tenure and city once the sample and grades are available. Review the employees paid well below their title average.
3. **Fix data entry at the source.** Use dropdowns for department, city, gender and status, a single ISO date format, unique employee IDs and numeric-only salary fields in the HR system, so these cleaning steps are not needed again.

The same summary is in the `Summary` sheet of [`docs/HR_Compensation_Analysis.xlsx`](docs/HR_Compensation_Analysis.xlsx).

---

## 🗂️ How each stage was done

### 🧹 3. Data cleaning: formulas first, Python as a check

Raw data: 200 rows × 11 columns; the original sheet was left untouched.

**Primary method: spreadsheet formulas.** The sheet `cleaned_formulas` rebuilds the whole clean table with formulas that read `employees_raw` directly: `TRIM`, `LOWER` and `VLOOKUP` against a `mapping` sheet of accepted spellings, plus parsing logic for salaries and dates. The `formula_guide` sheet explains every column and its formula, and `params` holds the as-of date, the IQR fences and reconciliation checks.

**Verification: Python.** To be sure nothing was missed, I re-implemented the same rules in pandas ([`python/1_clean_employees.py`](python/1_clean_employees.py)) and compared the results. They match.

What the cleaning covers:
- Standardised `department_name`, `city`, `gender` and `employment_status` using the reference tables (for example 40 spellings of 8 departments).
- Converted `salary` to numbers (`"76 000 грн"`, `"48,000"`, `"UAH 44000"` → `76000`) and `hire_date` from five formats to `yyyy-mm-dd`.
- Reconciled `department_id` against `department_name`; validated `employee_id` (`E` + 4 digits, unique).
- Removed 1 exact duplicate (200 → **199 rows**). ID conflicts were **flagged, not deleted**.
- Flagged salary outliers and added `needs_review`, `issue_flags`, `review_notes` and `review_priority`.

| | |
|---|---|
| Records flagged for review | **111** (24 High, 34 Medium, 53 Low priority) |
| Logged cell-level changes | 993 (see [`data/cleaned/cleaning_log.csv`](data/cleaned/cleaning_log.csv)) |
| Ambiguous `dd/mm` vs `mm/dd` dates | 37 (read as `dd/mm`, marked in `hire_date_ambiguous`) |
| Invalid salaries (blank / zero / negative) | 6, left empty rather than guessed |

Questionable records are flagged with a review priority instead of being deleted.

### 🔎 4. Exploratory analysis

Before any calculation I profiled the raw data (rows, columns, types, blanks, distinct values; sheet `data_profile`) and then looked at the cleaned data: mean vs median, the salary distribution, outliers, and salary against tenure. The gap between the average (51,579) and the median (45,000) was the first sign that a few values were distorting the picture.

### 🗃️ 5. SQL analysis (SQLite)

Eight commented queries are in [`sql/task2_queries.sql`](sql/task2_queries.sql); results are in [`sql/results/`](sql/results/). A ready database is in [`sql/hr_compensation.db`](sql/hr_compensation.db) (table `employees`).

| # | Query | Technique |
|---|---|---|
| 1 | Active employees list | filtering, sorting |
| 2 | Headcount, avg/min/max salary, payroll per department | `GROUP BY`, aggregates |
| 3 | Payroll and average salary per city + share of total | window function `SUM(SUM()) OVER ()` |
| 4 | Employees paid below their job-title average | CTE + join |
| 5 | Gender pay gap per department | conditional aggregation |
| 6 | Hiring dynamics by quarter | date functions |
| 7 | Top-3 job titles by payroll | `ORDER BY … LIMIT` |
| 8 | Salary outliers (IQR rule) | CTEs, interpolated quartiles (same as Excel `QUARTILE.INC`) |

**Outlier criterion:** Tukey's rule. A salary is an outlier if it is above `Q3 + 1.5 × IQR` (here Q1 = 37,000, Q3 = 57,000, so the upper fence is **87,000**) or below `Q1 − 1.5 × IQR`; "extreme" means beyond `3 × IQR`.

**Verification: pandas.** The same eight queries were repeated in pandas ([`python/2_analysis_pandas.py`](python/2_analysis_pandas.py)) and the numbers agree. Output: [`python/analysis_pandas_results.xlsx`](python/analysis_pandas_results.xlsx).

### 📈 6. Statistical modelling

- **Outlier detection:** Tukey's IQR rule (above).
- **Scenario analysis:** every key metric calculated with and without the six salaries above the fence, to show how sensitive the conclusions are.
- **Tenure vs salary:** Pearson correlation (r ≈ −0.05) and a least-squares trend line, built as a DAX measure (`Trend Slope`) and cross-checked in pandas.

| Salary vs tenure, with outliers | Salary vs tenure, without outliers |
|---|---|
| ![with](dashboard/screenshots/salary_vs_tenure_with_outliers.png) | ![without](dashboard/screenshots/salary_vs_tenure_without_outliers.png) |

### 📊 7. Power BI dashboard

File: [`dashboard/HR_Dashboard.pbix`](dashboard/HR_Dashboard.pbix) (open with Power BI Desktop).

- **6 KPIs:** active employees, average salary, median salary, payroll (FOP), average tenure, gender pay gap (median).
- **Charts:** payroll by department, average salary by city, average salary by department (against the company average), top-3 job titles by payroll, salary vs tenure (scatter with trend line), median salary by job title.
- **Filters:** department, city, gender, job title, plus a salary-outlier toggle (*No valid salary*, *Outlier (> 87,000)*, *Within IQR range*).

**Two views of the same dashboard.** The default view keeps all valid salaries, including the six above 87,000, which are flagged on the page as pending verification (the two extreme values of 300,000 and 250,000 are cut off in the scatter chart only so the axis stays readable). Ticking *Within IQR range* removes all six outliers and the 4 active employees with no valid salary, and every KPI and chart updates: 156 → 146 employees, payroll 7.84M → 6.92M, average salary 51,579 → 47,390, median 45,000 → 44,000.

| Default view (all valid salaries) | Filtered: *Within IQR range* |
|---|---|
| ![default](dashboard/screenshots/dashboard_overview.png) | ![filtered](dashboard/screenshots/dashboard_within_iqr_range.png) |

### 🧮 Data model & DAX

One table, `employees` (199 rows), loaded from the cleaned CSV (the 11 base columns; review flags are in the full file in `data/cleaned/`). Two calculated columns and twelve measures; every KPI is limited to **active** employees. Full code: [`dashboard/dax_measures.dax`](dashboard/dax_measures.dax).

| Name | Type | What it does |
|---|---|---|
| `Tenure (yrs)` | Column | Years from `hire_date` to 30 Oct 2026 (days / 365.25) |
| `Salary group` | Column | `No valid salary` / `Outlier (> 87,000)` / `Within IQR range`; drives the outlier toggle |
| `Active Employees` | Measure | `COUNTROWS` where status = Active |
| `Avg Salary`, `Median Salary` | Measure | Average / median salary of active staff |
| `FOP` | Measure | Payroll: `SUM(salary)` of active staff |
| `FOP % of Total` | Measure | Share of payroll within the current filter (`ALLSELECTED`) |
| `Avg Tenure (yrs)` | Measure | Average of `Tenure (yrs)` for active staff |
| `Median Salary Male` / `Female` | Measure | Median salary by gender |
| `Gender Pay Gap (median)` | Measure | `(male median − female median) / male median` |
| `Company Avg Salary`, `Bar Color` | Measure | Company average and conditional colour for the department chart |
| `Trend Slope (UAH per year)` | Measure | Least-squares slope of salary vs tenure, calculated with `SUMX` |

Note: the dashboard's gap is **median-based** (9.4%), while SQL query 5 uses **averages** per department. The two answer slightly different questions.

---

## 🔭 Limitations & Next Steps

Full list of data-quality limitations and assumptions: [Summary → Limitations](#limitations-and-data-quality). In short, this analysis is descriptive and rests on a small sample (199 records), unverified extreme salaries and a few assumptions (UAH currency, day/month dates, tenure measured to 30 Oct 2026).

Possible next steps:
- Re-run everything after payroll confirms or corrects the six salaries above 87,000 and the other flagged records.
- With job grades and more records, test pay differences with a regression that controls for title, tenure and city, instead of comparing group averages.
- Add attrition analysis once termination dates and reasons are available.
- Connect the dashboard to a refreshable source instead of a static CSV.

---

## 📁 Repository structure

```
hr-compensation-analysis-powerbi-dashboard/
├── README.md
├── task/
│   └── task_description.md             # original assignment (English translation)
├── data/
│   ├── raw/                            # employees_raw.csv, reference_tables.csv
│   └── cleaned/                        # employees_cleaned.csv, cleaning_log.csv
├── python/
│   ├── 1_clean_employees.py            # cleaning check: raw → cleaned
│   ├── 2_analysis_pandas.py            # 8 queries in pandas + 3 extras
│   └── analysis_pandas_results.xlsx
├── sql/
│   ├── task2_queries.sql               # 8 commented queries
│   ├── hr_compensation.db              # SQLite database
│   └── results/                        # query outputs (CSV)
├── dashboard/
│   ├── HR_Dashboard.pbix
│   ├── dax_measures.dax                # all measures and calculated columns
│   └── screenshots/
├── docs/
│   ├── HR_Compensation_Analysis.xlsx   # full workbook: raw, cleaned, formulas, SQL, Summary
│   └── linkedin_carousel.pdf
└── LICENSE
```

## 🔄 How to reproduce

```bash
pip install pandas openpyxl

# 1. Cleaning check. Needs an Excel file with sheets "employees_raw" and "reference_tables"
#    (the workbook in docs/ contains both).
python python/1_clean_employees.py docs/HR_Compensation_Analysis.xlsx
#    -> employees_cleaned.csv, employees_cleaned.xlsx

# 2. Pandas analysis
python python/2_analysis_pandas.py employees_cleaned.csv
#    -> analysis_pandas_results.xlsx
```

SQL: open `sql/hr_compensation.db` in DBeaver or DB Browser for SQLite and run `sql/task2_queries.sql`.
Dashboard: open `dashboard/HR_Dashboard.pbix` in Power BI Desktop.

## 🔗 Links

- [LinkedIn carousel post](https://lnkd.in/p/e25FMTFv) · [PDF](docs/linkedin_carousel.pdf)
- [Complete solution workbook (Google Sheets)](https://docs.google.com/spreadsheets/d/1NsulhLIrqDvpi6qP7umV02EyMKTKa4MD/edit?usp=sharing)
- [Original raw data (Google Sheets)](https://docs.google.com/spreadsheets/d/1BBYXCpgijEQirIuPXC3qGoPRIX3b9bLP/edit?usp=sharing)
- [HR_Dashboard.pbix on Google Drive](https://drive.google.com/file/d/1IscRAXkwHElLpdP4TPr3KAy2cPsOCM9u/view?usp=sharing)

## 🛠️ Tools Used

- **Google Sheets:** data profiling, formula-based cleaning, mapping tables, cleaning log, written summary
- **SQL (SQLite, DBeaver):** CTEs, window functions, conditional aggregation, date functions, IQR outlier detection
- **Power BI Desktop:** data modelling, DAX measures and calculated columns, conditional formatting, filters and slicers
- **Python (pandas):** independent re-implementation of the cleaning and the SQL queries to verify the results

## 👤 Author

**Hanna Karasova**, Junior Data Analyst
[LinkedIn](https://www.linkedin.com/in/hanna-karasova)

## 📄 License

Code is released under the [MIT License](LICENSE). The dataset and assignment text belong to GoIT.
