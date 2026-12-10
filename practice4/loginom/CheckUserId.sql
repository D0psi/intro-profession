SELECT user_id
FROM orders
WHERE user_id = :user_id
LIMIT 1
