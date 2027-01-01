-- Selection is a draft shortlist preference, never a grant or a queued email.
-- The existing forced owner policies and account/revision deletion cascade apply.
alter table rs_private.job add column selection uuid[] not null default '{}'
    check (cardinality(selection) <= 5 and
        (cardinality(selection)=0 or
         (kind='research' and mode='live' and state in ('partial','completed'))));
grant update(selection) on rs_private.job to rs_api;

alter table rs_private.public_read drop constraint public_read_tool_check;
alter table rs_private.public_read add constraint public_read_tool_check
    check (tool in ('W01','W02','W03'));
