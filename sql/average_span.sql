-- Average timespan in minutes between first and last CDC event for multi-event users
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