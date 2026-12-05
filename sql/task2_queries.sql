-- 1. Active employees list
-- Active staff only (employment_status = 'Active'). Sorted by department, then salary descending. Empty salary = invalid value cleared in Task 1.
SELECT employee_id, full_name, department_name, job_title, salary, city, hire_date
FROM employees
WHERE employment_status = 'Active'
ORDER BY department_name, salary DESC;

-- 2. Headcount and salary stats per department (active)
-- AVG/MIN/MAX/SUM ignore NULL salaries, so headcount counts everyone while the salary stats use only valid salaries. FOP (payroll) = SUM(salary).
SELECT department_name,
       COUNT(*)                    AS active_headcount,
       ROUND(AVG(salary), 0)       AS avg_salary,
       MIN(salary)                 AS min_salary,
       MAX(salary)                 AS max_salary,
       SUM(salary)                 AS fop
FROM employees
WHERE employment_status = 'Active'
GROUP BY department_name
ORDER BY fop DESC;

-- 3. FOP and average salary per city + share of total FOP (active)
-- Window function SUM(SUM(salary)) OVER () gives the company-wide FOP, so each city's share is computed in one pass.
SELECT city,
       COUNT(*)                                             AS active_headcount,
       SUM(salary)                                          AS fop,
       ROUND(AVG(salary), 0)                                AS avg_salary,
       ROUND(100.0 * SUM(salary) / SUM(SUM(salary)) OVER (), 1) AS fop_share_pct
FROM employees
WHERE employment_status = 'Active'
GROUP BY city
ORDER BY fop DESC;

-- 4. Employees paid below the average for their job title (active)
-- The average is calculated per job_title across active employees with a valid salary (CTE), then joined back to each employee. Note: the average includes salary outliers (see query 8), which pulls it up for some titles.
WITH title_avg AS (
    SELECT job_title, AVG(salary) AS avg_title_salary
    FROM employees
    WHERE employment_status = 'Active' AND salary IS NOT NULL
    GROUP BY job_title
)
SELECT e.employee_id, e.full_name, e.department_name, e.job_title, e.salary,
       ROUND(t.avg_title_salary, 0)                            AS avg_title_salary,
       ROUND(e.salary - t.avg_title_salary, 0)                 AS diff,
       ROUND(100.0 * (e.salary - t.avg_title_salary) / t.avg_title_salary, 1) AS diff_pct
FROM employees e
JOIN title_avg t ON t.job_title = e.job_title
WHERE e.employment_status = 'Active'
  AND e.salary < t.avg_title_salary
ORDER BY diff_pct;

-- 5. Gender pay gap per department (active)
-- Only Male and Female are compared ('Not specified' is excluded). Gap % = (male avg - female avg) / male avg * 100; positive = men earn more. Small groups make this indicative only.
SELECT department_name,
       SUM(gender = 'Male')   AS n_male,
       SUM(gender = 'Female') AS n_female,
       ROUND(AVG(CASE WHEN gender = 'Male'   THEN salary END), 0) AS avg_salary_male,
       ROUND(AVG(CASE WHEN gender = 'Female' THEN salary END), 0) AS avg_salary_female,
       ROUND(100.0 * (AVG(CASE WHEN gender = 'Male' THEN salary END)
                    - AVG(CASE WHEN gender = 'Female' THEN salary END))
             / AVG(CASE WHEN gender = 'Male' THEN salary END), 1) AS gap_pct
FROM employees
WHERE employment_status = 'Active'
  AND gender IN ('Male', 'Female')
GROUP BY department_name
ORDER BY gap_pct DESC;

-- 6. Hiring dynamics by quarter
-- All employees (any status) grouped by hire quarter. Rows with an invalid hire_date (NULL) are excluded. Quarter = (month + 2) / 3.
SELECT strftime('%Y', hire_date) || '-Q' || ((CAST(strftime('%m', hire_date) AS INTEGER) + 2) / 3) AS hire_quarter,
       COUNT(*) AS hires
FROM employees
WHERE hire_date IS NOT NULL
GROUP BY hire_quarter
ORDER BY hire_quarter;

-- 7. Top-3 job titles by total FOP (active)
-- Payroll of current staff per job title, top 3 by SUM(salary).
SELECT job_title,
       COUNT(*)    AS active_headcount,
       SUM(salary) AS fop,
       ROUND(AVG(salary), 0) AS avg_salary
FROM employees
WHERE employment_status = 'Active'
GROUP BY job_title
ORDER BY fop DESC
LIMIT 3;

-- 8. Salary outliers (IQR rule)
-- Criterion: Tukey's IQR rule on all valid salaries. Q1/Q3 are interpolated quartiles (same as Excel QUARTILE.INC). Outlier if salary > Q3 + 1.5*IQR or < Q1 - 1.5*IQR; 'extreme' if beyond 3*IQR. Zero/negative salaries are invalid data, listed separately as data errors.
WITH s AS (                      -- valid salaries, ranked
    SELECT salary, ROW_NUMBER() OVER (ORDER BY salary) AS rn
    FROM employees
    WHERE salary IS NOT NULL
),
pos AS (                         -- quartile positions: 1 + (n-1)*p
    SELECT COUNT(*) AS n,
           1 + (COUNT(*) - 1) * 0.25 AS p1,
           1 + (COUNT(*) - 1) * 0.75 AS p3
    FROM s
),
bounds AS (                      -- linear interpolation between neighbouring ranks
    SELECT
      (SELECT lo.salary + (pos.p1 - CAST(pos.p1 AS INT)) * (hi.salary - lo.salary)
       FROM s lo, s hi
       WHERE lo.rn = CAST(pos.p1 AS INT) AND hi.rn = MIN(CAST(pos.p1 AS INT) + 1, pos.n)) AS q1,
      (SELECT lo.salary + (pos.p3 - CAST(pos.p3 AS INT)) * (hi.salary - lo.salary)
       FROM s lo, s hi
       WHERE lo.rn = CAST(pos.p3 AS INT) AND hi.rn = MIN(CAST(pos.p3 AS INT) + 1, pos.n)) AS q3
    FROM pos
)
SELECT e.employee_id, e.full_name, e.job_title, e.employment_status, e.salary,
       b.q1, b.q3,
       b.q3 + 1.5 * (b.q3 - b.q1) AS upper_fence,
       CASE WHEN e.salary > b.q3 + 3 * (b.q3 - b.q1) THEN 'extreme high'
            ELSE 'high' END AS outlier_type
FROM employees e, bounds b
WHERE e.salary > b.q3 + 1.5 * (b.q3 - b.q1)
   OR e.salary < b.q1 - 1.5 * (b.q3 - b.q1)
ORDER BY e.salary DESC;

-- Companion: invalid salaries
SELECT employee_id, full_name, job_title, salary
FROM employees
WHERE salary IS NULL OR salary <= 0;
