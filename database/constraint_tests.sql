BEGIN;


SET TIME ZONE 'Asia/Kolkata';

-- ============================================
-- TEMPORARY TEST RESULTS TABLE
-- ============================================

CREATE TEMP TABLE constraint_test_results (test_id INTEGER, test_name TEXT, expected_sqlstate TEXT, actual_sqlstate TEXT, result TEXT, details TEXT) ON
COMMIT
DROP;

-- ============================================
-- DATABASE CONSTRAINT TESTS
-- ============================================
 DO $$
DECLARE
    test_case RECORD;

    existing_user_id INTEGER;
    existing_company_id INTEGER;
    existing_application_id INTEGER;
    existing_email TEXT;

    test_email TEXT := 'constraint_test@example.com';

    actual_state TEXT;
    actual_message TEXT;
    actual_constraint TEXT;

    history_count INTEGER;

BEGIN

    -- Retrieve existing seed data

    SELECT
        a.id,
        a.user_id,
        a.company_id,
        u.email

    INTO
        existing_application_id,
        existing_user_id,
        existing_company_id,
        existing_email

    FROM applications a
    JOIN users u ON u.id = a.user_id

    WHERE EXISTS (
        SELECT 1
        FROM application_status_history h
        WHERE h.application_id = a.id
    )

    ORDER BY a.id
    LIMIT 1;


    -- Verify test prerequisites

    IF existing_application_id IS NULL THEN
        RAISE EXCEPTION
            'Seed data with application history is required';
    END IF;

    IF EXISTS (
        SELECT 1 FROM users
        WHERE email = test_email
    ) THEN
        RAISE EXCEPTION 'Test email already exists';
    END IF;

    IF EXISTS (
        SELECT 1 FROM users WHERE id = -1
    ) OR EXISTS (
        SELECT 1 FROM companies WHERE id = -1
    ) THEN
        RAISE EXCEPTION 'Invalid foreign key fixture unavailable';
    END IF;


    -- ============================================
    -- TESTS 1 TO 10
    -- ============================================

    FOR test_case IN

        SELECT *
        FROM (
            VALUES

            -- TEST 1: Duplicate primary key

            (
                1,
                'Duplicate primary key',
                '23505',
                'users_pkey',

                FORMAT(
                    'INSERT INTO users
                    (id, email, password_hash, full_name)
                    OVERRIDING SYSTEM VALUE
                    VALUES (%s, %L, %L, %L)',

                    existing_user_id,
                    test_email,
                    'dummy_hash',
                    'Test User'
                )
            ),


            -- TEST 2: Duplicate user email

            (
                2,
                'Duplicate user email',
                '23505',
                'users_email_key',

                FORMAT(
                    'INSERT INTO users
                    (email, password_hash, full_name)
                    VALUES (%L, %L, %L)',

                    existing_email,
                    'dummy_hash',
                    'Test User'
                )
            ),


            -- TEST 3: Negative expected salary

            (
                3,
                'Negative expected salary',
                '23514',
                'chk_applications_salary',

                FORMAT(
                    'INSERT INTO applications
                    (user_id, company_id, job_title,
                     applied_date, salary_expected)
                    VALUES (%s, %s, %L, CURRENT_DATE, -100)',

                    existing_user_id,
                    existing_company_id,
                    'Test Developer'
                )
            ),


            -- TEST 4: Invalid application status

            (
                4,
                'Invalid application status',
                '22P02',
                NULL,

                FORMAT(
                    'INSERT INTO applications
                    (user_id, company_id, job_title,
                     applied_date, status)
                    VALUES (%s, %s, %L, CURRENT_DATE, %L)',

                    existing_user_id,
                    existing_company_id,
                    'Test Developer',
                    'INVALID_STATUS'
                )
            ),


            -- TEST 5: Nonexistent user foreign key

            (
                5,
                'Nonexistent user foreign key',
                '23503',
                'fk_applications_user',

                FORMAT(
                    'INSERT INTO applications
                    (user_id, company_id, job_title, applied_date)
                    VALUES (-1, %s, %L, CURRENT_DATE)',

                    existing_company_id,
                    'Test Developer'
                )
            ),


            -- TEST 6: Nonexistent company foreign key

            (
                6,
                'Nonexistent company foreign key',
                '23503',
                'fk_applications_company',

                FORMAT(
                    'INSERT INTO applications
                    (user_id, company_id, job_title, applied_date)
                    VALUES (%s, -1, %L, CURRENT_DATE)',

                    existing_user_id,
                    'Test Developer'
                )
            ),


            -- TEST 7: Blank job title

            (
                7,
                'Whitespace-only job title',
                '23514',
                'chk_applications_job_title',

                FORMAT(
                    'INSERT INTO applications
                    (user_id, company_id, job_title, applied_date)
                    VALUES (%s, %s, %L, CURRENT_DATE)',

                    existing_user_id,
                    existing_company_id,
                    '    '
                )
            ),


            -- TEST 8: Missing mandatory field

            (
                8,
                'Missing mandatory full name',
                '23502',
                NULL,

                FORMAT(
                    'INSERT INTO users
                    (email, password_hash)
                    VALUES (%L, %L)',

                    test_email,
                    'dummy_hash'
                )
            ),


            -- TEST 9: User deletion RESTRICT

            (
                9,
                'User deletion RESTRICT',
                '23503',
                'fk_applications_user',

                FORMAT(
                    'DELETE FROM users WHERE id = %s',
                    existing_user_id
                )
            ),


            -- TEST 10: Company deletion RESTRICT

            (
                10,
                'Company deletion RESTRICT',
                '23503',
                'fk_applications_company',

                FORMAT(
                    'DELETE FROM companies WHERE id = %s',
                    existing_company_id
                )
            )

        ) AS tests (
            test_id,
            test_name,
            expected_state,
            expected_constraint,
            sql_query
        )

    LOOP

        BEGIN

            EXECUTE test_case.sql_query;

            -- If execution succeeds, the test must fail.
            -- Raising an exception also reverts the operation.

            RAISE EXCEPTION
                'Operation succeeded unexpectedly';

        EXCEPTION

            WHEN OTHERS THEN

                GET STACKED DIAGNOSTICS
                    actual_state = RETURNED_SQLSTATE,
                    actual_message = MESSAGE_TEXT,
                    actual_constraint = CONSTRAINT_NAME;


                IF actual_state = test_case.expected_state
                    AND (
                        test_case.expected_constraint IS NULL
                        OR actual_constraint =
                            test_case.expected_constraint
                    )
                THEN

                    INSERT INTO constraint_test_results
                    VALUES (
                        test_case.test_id,
                        test_case.test_name,
                        test_case.expected_state,
                        actual_state,
                        'PASS',
                        actual_message
                    );

                    RAISE NOTICE 'PASS: % [%]',
                        test_case.test_name,
                        actual_state;

                ELSE

                    INSERT INTO constraint_test_results
                    VALUES (
                        test_case.test_id,
                        test_case.test_name,
                        test_case.expected_state,
                        actual_state,
                        'FAIL',
                        actual_message
                    );

                    RAISE NOTICE 'FAIL: % [%]',
                        test_case.test_name,
                        actual_state;

                END IF;

        END;

    END LOOP;


    -- ============================================
    -- TEST 11: APPLICATION DELETION CASCADE
    -- ============================================

    BEGIN

        SELECT COUNT(*)
        INTO history_count

        FROM application_status_history
        WHERE application_id = existing_application_id;


        IF history_count = 0 THEN
            RAISE EXCEPTION
                'Application has no history to test';
        END IF;


        DELETE FROM applications
        WHERE id = existing_application_id;


        IF EXISTS (
            SELECT 1
            FROM application_status_history
            WHERE application_id = existing_application_id
        ) THEN

            RAISE EXCEPTION
                'Related status history was not deleted';

        END IF;


        IF EXISTS (
            SELECT 1
            FROM applications
            WHERE id = existing_application_id
        ) THEN

            RAISE EXCEPTION
                'Parent application was not deleted';

        END IF;


        INSERT INTO constraint_test_results
        VALUES (
            11,
            'Application deletion CASCADE',
            '00000',
            '00000',
            'PASS',
            FORMAT(
                '%s related history records deleted',
                history_count
            )
        );

        RAISE NOTICE
            'PASS: Application deletion CASCADE';


    EXCEPTION

        WHEN OTHERS THEN

            GET STACKED DIAGNOSTICS
                actual_state = RETURNED_SQLSTATE,
                actual_message = MESSAGE_TEXT;

            INSERT INTO constraint_test_results
            VALUES (
                11,
                'Application deletion CASCADE',
                '00000',
                actual_state,
                'FAIL',
                actual_message
            );

            RAISE NOTICE
                'FAIL: Application deletion CASCADE';

    END;

END;
$$;

-- ============================================
-- DETAILED TEST RESULTS
-- ============================================

SELECT test_id,
       test_name,
       expected_sqlstate,
       actual_sqlstate,
       result,
       details
FROM constraint_test_results
ORDER BY test_id;

-- ============================================
-- TEST SUMMARY
-- ============================================

SELECT COUNT(*) AS total_tests,
       COUNT(*) FILTER (
                        WHERE result = 'PASS') AS passed,
       COUNT(*) FILTER (
                        WHERE result = 'FAIL') AS failed,
       ROUND(100.0 * COUNT(*) FILTER (
                                      WHERE result = 'PASS') / NULLIF(COUNT(*), 0), 2) AS pass_percentage
FROM constraint_test_results;

-- ============================================
-- RESTORE ORIGINAL DATA
-- ============================================

ROLLBACK;