BEGIN;


SET TIME ZONE 'Asia/Kolkata';

-- =============================================
-- Users
-- =============================================

INSERT INTO users (email, password_hash, full_name)
VALUES ('rahul@example.com', 'dummy_hash_1', 'Rahul Sharma'),
       ('priya@example.com', 'dummy_hash_2', 'Priya Verma'),
       ('amit@example.com', 'dummy_hash_3', 'Amit Kumar');

-- =============================================
-- Companies
-- =============================================

INSERT INTO companies (name, website)
VALUES ('Google', 'https://www.google.com'),
       ('Microsoft', 'https://www.microsoft.com'),
       ('Amazon', 'https://www.amazon.com'),
       ('Adobe', 'https://www.adobe.com'),
       ('Atlassian', 'https://www.atlassian.com');

-- =============================================
-- Applications
-- =============================================
 WITH seed_data (email, company_name, job_title, status, days_ago, salary_expected, notes) AS (
                                                                                               VALUES -- Rahul's applications
  ('rahul@example.com', 
   'Google', 
   'Software Engineer', 
   'APPLIED', 
   5, 
   2400000, 
   'Applied through careers portal'), ('rahul@example.com', 
                                       'Microsoft', 
                                       'Backend Engineer', 
                                       'SHORTLISTED', 
                                       10, 
                                       2000000, 
                                       'Recruiter responded'), ('rahul@example.com', 
                                                                'Amazon', 
                                                                'SDE I', 
                                                                'INTERVIEW', 
                                                                15, 
                                                                2200000, 
                                                                'Technical interview scheduled'), ('rahul@example.com', 
                                                                                                   'Adobe', 
                                                                                                   'Software Developer', 
                                                                                                   'OFFERED', 
                                                                                                   25, 
                                                                                                   1800000, 
                                                                                                   'Offer received'), ('rahul@example.com', 
                                                                                                                       'Google', 
                                                                                                                       'AI Engineer', 
                                                                                                                       'REJECTED', 
                                                                                                                       35, 
                                                                                                                       2600000, 
                                                                                                                       'Application rejected'), ('rahul@example.com', 
                                                                                                                                                 'Microsoft', 
                                                                                                                                                 'Full Stack Engineer', 
                                                                                                                                                 'WITHDRAWN', 
                                                                                                                                                 20, 
                                                                                                                                                 1900000, 
                                                                                                                                                 'Withdrew application'), ('rahul@example.com', 
                                                                                                                                                                           'Amazon', 
                                                                                                                                                                           'Backend Developer', 
                                                                                                                                                                           'APPLIED', 
                                                                                                                                                                           3, 
                                                                                                                                                                           2100000, 
                                                                                                                                                                           NULL), ('rahul@example.com', 
                                                                                                                                                                                   'Adobe', 
                                                                                                                                                                                   'Python Developer', 
                                                                                                                                                                                   'SHORTLISTED', 
                                                                                                                                                                                   12, 
                                                                                                                                                                                   1600000, 
                                                                                                                                                                                   NULL), ('rahul@example.com', 
                                                                                                                                                                                           'Google', 
                                                                                                                                                                                           'ML Engineer', 
                                                                                                                                                                                           'INTERVIEW', 
                                                                                                                                                                                           18, 
                                                                                                                                                                                           2500000, 
                                                                                                                                                                                           'First round completed'), ('rahul@example.com', 
                                                                                                                                                                                                                      'Microsoft', 
                                                                                                                                                                                                                      'Software Engineer I', 
                                                                                                                                                                                                                      'OFFERED', 
                                                                                                                                                                                                                      40, 
                                                                                                                                                                                                                      2300000, 
                                                                                                                                                                                                                      'Offer under consideration'), -- Priya's applications
  ('priya@example.com',
   'Google',
   'Backend Engineer',
   'APPLIED',
   2,
   2200000,
   NULL), ('priya@example.com',
           'Microsoft',
           'Software Engineer',
           'INTERVIEW',
           14,
           2100000,
           'Interview scheduled'), ('priya@example.com',
                                    'Amazon',
                                    'SDE I',
                                    'REJECTED',
                                    30,
                                    2000000,
                                    'Rejected after application review'), ('priya@example.com',
                                                                           'Adobe',
                                                                           'Full Stack Developer',
                                                                           'SHORTLISTED',
                                                                           8,
                                                                           1700000,
                                                                           NULL), ('priya@example.com',
                                                                                   'Google',
                                                                                   'Data Engineer',
                                                                                   'WITHDRAWN',
                                                                                   45,
                                                                                   2300000,
                                                                                   'Withdrew application'), ('priya@example.com',
                                                                                                             'Microsoft',
                                                                                                             'AI Engineer',
                                                                                                             'APPLIED',
                                                                                                             1,
                                                                                                             NULL,
                                                                                                             'Salary not disclosed'), ('priya@example.com',
                                                                                                                                       'Amazon',
                                                                                                                                       'Cloud Engineer',
                                                                                                                                       'OFFERED',
                                                                                                                                       28,
                                                                                                                                       2400000,
                                                                                                                                       'Offer received'), ('priya@example.com',
                                                                                                                                                           'Adobe',
                                                                                                                                                           'Backend Developer',
                                                                                                                                                           'INTERVIEW',
                                                                                                                                                           16,
                                                                                                                                                           1800000,
                                                                                                                                                           NULL), ('priya@example.com',
                                                                                                                                                                   'Google',
                                                                                                                                                                   'Software Developer',
                                                                                                                                                                   'APPLIED',
                                                                                                                                                                   4,
                                                                                                                                                                   NULL,
                                                                                                                                                                   NULL), ('priya@example.com',
                                                                                                                                                                           'Microsoft',
                                                                                                                                                                           'Python Developer',
                                                                                                                                                                           'REJECTED',
                                                                                                                                                                           32,
                                                                                                                                                                           1750000,
                                                                                                                                                                           NULL))
INSERT INTO applications (user_id, company_id, job_title, status, applied_date, salary_expected, notes, created_at, updated_at)
SELECT u.id,
       c.id,
       s.job_title,
       s.status::application_status,
       CURRENT_DATE - s.days_ago,
       s.salary_expected,
       s.notes, -- Initial creation timestamp
 (CURRENT_DATE - s.days_ago) + TIME '10:00:00', -- Last modification timestamp
 (CURRENT_DATE - s.days_ago) + TIME '10:00:00' + CASE s.status
                                                     WHEN 'APPLIED' THEN INTERVAL '0 days'
                                                     WHEN 'SHORTLISTED' THEN INTERVAL '1 day'
                                                     WHEN 'INTERVIEW' THEN INTERVAL '2 days'
                                                     WHEN 'OFFERED' THEN INTERVAL '3 days'
                                                     WHEN 'REJECTED' THEN INTERVAL '1 day'
                                                     WHEN 'WITHDRAWN' THEN INTERVAL '1 day'
                                                 END
FROM seed_data s
INNER JOIN users u ON u.email = s.email
INNER JOIN companies c ON c.name = s.company_name;

-- =============================================
-- Application Status History
-- =============================================
 WITH status_paths AS
    (SELECT id AS application_id,
            created_at,
            CASE status
                WHEN 'APPLIED' THEN ARRAY['APPLIED']
                WHEN 'SHORTLISTED' THEN ARRAY['APPLIED',
                                              'SHORTLISTED']
                WHEN 'INTERVIEW' THEN ARRAY[ 'APPLIED',
                                             'SHORTLISTED',
                                             'INTERVIEW' ]
                WHEN 'OFFERED' THEN ARRAY[ 'APPLIED',
                                           'SHORTLISTED',
                                           'INTERVIEW',
                                           'OFFERED' ]
                WHEN 'REJECTED' THEN ARRAY['APPLIED',
                                           'REJECTED']
                WHEN 'WITHDRAWN' THEN ARRAY['APPLIED',
                                            'WITHDRAWN']
            END AS statuses
     FROM applications),
      history_records AS
    (SELECT sp.application_id,
            LAG(h.status) OVER (PARTITION BY sp.application_id
                                ORDER BY h.step) AS old_status,
            h.status AS new_status,
            sp.created_at + (h.step - 1) * INTERVAL '1 day' AS changed_at
     FROM status_paths sp
     CROSS JOIN LATERAL UNNEST(sp.statuses) WITH
     ORDINALITY AS h(status, step))
INSERT INTO application_status_history (application_id, old_status, new_status, changed_at)
SELECT application_id,
       old_status::application_status,
       new_status::application_status,
       changed_at
FROM history_records
ORDER BY application_id,
         changed_at;


COMMIT;