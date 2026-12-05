# Cohort Analysis: User Retention (Promo vs Organic)

An educational project on **synthetic data**: measuring user retention with **SQL (PostgreSQL)** and **Google Sheets** using cohort analysis. It compares **promo users** (acquired via promotions/ads) with **organic users**.

🔗 **Google Sheets:** [Cohort_Retention_Analysis](https://docs.google.com/spreadsheets/d/1_MikE6ueTFjQ0oQUoU_riIXeC277HgUO-A0MRsVgzPQ/edit?usp=sharing)

---

## 🎯 Goals

- Clean and normalize dates stored as text in multiple formats using SQL
- Join users and events, then calculate cohorts and month offset (`month_offset`)
- Build cohort tables in Google Sheets (pivot tables, conditional formatting, Slicer)
- Calculate Retention Rate and compare promo vs organic acquisition
- Draw conclusions and give business recommendations

## 🧰 Tools

| Tool | Purpose |
|---|---|
| PostgreSQL | data source, schema `project` |
| DBeaver | writing and running SQL queries |
| Google Sheets | pivot tables, Retention Rate, Slicer, conclusions |

## 🗂 Repository structure

```
.
├── README.md
├── cohort_analysis.sql              # SQL script (cleaning, JOIN, aggregation)
├── cohort_retention_analysis.csv    # SQL query output (42 rows)
├── cohort_all.png                   # screenshot: all users
├── cohort_organic.png               # screenshot: organic users
└── cohort_promo.png                 # screenshot: promo users
```

## 📊 Input data

**`cohort_users_raw`**: `user_id`, `full_name`, `email`, `country`, `signup_datetime`, `signup_source`, `signup_device`, `promo_signup_flag` (1 = promo, 0 = organic).

**`cohort_events_raw`**: `event_id`, `user_id`, `event_datetime`, `event_type` (`login`, `view_content`, `purchase`, `registration`, `test_event`), `revenue`.

**Data issues:**
- dates are text in `day-month-year` order with different delimiters (`.` `/` `-`), varying digit counts (`25` / `2025`, `2` / `02`), sometimes with time and extra spaces;
- `NULL` values in dates and `event_type`;
- test events (`test_event`);
- events outside the observation period.

---

## 🧮 Part 1. SQL

The script uses CTEs in four steps:

1. **`users_clean` / `users_parsed`**: clean `signup_datetime`:
   `TRIM` → drop the time part (`SPLIT_PART`) → replace `.` and `/` with `-` (`REPLACE`) → pad day/month to 2 digits and year to 4 (`LPAD`) → validate with a regex inside `CASE` → `TO_DATE(..., 'YYYY-MM-DD')::timestamp`. Invalid values become `NULL`.
2. **`events_clean` / `events_parsed`**: same logic for `event_datetime`.
3. **`user_activity`**: `JOIN` on `user_id`, then calculate:
   - `cohort_month`: signup month;
   - `activity_month`: event month;
   - `month_offset`: number of months between the event and signup.

   Filters: users without signup date, events without date, events without type and `test_event` are excluded. The `registration` event is kept as month-0 activity.
4. **Final `SELECT`**: group by `promo_signup_flag`, `cohort_month`, `month_offset` and count `DISTINCT user_id` as `users_total`. The observation window is limited by `activity_month`: **January–June 2025**.

**Output** (`cohort_retention_analysis.csv`):

| promo_signup_flag | cohort_month | month_offset | users_total |
|---|---|---|---|
| 0 | 2025-01-01 | 0 | 70 |
| 0 | 2025-01-01 | 1 | 58 |
| 0 | 2025-01-01 | 2 | 54 |
| 0 | 2025-01-01 | 3 | 52 |

---

## 📈 Part 2. Google Sheets

The workbook has three sheets:

| Sheet | Content |
|---|---|
| **Data** | imported CSV with the SQL output |
| **Cohort_tables** | pivot table with user counts (rows: `cohort_month`, columns: `month_offset`), gradient formatting, Retention Rate (%) table below it, Slicer on `promo_signup_flag` |
| **Conclusions** | findings and recommendations |

**Retention Rate** for cohort *c* in month *n*:

```
Retention(c, n) = users_total(c, n) / users_total(c, 0) × 100%
```

Month 0 always equals 100%. Cells that are empty in the user-count table stay empty in the retention table. The Slicer (0 / 1 / all) filters both tables at once.

### Screenshots

**All users (Slicer = All)**

![Cohort tables, all users](cohort_all.png)

**Organic users (`promo_signup_flag = 0`)**

![Cohort tables, organic users](cohort_organic.png)

**Promo users (`promo_signup_flag = 1`)**

![Cohort tables, promo users](cohort_promo.png)

---

## 🔍 Key results

Retention Rate (%) by cohort:

**Organic (`promo_signup_flag = 0`)**

| Cohort | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| 2025-01 | 100 | 83 | 77 | 74 | 61 | 56 |
| 2025-02 | 100 | 73 | 76 | 78 | 68 | |
| 2025-03 | 100 | 80 | 92 | 80 | | |
| 2025-04 | 100 | 82 | 77 | | | |
| 2025-05 | 100 | 87 | | | | |
| 2025-06 | 100 | | | | | |

**Promo (`promo_signup_flag = 1`)**

| Cohort | M0 | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| 2025-01 | 100 | 62 | 50 | 9 | 18 | 9 |
| 2025-02 | 100 | 59 | 41 | 32 | 20 | |
| 2025-03 | 100 | 58 | 45 | 35 | | |
| 2025-04 | 100 | 55 | 32 | | | |
| 2025-05 | 100 | 47 | | | | |
| 2025-06 | 100 | | | | | |

### Conclusions

Cohort analysis shows that organic users (`promo_signup_flag = 0`) are retained much better than users acquired through promo campaigns (`promo_signup_flag = 1`). In the January 2025 cohort, month-1 retention is 83% for organic users and only 62% for promo users. The gap then widens sharply: at month 3 the organic audience holds at 74%, while the promo segment drops to 9%, a difference of 65 percentage points.

A similar pattern appears in the other cohorts. Promo users lose activity quickly within the first 2–3 months; by month 3 they retain only about 32–35% in the February and March cohorts, compared with 78–80% for organic users. Organic users decline more slowly and smoothly. A possible explanation is that paid acquisition brings fast audience growth, but these users may have weaker intrinsic motivation, as they responded to an ad or promo code rather than looking for the product themselves (this is a hypothesis, not something the data proves).

Given this sharp drop in promo retention after the second month, it is worth reviewing the onboarding approach for this audience. Communication with new users during the first two months after signup could be strengthened, so they have time to see the product's real value before losing interest.

The overall (Grand Total) figures across all months give an additional view. At signup, promo users make up about 40% of the new audience (242 of 600 registrations). By month 3, their share among active users falls to about 16% (27 active promo users vs 142 organic, 169 in total). The promo channel not only retains users worse in percentage terms, it also gradually "washes out" of the active user base. From a long-term value perspective, the organic channel is not only higher in quality but also becomes the dominant source of active users, even though at signup the two channels bring comparable volumes (242 promo vs 358 organic).

### Recommendations

1. Review promo mechanics and target audiences, and evaluate campaigns by retention, not just by signups.
2. Add onboarding and re-activation messaging for promo users during the first 30–60 days, when churn is highest.
3. Track cost per retained user instead of cost per signup, and grow the share of high-quality channels.

> ⚠️ The January and February promo cohorts are small (34–41 users), so fluctuations at later months (e.g. 9% → 18% in the January cohort) are partly statistical noise. The month-3 share comparison also uses only cohorts old enough to have a month-3 observation (January–March), while month 0 includes all six cohorts.

---

## ▶️ How to reproduce

1. Connect to PostgreSQL (schema `project`, tables `cohort_users_raw` and `cohort_events_raw`) via DBeaver.
2. Run the query from `cohort_analysis.sql`.
3. Export the result to `.csv`.
4. Import the CSV into the **Data** sheet in Google Sheets.
5. Build the pivot table on **Cohort_tables**, add the Retention Rate table and a Slicer on `promo_signup_flag`.
