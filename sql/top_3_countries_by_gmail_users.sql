-- Top 3 countries by Gmail user count (handles ties using DENSE_RANK)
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