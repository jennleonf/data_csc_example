-- How many distinct active users in snapshot
SELECT 
    COUNT(DISTINCT user_id_hash) AS active_user_count
FROM dim_users;