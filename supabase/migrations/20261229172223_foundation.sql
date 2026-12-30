-- Auth owns identities. The API role is a non-owner with no Data API grants.
create role rs_api nologin noinherit nobypassrls;
create schema rs_private;
revoke all on schema rs_private from public, anon, authenticated;
grant usage on schema rs_private to rs_api;

create table rs_private.account (
    owner_id uuid primary key references auth.users (id) on delete cascade,
    consent_version text not null check (length(consent_version) between 1 and 64),
    consented_at timestamptz not null default now(),
    adult_attested_at timestamptz not null default now(),
    current_revision_id uuid,
    created_at timestamptz not null default now()
);

create table rs_private.profile_revision (
    id uuid primary key default gen_random_uuid(),
    owner_id uuid not null references rs_private.account (owner_id) on delete cascade,
    revision_number integer not null check (revision_number > 0),
    facts jsonb not null check (jsonb_typeof(facts) = 'object'),
    provenance jsonb not null default '{}' check (jsonb_typeof(provenance) = 'object'),
    schema_version integer not null default 1 check (schema_version > 0),
    confirmed_at timestamptz not null default now(),
    unique (owner_id, id),
    unique (owner_id, revision_number)
);

alter table rs_private.account add constraint account_current_revision_fk
    foreign key (owner_id, current_revision_id)
    references rs_private.profile_revision (owner_id, id)
    deferrable initially deferred;

revoke all on all tables in schema rs_private from public, anon, authenticated;

grant select, insert on rs_private.account to rs_api;
grant update (consent_version, consented_at, adult_attested_at, current_revision_id)
    on rs_private.account to rs_api;
grant select, insert on rs_private.profile_revision to rs_api;

alter table rs_private.account enable row level security;
alter table rs_private.profile_revision enable row level security;

-- Set rs.owner_id transaction-locally only after verifying the caller in FastAPI.
-- Unset and reset settings both deny access. No direct browser access to the role.
create policy account_read on rs_private.account for select to rs_api
    using (owner_id = (select nullif(current_setting('rs.owner_id', true), '')::uuid));
create policy account_insert on rs_private.account for insert to rs_api
    with check (owner_id = (select nullif(current_setting('rs.owner_id', true), '')::uuid));
create policy account_update on rs_private.account for update to rs_api
    using (owner_id = (select nullif(current_setting('rs.owner_id', true), '')::uuid))
    with check (owner_id = (select nullif(current_setting('rs.owner_id', true), '')::uuid));
create policy revision_read on rs_private.profile_revision for select to rs_api
    using (owner_id = (select nullif(current_setting('rs.owner_id', true), '')::uuid));
create policy revision_insert on rs_private.profile_revision for insert to rs_api
    with check (owner_id = (select nullif(current_setting('rs.owner_id', true), '')::uuid));
