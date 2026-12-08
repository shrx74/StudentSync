BEGIN;

ALTER TABLE users
ADD COLUMN IF NOT EXISTS password_hash TEXT;

CREATE UNIQUE INDEX IF NOT EXISTS users_email_normalized_idx
ON users (LOWER(TRIM(email)));

UPDATE users
SET email = LOWER(TRIM(email))
WHERE email <> LOWER(TRIM(email));

COMMIT;