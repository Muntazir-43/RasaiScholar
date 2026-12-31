-- Only the leased worker may write a public read reservation or its receipt.
alter table rs_private.job add column mode text not null default 'fixture'
    check (mode in ('fixture','live') and (mode='fixture' or kind='research'));
create table rs_private.public_read (
    owner_id uuid not null,
    job_id uuid not null,
    operation_id uuid not null,
    attempt smallint not null check (attempt between 1 and 3),
    request_id uuid primary key,
    tool text not null check (tool in ('W01','W02')),
    query_key jsonb not null,
    reserved_at timestamptz not null default clock_timestamp(),
    finished_at timestamptz,
    receipt jsonb,
    unique(job_id,operation_id,attempt),
    foreign key(owner_id,job_id) references rs_private.job(owner_id,id) on delete cascade,
    check ((receipt is null)=(finished_at is null))
);
create index public_read_owner on rs_private.public_read(owner_id,job_id);
create index public_read_cache on rs_private.public_read(owner_id,tool,finished_at desc)
    where receipt is not null;
alter table rs_private.public_read enable row level security;
alter table rs_private.public_read force row level security;
grant select,insert,update(receipt,finished_at) on rs_private.public_read to rs_worker;
create policy scoped_read on rs_private.public_read for select to rs_worker
    using(owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid
        and exists(select 1 from rs_private.job j where j.id=public_read.job_id));
create policy reserve on rs_private.public_read for insert to rs_worker
    with check (exists(select 1 from rs_private.job j where j.id=public_read.job_id
        and j.thread_id=(select current_setting('rs.thread_id',true)) and j.mode='live'
        and j.state='running' and j.lease_until>clock_timestamp()
        and j.generation::text=(select current_setting('rs.epoch',true))));
create policy complete on rs_private.public_read for update to rs_worker
    using (receipt is null and exists(select 1 from rs_private.job j where j.id=public_read.job_id
        and j.thread_id=(select current_setting('rs.thread_id',true))
        and j.state='running' and j.lease_until>clock_timestamp()
        and j.generation::text=(select current_setting('rs.epoch',true))))
    with check (receipt is not null and owner_id=nullif((select current_setting('rs.owner_id',true)),'')::uuid);
