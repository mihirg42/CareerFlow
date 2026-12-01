select *
from applications
INNER JOIN companies ON companies.id = applications.company_id;


select users.full_name,
       applications.*
from applications
inner join users ON users.id = applications.user_id
WHERE users.id = 1;


SELECT status,
       COUNT(*) as application_count
FROM applications
GROUP BY status;


SELECT companies.name,
       COUNT(applications.id)
FROM companies
LEFT OUTER JOIN applications ON companies.id = applications.company_id
GROUP BY companies.id;


SELECT users.full_name,
       COUNT(applications.id)
FROM users
LEFT OUTER JOIN applications ON users.id = applications.user_id
GROUP BY users.id;


SELECT companies.id,
       companies.name
FROM companies
LEFT OUTER JOIN applications ON companies.id = applications.company_id
GROUP BY companies.id
HAVING COUNT(applications.id) = 0;


SELECT users.id,
       users.full_name,
       users.email
FROM users
WHERE id not in
    (select user_id
     from applications);


select c.id,
       c.name,
       ROUND(AVG(a.salary_expected), 2)
from companies c
LEFT JOIN applications a ON a.company_id = c.id
GROUP BY c.id;


SELECT c.id,
       c.name,
       COUNT(*) AS application_count
FROM applications a
JOIN companies c ON a.company_id = c.id
GROUP BY c.id
ORDER BY COUNT(*) DESC, c.id
LIMIT 3;


SELECT *
from applications
where applied_date >= CURRENT_DATE -30
  and applied_date <= current_date
order by applied_date desc;


SELECT a.id,
       a.job_title,
       h.old_status,
       h.new_status,
       h.changed_at
from application_status_history h
JOIN applications a ON a.id = h.application_id
where a.id = 15
ORDER BY h.changed_at,
         h.id;


SELECT u.id,
       u.full_name,
       COUNT(a.id) AS total_applications,
       COUNT(CASE
                 WHEN a.status = 'OFFERED' THEN 1
             END) AS total_offers,
       CAST(COALESCE(100.0 * COUNT(CASE
                                       WHEN a.status = 'OFFERED' THEN 1
                                   END) / NULLIF(COUNT(a.id), 0), 0) AS DECIMAL(10, 2)) AS offer_rate
FROM users u
LEFT JOIN applications a ON u.id = a.user_id
GROUP BY u.id,
         u.full_name;