-- Run as postgres after creating atlasapp and the svc-web login (P3-S2).
\set ON_ERROR_STOP on
\connect atlasapp
BEGIN;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
CREATE TABLE app_user (
  id            serial PRIMARY KEY,
  username      text UNIQUE NOT NULL,
  password_hash text NOT NULL CHECK (password_hash ~ '^[$]2b[$]12[$][./A-Za-z0-9]{53}$'),
  role          text NOT NULL DEFAULT 'agent',
  created_at    timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE customer (
  id           serial PRIMARY KEY,
  full_name    text NOT NULL,
  email        text NOT NULL,
  phone        text,
  national_id  text NOT NULL,
  card_number  text NOT NULL,
  city         text,
  created_at   timestamptz NOT NULL DEFAULT now()
);
GRANT CONNECT ON DATABASE atlasapp TO "svc-web";
GRANT USAGE ON SCHEMA public TO "svc-web";
GRANT SELECT, INSERT, UPDATE ON app_user, customer TO "svc-web";
GRANT USAGE ON SEQUENCE app_user_id_seq, customer_id_seq TO "svc-web";
COMMIT;
