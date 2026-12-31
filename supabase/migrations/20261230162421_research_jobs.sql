-- Single writer queue. Neither login owns any table or bypasses RLS.
create role rs_worker nologin noinherit nobypassrls;
create role rs_dispatch nologin noinherit nobypassrls;
grant usage on schema rs_private to rs_worker, rs_dispatch;

create table rs_private.preferences (
    owner_id uuid primary key references rs_private.account on delete cascade,
    objective jsonb not null check (jsonb_typeof(objective)='object'),
    updated_at timestamptz not null default now()
);
create table rs_private.job (
    id uuid primary key default gen_random_uuid(),
    thread_id text generated always as (id::text) stored unique,
    kind text not null check (kind in ('research','outreach')),
    owner_id uuid not null references rs_private.account on delete cascade,
    revision_id uuid not null,
    revision_number integer not null,
    objective jsonb not null,
    request_key uuid not null,
    payload jsonb not null,
    source_id uuid,
    retry_of uuid unique,
    queued_at timestamptz not null default clock_timestamp(),
    deadline timestamptz not null,
    started_at timestamptz,
    finished_at timestamptz,
    generation integer not null default 0,
    lease_until timestamptz,
    next_attempt timestamptz not null default now(),
    state text not null default 'queued' check (state in ('queued','running','cancelled','partial','failed','completed')),
    stage text not null default 'queued',
    budget jsonb not null,
    results jsonb not null default '[]' check (jsonb_array_length(results)<=10),
    items jsonb not null default '[]' check (jsonb_array_length(items)<=5),
    error_code text,
    unique(owner_id,id),
    unique(owner_id,kind,request_key),
    foreign key(owner_id,revision_id) references rs_private.profile_revision(owner_id,id) on delete cascade,
    foreign key(owner_id,source_id) references rs_private.job(owner_id,id) on delete cascade,
    foreign key(owner_id,retry_of) references rs_private.job(owner_id,id) on delete cascade,
    check ((kind='research')=(source_id is null)),
    check ((state in ('queued','running'))=(finished_at is null))
);
create unique index job_single_lease on rs_private.job ((1)) where state='running';
create index job_claim on rs_private.job(next_attempt,queued_at) where state='queued';
create index job_history on rs_private.job(owner_id,kind,queued_at desc,id desc);
create index job_revision on rs_private.job(owner_id,revision_id);
create index job_source on rs_private.job(owner_id,source_id);
create table rs_private.step (
    owner_id uuid not null,
    job_id uuid not null,
    seq integer not null check (seq>0),
    stage text not null,
    tool text,
    purpose_code text not null,
    outcome text not null,
    counts jsonb not null,
    started_at timestamptz not null,
    finished_at timestamptz not null,
    elapsed_ms integer not null check (elapsed_ms>=0),
    error_code text,
    attempts integer not null,
    budget jsonb not null,
    primary key(job_id,seq),
    foreign key(owner_id,job_id) references rs_private.job(owner_id,id) on delete cascade
);
create index step_owner on rs_private.step(owner_id,job_id);
create table rs_private.command (
    owner_id uuid not null,
    request_key uuid not null,
    job_id uuid not null,
    action text not null check (action in ('cancel','retry')),
    result_id uuid not null,
    primary key(owner_id,request_key),
    foreign key(owner_id,job_id) references rs_private.job(owner_id,id) on delete cascade,
    foreign key(owner_id,result_id) references rs_private.job(owner_id,id) on delete cascade
);
create index command_job on rs_private.command(owner_id,job_id);
create index command_result on rs_private.command(owner_id,result_id);

grant select, insert, update on rs_private.preferences to rs_api;
grant select, insert on rs_private.job, rs_private.command to rs_api;
grant update(state,stage,finished_at,items,lease_until) on rs_private.job to rs_api;
grant select, insert on rs_private.step to rs_api, rs_worker;
grant select, update(stage,state,budget,results,items,error_code,finished_at,next_attempt,lease_until)
    on rs_private.job to rs_worker;
grant select on rs_private.account, rs_private.profile_revision to rs_worker;
create policy worker_account on rs_private.account for select to rs_worker
    using(owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid and deleting_at is null);
create policy worker_revision on rs_private.profile_revision for select to rs_worker
    using(owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid
        and exists(select 1 from rs_private.account a where a.owner_id=profile_revision.owner_id));
do $$
declare rel text;
begin
  foreach rel in array array['job','step','command','preferences'] loop
    execute format('alter table rs_private.%I enable row level security',rel);
    execute format('alter table rs_private.%I force row level security',rel);
    execute format($policy$
      create policy owned on rs_private.%1$I for all to rs_api, rs_worker
      using (owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid
        and exists (select 1 from rs_private.account a where a.owner_id=%1$I.owner_id and a.deleting_at is null))
      with check (owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid
        and exists (select 1 from rs_private.account a where a.owner_id=%1$I.owner_id and a.deleting_at is null))
    $policy$,rel);
  end loop;
end $$;

-- Fixed routine exposes only a lease tuple. The non-login dispatcher has no payload grants.
grant select(id,owner_id,generation,state,queued_at,started_at,lease_until,next_attempt),
      update(generation,state,started_at,lease_until) on rs_private.job to rs_dispatch;
grant select(owner_id,deleting_at) on rs_private.account to rs_dispatch;
create policy queue_account on rs_private.account for select to rs_dispatch using(deleting_at is null);
create policy queue_read on rs_private.job for select to rs_dispatch using(true);
create policy queue_claim on rs_private.job for update to rs_dispatch
    using (state in ('running','queued')) with check(state='running');
create function rs_private.claim() returns table(job_id uuid, subject uuid, epoch integer)
language plpgsql security definer set search_path=pg_catalog as $$
begin
  if not pg_try_advisory_xact_lock(30065401) then return; end if;
  return query
  update rs_private.job j set generation=j.generation+1, state='running',
    started_at=coalesce(j.started_at,clock_timestamp()), lease_until=clock_timestamp()+interval '60 seconds'
  where j.id=(
    select q.id from rs_private.job q
    join rs_private.account a on q.owner_id=a.owner_id
    where a.deleting_at is null and (
      (q.state='running' and q.lease_until<=clock_timestamp()) or
      (q.state='queued' and q.next_attempt<=clock_timestamp()
        and not exists(select 1 from rs_private.job r where r.state='running')))
    order by q.queued_at,q.id limit 1 for update of q skip locked
  )
  returning j.id,j.owner_id,j.generation;
end $$;
revoke all on function rs_private.claim() from public;
grant create on schema rs_private to rs_dispatch;
alter function rs_private.claim() owner to rs_dispatch;
revoke create on schema rs_private from rs_dispatch;
grant execute on function rs_private.claim() to rs_worker;

-- PostgresSaver 3.3.1 layout (versions 0..9), isolated from the application API.
-- On a clean schema the thread-first primary keys cover thread lookups.
create schema rs_graph;
revoke all on schema rs_graph from public, anon, authenticated, rs_api;
grant usage on schema rs_graph to rs_worker;
create table rs_graph.checkpoint_migrations(v integer primary key);
insert into rs_graph.checkpoint_migrations select generate_series(0,9);
create table rs_graph.checkpoints (
 thread_id text not null references rs_private.job(thread_id) on delete cascade,
 checkpoint_ns text not null default '', checkpoint_id text not null,
 parent_checkpoint_id text, type text, checkpoint jsonb not null,
 metadata jsonb not null default '{}', primary key(thread_id,checkpoint_ns,checkpoint_id)
);
create table rs_graph.checkpoint_blobs (
 thread_id text not null references rs_private.job(thread_id) on delete cascade,
 checkpoint_ns text not null default '', channel text not null, version text not null,
 type text not null, blob bytea, primary key(thread_id,checkpoint_ns,channel,version)
);
create table rs_graph.checkpoint_writes (
 thread_id text not null references rs_private.job(thread_id) on delete cascade,
 checkpoint_ns text not null default '', checkpoint_id text not null,
 task_id text not null, idx integer not null, channel text not null, type text not null,
 blob bytea not null, task_path text not null default '',
 primary key(thread_id,checkpoint_ns,checkpoint_id,task_id,idx)
);
do $$
declare rel text;
begin
  foreach rel in array array['checkpoints','checkpoint_writes','checkpoint_blobs'] loop
    execute format('grant select,insert,update on rs_graph.%I to rs_worker',rel);
    execute format('alter table rs_graph.%I enable row level security',rel);
    execute format('alter table rs_graph.%I force row level security',rel);
    execute format($policy$
      create policy leased_thread on rs_graph.%1$I for all to rs_worker
      using (thread_id=(select current_setting('rs.thread_id',true))
        and exists(select 1 from rs_private.job j where j.thread_id=%1$I.thread_id
            and j.state='running' and j.lease_until > clock_timestamp()
            and j.generation::text=current_setting('rs.epoch',true)))
      with check (thread_id=(select current_setting('rs.thread_id',true))
        and exists(select 1 from rs_private.job j where j.thread_id=%1$I.thread_id
            and j.state='running' and j.lease_until > clock_timestamp()
            and j.generation::text=current_setting('rs.epoch',true)))
    $policy$,rel);
  end loop;
end $$;
