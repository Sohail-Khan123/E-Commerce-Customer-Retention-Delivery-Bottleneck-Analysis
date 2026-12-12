SELECT order_status, COUNT(*) AS orders, COUNT(order_delivered_customer_date) AS actual_deliveries,
       COUNT(delay) AS eligible_delays, COUNT(handling) AS eligible_handling,
       COUNT(transit) AS eligible_transit, COUNT(review_score) AS scored
FROM orders GROUP BY order_status ORDER BY orders DESC;
