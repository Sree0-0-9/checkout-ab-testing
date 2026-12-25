-- Keep every assigned visitor, including those who did not complete checkout.
WITH outcomes AS (
 SELECT a.visitor,a.variant,a.device,
        MAX(CASE WHEN e.action='order' AND e.hours BETWEEN 0 AND 24 THEN 1 ELSE 0 END) AS converted,
        MAX(CASE WHEN e.action='help' AND e.hours BETWEEN 0 AND 24 THEN 1 ELSE 0 END) AS help
 FROM assignments a LEFT JOIN events e ON a.visitor=e.visitor
 GROUP BY a.visitor,a.variant,a.device
)
SELECT device, variant,COUNT(*) AS visitors,SUM(converted) AS orders,SUM(help) AS contacts
FROM outcomes GROUP BY device,variant ORDER BY device,variant;
