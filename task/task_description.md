# Junior Data Analyst Technical Assignment (GoIT): Salary Analysis in a Company

Complete the tasks using the file `HR_Compensation_Raw_Data_200_rows.xlsx`. Present all results in a single Google Sheet.

## Task 1: Data preparation and cleaning
Prepare a cleaned dataset in Google Sheets before the analysis. Do not modify the original sheet `employees_raw`.

1. Create a new sheet `employees_cleaned`.
2. Check the number of rows and columns, data types, missing values and duplicates.
3. Standardise `department_name`, `city`, `gender` and `employment_status` using the reference tables.
4. Convert `salary` to a numeric format and `hire_date` to a single date format.
5. Check that `department_id` matches `department_name`, that `employee_id` is valid, and that salary values are correct.
6. Flag potential salary anomalies and records that need additional review.

**Expected result:** a cleaned table `employees_cleaned` in Google Sheets.

## Task 2: SQL analysis
Load the cleaned data from Task 1 into a database of your choice (PostgreSQL, SQLite, BigQuery or another SQL tool). Include the SQL queries with short comments.

1. List the active employees with the fields: `employee_id`, `full_name`, `department_name`, `job_title`, `salary`, `city`, `hire_date`.
2. For each department, calculate the number of active employees, the average, minimum and maximum salary, and the payroll (FOP).
3. Calculate the payroll and the average salary by city. Add each city's share of the total payroll.
4. Find the employees whose salary is below the average salary for their job title.
5. Calculate the gender pay gap by department: average male salary, average female salary and the difference in percent.
6. Build the hiring dynamics by month or quarter.
7. Show the top-3 job titles by total payroll.
8. Find potential salary anomalies (outliers) and explain the criterion you used.

**Expected result:** a sheet `SQL` in Google Sheets with the queries, short comments and query results.

## Task 3: Dashboard
Connect the cleaned data from Task 1 to Tableau, Looker Studio or Power BI and build a dashboard for an HR director.

1. Key indicators: number of active employees, average salary, median salary, payroll and average tenure.
2. A chart showing the distribution of payroll by department.
3. A chart of the average salary by department or by city.
4. A view of the relationship between salary and employee tenure.
5. The top-3 highest-paid job titles or the top-3 job titles by total payroll.
6. At least one filter by department, city, gender or job title.

**Expected result:** a published dashboard in Tableau, Looker Studio or Power BI, and an active link to it on the `Dashboard` sheet. For Power BI, a screenshot and the report file are required as attachments.

## Task 4: Conclusions
Prepare a short summary for the HR director.

1. Formulate 3-5 key conclusions based on the calculated indicators.
2. Explain what the results may mean for the company.
3. State the main limitations of the analysis and the data quality issues that may affect the conclusions.
4. Describe what additional data would be useful for this analysis.
5. Suggest 2-3 recommendations or next steps for the HR team.
6. Create a sheet describing all changes made during data cleaning.

**Expected result:** a sheet `Summary` in Google Sheets with the conclusions, limitations and recommendations.

## Submission format
One Google Sheet containing:

| Sheet | Content |
|---|---|
| `employees_cleaned` | Cleaned data |
| `SQL` | SQL queries, comments and results |
| `Dashboard` | Active link to the dashboard (for Power BI: a screenshot and the report file as attachments) |
| `Summary` | Conclusions, limitations and next steps |

Access to the Google Sheet and the dashboard must be open for viewing and editing via the link.
