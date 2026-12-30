-- Preserve any earlier revisions. Only new confirmations use request keys.
alter table rs_private.profile_revision
  add column request_key uuid,
  add column base_revision_id uuid,
  add constraint revision_request unique (owner_id, request_key),
  add constraint revision_base foreign key (owner_id, base_revision_id)
    references rs_private.profile_revision(owner_id, id);
create index revision_base_idx on rs_private.profile_revision(owner_id, base_revision_id);
alter table rs_private.account add column deleting_at timestamptz;
grant update (deleting_at) on rs_private.account to rs_api;
-- Prevent un-fencing the account or changing profile state once deletion starts.
create policy deletion_fence on rs_private.account as restrictive for update to rs_api
  using (deleting_at is null) with check (true);
create policy live_profile_read on rs_private.profile_revision as restrictive for select to rs_api
  using (exists (select 1 from rs_private.account a
                 where a.owner_id = profile_revision.owner_id and a.deleting_at is null));
create policy live_profile_insert on rs_private.profile_revision as restrictive for insert to rs_api
  with check (exists (select 1 from rs_private.account a
                      where a.owner_id = profile_revision.owner_id and a.deleting_at is null));

-- Hoist only current_setting into an uncorrelated scalar init plan.
-- Preserve default-deny behavior for both missing and reset local settings.
alter policy account_read on rs_private.account using (owner_id = nullif((select current_setting('rs.owner_id', true)), '')::uuid);
alter policy account_insert on rs_private.account with check (owner_id = nullif((select current_setting('rs.owner_id', true)), '')::uuid);
alter policy account_update on rs_private.account
  using (owner_id = nullif((select current_setting('rs.owner_id', true)), '')::uuid)
  with check (owner_id = nullif((select current_setting('rs.owner_id', true)), '')::uuid);
alter policy revision_read on rs_private.profile_revision using (owner_id = nullif((select current_setting('rs.owner_id', true)), '')::uuid);
alter policy revision_insert on rs_private.profile_revision with check (owner_id = nullif((select current_setting('rs.owner_id', true)), '')::uuid);
