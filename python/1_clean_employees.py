"""
Task 1 (verification): employees_raw -> employees_cleaned in pandas

The cleaned table was built with spreadsheet formulas (Google Sheets). This script
repeats the same cleaning rules in Python to verify that result independently.

Usage:
    python 1_clean_employees.py HR_Compensation_Analysis.xlsx

The workbook must contain the sheets "employees_raw" and "reference_tables".
Output: employees_cleaned.xlsx and employees_cleaned.csv in the current folder.

What the script does
- removes exact duplicate rows; ID conflicts are flagged, not deleted
- maps department_name, city, gender and employment_status to the canonical
  values from reference_tables
- converts salary to a number (strips "UAH", "грн", spaces, commas);
  zero, negative and blank salaries are left empty and flagged
- converts hire_date to yyyy-mm-dd; ambiguous dd/mm vs mm/dd dates are read as
  dd/mm and flagged
- checks department_id against department_name and validates employee_id
  (E + 4 digits, unique)
- flags salary outliers with the IQR rule (Q3 + 1.5 * IQR; beyond Q3 + 3 * IQR
  is extreme) and assigns a review priority (High / Medium / Low / None)

Assumptions: currency is UAH; performance_score is assumed to be on a 1-5 scale
(values outside it are kept and flagged); the "as of" date is 2026-10-30.
"""
import re
import sys
import datetime as dt
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "HR_Compensation_Raw_Data_200_rows.xlsx"
TODAY = dt.date(2026, 10, 30)   # used to detect hire dates in the future

# ---------------------------------------------------------------- 1. load
# keep_default_na=False: the text "N/A" is a valid gender variant, not a missing value
READ = dict(dtype=str, keep_default_na=False, na_values=[""])
raw = pd.read_excel(SRC, sheet_name="employees_raw", **READ)
ref = pd.read_excel(SRC, sheet_name="reference_tables", **READ)
raw["src_row"] = raw.index + 2          # row number in Excel (row 1 is the header)
print(f"Loaded: {raw.shape[0]} rows, {raw.shape[1] - 1} columns")

# ---------------------------------------------------------------- 2. reference tables
def variants_map(canon_col, var_col):
    """lower-case variant -> canonical value"""
    m = {}
    for _, r in ref[[canon_col, var_col]].dropna().iterrows():
        m.setdefault(r[canon_col].strip().lower(), r[canon_col])
        for v in r[var_col].split(","):
            m.setdefault(v.strip().lower(), r[canon_col])
    return m

dept_ids = dict(zip(ref.department_id.dropna(), ref.canonical_department.dropna()))   # D01 -> name
name2id = {v: k for k, v in dept_ids.items()}
dept_var = variants_map("canonical_department", "accepted_variants")
city_var = variants_map("canonical_city", "accepted_variants.1")
gen_var = variants_map("canonical_gender", "accepted_variants.2")
st_var = variants_map("canonical_status", "accepted_variants.3")
dept_var["tech"] = "IT"          # not in the reference table, but the meaning is clear
dept_var["legl"] = "Legal"

# most common department for each job title, used to resolve id/name conflicts
job_dept = (raw.dropna(subset=["department_id"])
               .groupby("job_title").department_id.agg(lambda s: s.value_counts().index[0]))

# ---------------------------------------------------------------- 3. duplicates
raw["id_s"] = raw.employee_id.str.strip()
data_cols = [c for c in raw.columns if c not in ("src_row", "id_s")]
full_dup = raw.duplicated(subset=data_cols, keep="first")         # identical rows
df = raw[~full_dup].copy()
print(f"Exact duplicates removed: {int(full_dup.sum())}")
ids_dup = df.id_s[df.id_s.duplicated(keep=False) & df.id_s.notna() & (df.id_s != "")]
dup_id = df.id_s.isin(ids_dup)                                    # one ID shared by different people

# ---------------------------------------------------------------- 4. parsers
def parse_salary(s):
    """'76 000 грн' -> 76000.0. Returns (value, problem)"""
    if pd.isna(s):
        return None, "Missing"
    v = float(re.sub(r"[^\d\-]", "", s))          # keep digits and minus only
    if v == 0:
        return None, "Zero"
    if v < 0:
        return None, "Negative"
    return v, ""

def parse_date(s):
    """5 text formats -> date. Returns (date, note)"""
    s = s.strip()
    try:
        if re.match(r"^\d{4}[-/]\d{2}[-/]\d{2}$", s):          # yyyy-mm-dd, yyyy/mm/dd
            y, m, d = map(int, re.split("[-/]", s))
            return dt.date(y, m, d), ""
        if "." in s:                                           # dd.mm.yyyy
            d, m, y = map(int, s.split("."))
            return dt.date(y, m, d), ""
        a, b, y = map(int, s.split("/"))                       # dd/mm/yyyy or mm/dd/yyyy
        if a > 12:
            return dt.date(y, b, a), ""                        # first number > 12 -> it is the day
        if b > 12:
            return dt.date(y, a, b), ""                        # second number > 12 -> it is the day
        return dt.date(y, b, a), "Ambiguous dd/mm vs mm/dd (assumed dd/mm)"
    except Exception:                                          # "not a date", 31/02/2024, ...
        return None, "Invalid date"

# ---------------------------------------------------------------- 5. row-by-row cleaning
rows = []
for i, r in df.iterrows():
    flags, notes = [], []

    # employee_id: format and uniqueness (the value is not changed, only flagged)
    eid = r.id_s if isinstance(r.id_s, str) and r.id_s != "" else None
    suggested = f"E{1000 + r.src_row - 1}"        # IDs follow row order: E1001 = row 2
    if eid is None:
        flags.append("ID missing"); notes.append(f"suggested ID {suggested} (sequence)")
    elif not re.match(r"^E\d{4}$", eid):
        flags.append("ID invalid"); notes.append(f"suggested ID {suggested}")
    elif dup_id[i]:
        flags.append("ID duplicated"); notes.append(f"same ID used by different people; suggested ID {suggested}")

    # department: reconcile department_id and department_name
    did = r.department_id
    dn = r.department_name.strip()
    name_c = dept_var.get(dn.lower())                          # department from the name
    id_c = dept_ids.get(did) if isinstance(did, str) else None # department from the id
    if id_c and name_c and id_c == name_c:
        final = id_c
    elif id_c and not name_c:
        final = id_c
    elif name_c and not id_c:
        final = name_c
        flags.append("department_id missing")
        notes.append(f"id filled from department_name -> {name2id[name_c]}")
    else:                                                      # conflict: resolve by job title
        expected = dept_ids.get(job_dept.get(r.job_title))
        final = expected
        flags.append("department_id/name mismatch")
        notes.append(f'id says {id_c}, name says {name_c}; resolved by job_title "{r.job_title}" -> {expected}')

    # salary
    sal, sf = parse_salary(r.salary)
    if sf:
        flags.append(f"Salary {sf.lower()}")

    # hire_date
    d, dnote = parse_date(r.hire_date)
    if dnote:
        flags.append(dnote.split(" (")[0])
    if dnote.startswith("Ambig"):
        notes.append("check source format")
    if d and d > TODAY:
        flags.append("Future hire date")

    # gender, city, status
    g = gen_var.get(r.gender.strip().lower()) if isinstance(r.gender, str) else None
    if g is None:
        g = "Not specified"
    if not isinstance(r.gender, str):
        flags.append("Gender missing")
    city = city_var[r.city.strip().lower()]
    status = st_var[r.employment_status.strip().lower()]

    # performance_score (1-5 scale is an assumption; values are kept, not removed)
    ps, perf = r.performance_score, None
    if isinstance(ps, str):
        perf = int(float(ps))
        if not 1 <= perf <= 5:
            flags.append("Performance score outside assumed 1-5"); notes.append(f"value {perf} kept; scale not documented")
    else:
        flags.append("Performance score missing")

    rows.append(dict(
        employee_id=eid, full_name=r.full_name.strip(),
        department_id=name2id[final], department_name=final,
        job_title=r.job_title.strip(), salary=sal, hire_date=d, gender=g, city=city,
        employment_status=status, performance_score=perf,
        salary_flag="", issue_flags="; ".join(flags), review_notes="; ".join(notes),
        raw_row=r.src_row,
        # "Yes" = both parts of the date were <= 12 and it was read as dd/mm
        hire_date_ambiguous="Yes" if dnote.startswith("Ambig") else "No",
        hire_date_raw=r.hire_date.strip()))

cl = pd.DataFrame(rows)

# ---------------------------------------------------------------- 6. salary outliers (IQR)
v = cl.salary.dropna()
q1, q3 = v.quantile([0.25, 0.75])                  # interpolated quartiles, same as Excel QUARTILE
iqr = q3 - q1
upper, extreme, lower = q3 + 1.5 * iqr, q3 + 3 * iqr, q1 - 1.5 * iqr

def salary_flag(s):
    if pd.isna(s): return ""
    if s > extreme: return "Extreme high outlier"
    if s > upper:   return "High outlier (review)"
    if s < lower:   return "Low outlier"
    return ""

cl["salary_flag"] = cl.salary.map(salary_flag)
cl["issue_flags"] = cl.apply(
    lambda r: "; ".join(x for x in [r.issue_flags, ("Salary " + r.salary_flag.lower()) if r.salary_flag else ""] if x), axis=1)
cl["needs_review"] = cl.issue_flags.map(lambda x: "Yes" if x else "No")

# ---------------------------------------------------------------- 7. review priority
def review_priority(flags):
    """High: ID problems, department conflict, invalid salary or outlier, invalid/future date.
       Medium: ambiguous date.
       Low: blanks (gender, score) and auto-filled department_id."""
    if not flags:
        return "None"
    high = ("ID ", "department_id/name mismatch", "Salary missing", "Salary zero", "Salary negative",
            "outlier", "Invalid date", "Future hire date")
    if any(k in flags for k in high):
        return "High"
    if "Ambiguous" in flags:
        return "Medium"
    return "Low"

cl["review_priority"] = cl.issue_flags.map(review_priority)

# ---------------------------------------------------------------- 8. save
cols = ["employee_id", "full_name", "department_id", "department_name", "job_title", "salary", "hire_date",
        "gender", "city", "employment_status", "performance_score", "needs_review", "issue_flags",
        "review_notes", "raw_row", "review_priority", "hire_date_ambiguous", "hire_date_raw"]
out = cl[cols].copy()
out["performance_score"] = out.performance_score.astype("Int64")     # integer or blank
out.to_excel("employees_cleaned.xlsx", sheet_name="employees_cleaned", index=False)
out.to_csv("employees_cleaned.csv", index=False, encoding="utf-8-sig")

print(f"Done: {len(out)} rows -> employees_cleaned.xlsx / employees_cleaned.csv")
print(f"Records needing review (needs_review = Yes): {(out.needs_review == 'Yes').sum()}")
print("Review priority:", out.review_priority.value_counts().to_dict())
print(f"IQR: Q1={q1:,.0f}  Q3={q3:,.0f}  upper fence={upper:,.0f}  extreme={extreme:,.0f}")
