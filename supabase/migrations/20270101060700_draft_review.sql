-- Application and worker have separate grants. No browser database access.
-- The previous two-column check has a PostgreSQL-generated name.
do $$
declare former name;
begin
 select c.conname into strict former from pg_catalog.pg_constraint c
 where c.conrelid='rs_private.job'::regclass and c.contype='c' and cardinality(c.conkey)=2
   and (select a.attnum from pg_catalog.pg_attribute a
        where a.attrelid=c.conrelid and a.attname='mode')=any(c.conkey);
 execute format('alter table rs_private.job drop constraint %I',former);
end $$;
alter table rs_private.job add constraint job_mode_check check(mode in ('fixture','live'));

create table rs_private.oauth_attempt (
 owner_id uuid primary key references rs_private.account on delete cascade,
 session_id uuid not null, state_hash bytea not null unique,
 verifier bytea not null, expires timestamptz not null
);
create table rs_private.mailbox (
 owner_id uuid primary key references rs_private.account on delete cascade,
 version uuid not null unique, subject_hash bytea unique not null,
 label text not null, secret bytea not null,
 revoking boolean not null default false
);
create table rs_private.review (
 owner_id uuid not null, run_id uuid not null, revision_id uuid not null,
 match_id uuid not null, id uuid primary key, content bytea not null,
 regenerated boolean not null default false,
 expires timestamptz not null, unique(owner_id,run_id,match_id),
 foreign key(owner_id,run_id) references rs_private.job(owner_id,id) on delete cascade,
 foreign key(owner_id,revision_id) references rs_private.profile_revision(owner_id,id) on delete cascade
);
create index review_revision on rs_private.review(owner_id,revision_id);
create table rs_private.draft_guard (
 owner_id uuid not null, job_id uuid not null, item_id uuid primary key,
 professor text not null, revision_id uuid not null,
 mailbox uuid not null, approval uuid not null unique, approved_content bytea not null,
 challenge uuid unique, consumed_at timestamptz, provider_id text, created_at timestamptz,
 released boolean not null default false,
 foreign key(owner_id,job_id) references rs_private.job(owner_id,id) on delete cascade,
 foreign key(owner_id,revision_id) references rs_private.profile_revision(owner_id,id) on delete cascade,
 unique(mailbox,provider_id),
 check((provider_id is null)=(created_at is null)),
 check(not released or consumed_at is null)
);
create unique index one_draft on rs_private.draft_guard(owner_id,revision_id,professor) where not released;
create index draft_job on rs_private.draft_guard(owner_id,job_id);
create index draft_revision on rs_private.draft_guard(owner_id,revision_id);
do $$
declare rel text;
begin
 foreach rel in array array['oauth_attempt','mailbox','review','draft_guard'] loop
  execute format('alter table rs_private.%I enable row level security',rel);
  execute format('alter table rs_private.%I force row level security',rel);
  execute format($p$create policy owned on rs_private.%1$I for all to rs_api,rs_worker
    using(owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid
       and exists(select 1 from rs_private.account a where a.owner_id=%1$I.owner_id and a.deleting_at is null))$p$,rel);
 end loop;
end $$;
grant select,insert,update,delete on rs_private.oauth_attempt,rs_private.mailbox,rs_private.review to rs_api;
grant select,insert,update(released) on rs_private.draft_guard to rs_api;
grant select,update(secret,revoking) on rs_private.mailbox to rs_worker;
grant select,update(challenge,consumed_at,provider_id,created_at,released) on rs_private.draft_guard to rs_worker;
