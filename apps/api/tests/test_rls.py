import json
import os
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.types.json import Jsonb
from rasaischolar.main import app

FIXTURES = Path(__file__).resolve().parents[3] / "tests" / "fixtures"


@pytest.fixture
def seeded_database():
    url = os.environ.get("RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set a disposable database URL to run PostgreSQL ownership tests")

    owners = [uuid4(), uuid4()]
    profiles = json.loads((FIXTURES / "profiles.json").read_text(encoding="utf-8"))
    conn = psycopg.connect(url)
    try:
        revisions = []
        for owner, profile in zip(owners, profiles, strict=True):
            conn.execute("INSERT INTO auth.users (id) VALUES (%s)", (owner,))
            conn.execute("SET LOCAL ROLE rs_api")
            conn.execute("SELECT set_config('rs.owner_id', %s, true)", (str(owner),))
            conn.execute(
                "INSERT INTO rs_private.account (owner_id, consent_version) VALUES (%s, 'fixture')",
                (owner,),
            )
            revision = conn.execute(
                """
                INSERT INTO rs_private.profile_revision (owner_id, revision_number, facts)
                VALUES (%s, 1, %s) RETURNING id
                """,
                (owner, Jsonb(profile)),
            ).fetchone()[0]
            conn.execute(
                "UPDATE rs_private.account SET current_revision_id = %s WHERE owner_id = %s",
                (revision, owner),
            )
            revisions.append(revision)
            conn.execute("RESET ROLE")
        yield conn, owners, revisions
    finally:
        conn.rollback()
        conn.close()


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_data_api_roles_cannot_read_private_schema(seeded_database, role):
    conn, _, _ = seeded_database
    conn.execute(sql.SQL("SET LOCAL ROLE {}").format(sql.Identifier(role)))
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute("SELECT owner_id FROM rs_private.account")


@pytest.mark.parametrize("owner_index", [0, 1])
def test_api_owner_visibility_and_foreign_update(seeded_database, owner_index):
    conn, owners, revisions = seeded_database
    own, other = owners[owner_index], owners[1 - owner_index]
    conn.execute("SET LOCAL ROLE rs_api")
    conn.execute("SELECT set_config('rs.owner_id', %s, true)", (str(own),))

    assert conn.execute("SELECT owner_id FROM rs_private.account").fetchall() == [(own,)]
    assert conn.execute("SELECT id FROM rs_private.profile_revision").fetchall() == [(revisions[owner_index],)]
    assert conn.execute(
        "UPDATE rs_private.account SET consent_version='wrong' WHERE owner_id = %s",
        (other,),
    ).rowcount == 0
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute(
            "INSERT INTO rs_private.profile_revision (owner_id, revision_number, facts) VALUES (%s, 2, '{}')",
            (other,),
        )


def test_missing_identity_sees_nothing(seeded_database):
    conn, _, _ = seeded_database
    conn.execute("SET LOCAL ROLE rs_api")
    conn.execute("SELECT set_config('rs.owner_id', '', true)")
    assert conn.execute("SELECT owner_id FROM rs_private.account").fetchall() == []
    assert conn.execute("SELECT id FROM rs_private.profile_revision").fetchall() == []


def test_revision_is_append_only_for_api_role(seeded_database):
    conn, owners, _ = seeded_database
    conn.execute("SET LOCAL ROLE rs_api")
    conn.execute("SELECT set_config('rs.owner_id', %s, true)", (str(owners[0]),))
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute("UPDATE rs_private.profile_revision SET facts = '{}'")


def test_revision_pointer_cannot_reference_another_owner(seeded_database):
    conn, owners, revisions = seeded_database
    conn.execute("SET CONSTRAINTS ALL IMMEDIATE")
    conn.execute("SET LOCAL ROLE rs_api")
    conn.execute("SELECT set_config('rs.owner_id', %s, true)", (str(owners[0]),))
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute(
            "UPDATE rs_private.account SET current_revision_id = %s WHERE owner_id = %s",
            (revisions[1], owners[0]),
        )


def test_deleting_owner_cannot_read_insert_or_unfence(seeded_database):
    conn, owners, _ = seeded_database
    conn.execute("SET LOCAL ROLE rs_api")
    conn.execute("SELECT set_config('rs.owner_id', %s, true)", (str(owners[0]),))
    assert conn.execute("UPDATE rs_private.account SET deleting_at=now()").rowcount == 1
    assert conn.execute("SELECT id FROM rs_private.profile_revision").fetchall() == []
    assert conn.execute("UPDATE rs_private.account SET deleting_at=NULL").rowcount == 0
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        conn.execute(
            "INSERT INTO rs_private.profile_revision (owner_id,revision_number,facts) VALUES (%s,2,'{}')",
            (owners[0],),
        )


def test_readiness_with_disposable_schema():
    if not os.environ.get("RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL"):
        pytest.skip("Requires the isolated PostgreSQL fixture and rs_api runtime connection")
    with TestClient(app) as client:
        response = client.get("/ready")
    assert response.status_code == 200, response.json()
    assert response.json() == {"status": "ready", "code": None}
