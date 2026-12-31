from contextlib import contextmanager
from uuid import UUID

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .models import Confirmation, POLICY
from .security import fail


@contextmanager
def transaction(settings, owner: UUID):
    with psycopg.connect(settings.database_url.get_secret_value(), row_factory=dict_row,
                         connect_timeout=3,
                         options=f"-c statement_timeout={settings.statement_timeout_ms}") as conn:
        conn.execute("SELECT set_config('rs.owner_id', %s, true)", (str(owner),))
        yield conn


def account(db, owner, *, lock=False, require=True):
    query = """SELECT consent_version, consented_at, current_revision_id,
                      deleting_at IS NOT NULL AS deleting
               FROM rs_private.account WHERE owner_id = %s"""
    row = db.execute(query + (" FOR UPDATE" if lock else ""), (owner,)).fetchone()
    if require:
        if not row or row["consent_version"] != POLICY:
            fail(403, "CONSENT_REQUIRED")
        if row["deleting"]:
            fail(403, "DELETION_PENDING")
    return row


def fence_deletion(db, owner: UUID):
    # Lock in admission order. Release the global worker slot even if upstream
    # Auth deletion fails and this account must remain fenced for a retry.
    account(db, owner, lock=True, require=False)
    db.execute("""UPDATE rs_private.job
                  SET state='cancelled', stage='cancelled', finished_at=clock_timestamp(),
                      lease_until=null, items='[]'
                  WHERE owner_id=%s AND state IN ('running','queued')""", (owner,))
    db.execute("""UPDATE rs_private.account SET deleting_at=now()
                  WHERE owner_id=%s AND deleting_at IS NULL""", (owner,))


def require_current_profile(db, owner: UUID, revision: UUID | None):
    # Hold the account lock through job admission.
    current = account(db, owner, lock=True)["current_revision_id"]
    if not current or current != revision:
        fail(409, "CONFIRMED_PROFILE_REQUIRED")
    return current


def revision(db, owner, identifier):
    row = db.execute("""SELECT id, revision_number, confirmed_at, facts, provenance
                        FROM rs_private.profile_revision WHERE owner_id=%s AND id=%s""",
                     (owner, identifier)).fetchone()
    if not row:
        fail(404, "REVISION_NOT_FOUND")
    return row


def confirm(db, owner, body: Confirmation, key: UUID):
    current = account(db, owner, lock=True)["current_revision_id"]
    facts = body.facts.model_dump()
    prior = db.execute("""SELECT id, base_revision_id, facts, provenance
                          FROM rs_private.profile_revision WHERE owner_id=%s AND request_key=%s""",
                       (owner, key)).fetchone()
    if prior:
        if (prior["facts"] != facts or prior["provenance"] != body.origins
                or prior["base_revision_id"] != body.base_revision_id):
            fail(409, "KEY_REUSED")
        return revision(db, owner, prior["id"])
    if current != body.base_revision_id:
        fail(409, "STALE_REVISION")
    number = revision(db, owner, current)["revision_number"] + 1 if current else 1
    identifier = db.execute("""INSERT INTO rs_private.profile_revision
        (owner_id, revision_number, facts, provenance, request_key, base_revision_id)
        VALUES (%s,%s,%s,%s,%s,%s) RETURNING id""",
        (owner, number, Jsonb(facts), Jsonb(body.origins), key, current)).fetchone()["id"]
    db.execute("UPDATE rs_private.account SET current_revision_id=%s WHERE owner_id=%s",
               (identifier, owner))
    return revision(db, owner, identifier)
