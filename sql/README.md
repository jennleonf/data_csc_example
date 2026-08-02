## 📑 Query Deliverables & Results

### Question 1: Active Snapshot User Count
> **Question:** How many distinct users are in your active snapshot (i.e., not deleted)?  
> **SQL File:** `sql/active_users.sql`

```sql
SELECT 
    COUNT(DISTINCT user_id_hash) AS active_user_count
FROM dim_users;
```

#### 📊 Results
| active_user_count |
| :---------------- |
| **18,997**        |

#### 💡 Highlights
* **Total CDC Events Processed:** 27,998
* **Active Snapshot Users:** 18,997
* **Deduplication & Purge Logic:** Window functions (`ROW_NUMBER() OVER (PARTITION BY user_id_hash ORDER BY source_timestamp DESC, read_timestamp DESC)`) deduplicate state updates and filter out users whose latest CDC event is a `DELETE`.

---

### Question 2: Top 3 Countries by Gmail Users (Handling Ties)
> **Question:** Which are the top 3 countries by number of Gmail users? (countries may share the place show all in which amount of users is in top 3)  
> **SQL File:** `sql/top_3_countries_by_gmail_users.sql`

```sql
WITH country_gmail_counts AS (
    SELECT 
        country,
        COUNT(DISTINCT user_id_hash) AS gmail_user_count
    FROM dim_users
    WHERE is_gmail = TRUE 
      AND country IS NOT NULL
    GROUP BY country
),
ranked_countries AS (
    SELECT 
        country,
        gmail_user_count,
        DENSE_RANK() OVER (ORDER BY gmail_user_count DESC) AS rank_position
    FROM country_gmail_counts
)
SELECT 
    country,
    gmail_user_count,
    rank_position
FROM ranked_countries
WHERE rank_position <= 3
ORDER BY rank_position ASC, country ASC;
```

#### 📊 Results
| country | gmail_user_count | rank_position |
| :--- | :--- | :--- |
| **Germany** | 1,172 | 1 |
| **Switzerland** | 235 | 2 |
| **Spain** | 228 | 3 |
| **United Kingdom** | 228 | 3 |

#### 💡 Highlights
* **Ties Handled:** Using `DENSE_RANK()` ensures that **Spain** and **United Kingdom** (both having exactly **228** Gmail users) share **3rd place** and are both included in the top 3 ranks.

---

### Question 3: Average Event Timespan for Multi-Event Users
> **Question:** What is the average time span (in minutes) between the first and last CDC event for users who have more than one event?  
> **SQL File:** `sql/average_span.sql`

```sql
WITH user_event_stats AS (
    SELECT 
        user_id_hash,
        COUNT(*) AS event_count,
        MIN(TRY_CAST(source_timestamp AS TIMESTAMP)) AS first_event_time,
        MAX(TRY_CAST(source_timestamp AS TIMESTAMP)) AS last_event_time
    FROM stg_events
    GROUP BY user_id_hash
    HAVING COUNT(*) > 1
)
SELECT 
    ROUND(
        AVG(EPOCH(last_event_time - first_event_time) / 60.0), 
        2
    ) AS avg_timespan_minutes
FROM user_event_stats;
```

#### 📊 Results
| avg_timespan_minutes |
| :------------------- |
| **2.87**             |

#### 💡 Highlights
* **User Scope:** Calculated across all historical CDC events stored in `stg_events` for users with `COUNT(*) > 1`.
* **Interpretation:** Multi-event users generated their sequence of recorded activities within an average window of **2.87 minutes**.

---

## 🛠 Execution Commands

```bash
duckdb data/analytics.duckdb < sql/01_active_users_count.sql
duckdb data/analytics.duckdb < sql/02_top_gmail_countries.sql
duckdb data/analytics.duckdb < sql/03_avg_user_event_timespan.sql
```