-- ============================================================
-- User cohort analysis: signup -> activity
-- Final project, Block 1 (PostgreSQL, schema "project")
-- Output: promo_signup_flag, cohort_month, month_offset, users_total
-- ============================================================

WITH users_clean AS (
    -- STEP 1.1. Clean the signup date string:
    -- TRIM removes extra spaces, SPLIT_PART(..., ' ', 1) drops the time part,
    -- REPLACE unifies delimiters ('.' and '/' -> '-')
    SELECT
        u.user_id,
        u.promo_signup_flag,
        REPLACE(
            REPLACE(SPLIT_PART(TRIM(u.signup_datetime), ' ', 1), '.', '-'),
            '/', '-'
        ) AS date_str
    FROM project.cohort_users_raw u
),

users_parsed AS (
    -- STEP 1.2. Convert to YYYY-MM-DD and cast to timestamp
    -- Source format is always day-month-year
    -- LPAD(year, 4, '20'): 25 -> 2025; LPAD(month/day, 2, '0'): 2 -> 02
    SELECT
        user_id,
        promo_signup_flag,
        CASE
            WHEN (
                LPAD(SPLIT_PART(date_str, '-', 3), 4, '20') || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 2), 2, '0')  || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 1), 2, '0')
            ) ~ '^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$'
            THEN TO_DATE(
                LPAD(SPLIT_PART(date_str, '-', 3), 4, '20') || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 2), 2, '0')  || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 1), 2, '0'),
                'YYYY-MM-DD'
            )::timestamp
            ELSE NULL   -- invalid format -> NULL (filtered out later)
        END AS signup_ts
    FROM users_clean
),

events_clean AS (
    -- STEP 2.1. Clean the event date string (same logic as for signups)
    SELECT
        e.user_id,
        e.event_type,
        REPLACE(
            REPLACE(SPLIT_PART(TRIM(e.event_datetime), ' ', 1), '.', '-'),
            '/', '-'
        ) AS date_str
    FROM project.cohort_events_raw e
),

events_parsed AS (
    -- STEP 2.2. Convert event dates to timestamp
    SELECT
        user_id,
        event_type,
        CASE
            WHEN (
                LPAD(SPLIT_PART(date_str, '-', 3), 4, '20') || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 2), 2, '0')  || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 1), 2, '0')
            ) ~ '^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$'
            THEN TO_DATE(
                LPAD(SPLIT_PART(date_str, '-', 3), 4, '20') || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 2), 2, '0')  || '-' ||
                LPAD(SPLIT_PART(date_str, '-', 1), 2, '0'),
                'YYYY-MM-DD'
            )::timestamp
            ELSE NULL
        END AS event_ts
    FROM events_clean
),

user_activity AS (
    -- STEP 3. JOIN the tables, calculate cohort and month_offset
    SELECT
        u.user_id,
        u.promo_signup_flag,
        DATE_TRUNC('month', u.signup_ts)::date AS cohort_month,    -- signup month
        DATE_TRUNC('month', e.event_ts)::date  AS activity_month,  -- event month
        (
            (EXTRACT(YEAR  FROM e.event_ts) - EXTRACT(YEAR  FROM u.signup_ts)) * 12
          + (EXTRACT(MONTH FROM e.event_ts) - EXTRACT(MONTH FROM u.signup_ts))
        )::int AS month_offset                                      -- tenure in months
    FROM users_parsed u
    JOIN events_parsed e
        ON u.user_id = e.user_id
    -- Filtering: no signup date, no event date, no event type, no test events
    -- The 'registration' event is kept (activity in month 0)
    WHERE u.signup_ts IS NOT NULL
      AND e.event_ts IS NOT NULL
      AND e.event_type IS NOT NULL
      AND e.event_type <> 'test_event'
)

-- STEP 4. Final aggregated cohort table
SELECT
    promo_signup_flag,
    cohort_month,
    month_offset,
    COUNT(DISTINCT user_id) AS users_total
FROM user_activity
-- Observation window by activity month: January-June 2025
WHERE activity_month BETWEEN DATE '2025-01-01' AND DATE '2025-06-01'
GROUP BY
    promo_signup_flag,
    cohort_month,
    month_offset
ORDER BY
    promo_signup_flag,
    cohort_month,
    month_offset;
