-- Apply exclusively to a clean disposable PostgreSQL test instance.
-- Minimal database contract normally provided by Supabase Auth.
create role anon nologin;
create role authenticated nologin;
create schema auth;
create table auth.users (id uuid primary key);
