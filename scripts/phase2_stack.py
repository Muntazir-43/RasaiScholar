"""Run a loopback-only disposable Supabase Auth + PostgreSQL + API stack.

No Docker, hosted project, existing data directory, or production credentials.
Use the same pinned Auth release and CLI documented in README.
"""
import argparse
import contextlib
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import time

import httpx
import jwt
import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
AUTH = "http://127.0.0.1:9999"
API = "http://127.0.0.1:8000"
DB = "127.0.0.1:54326/postgres?sslmode=disable"
# Only pass platform settings to children, never inherit user credentials.
MAIL = {}
ENV = {k: v for k, v in os.environ.items() if k.upper() in {
    "PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA",
    "APPDATA", "PATHEXT", "COMSPEC", "PROGRAMFILES", "HOMEDRIVE", "HOMEPATH",
}}
ENV.update(SUPABASE_TELEMETRY_DISABLED="1", NEXT_TELEMETRY_DISABLED="1",
           PYTHONUTF8="1", NO_PROXY="127.0.0.1,localhost")


def wait_ready(proc, url):
    for _ in range(120):
        if proc.poll() is not None:
            raise RuntimeError(f"Local service exited before {url} became ready")
        try:
            if httpx.get(url, timeout=1, trust_env=False).is_success:
                return
        except httpx.TransportError:
            pass
        time.sleep(.25)
    raise RuntimeError(f"Timed out waiting for {url}")


@contextlib.contextmanager
def service(command, env, cwd, url, quiet=False):
    # Suppress native Auth logs, which can include email and session metadata.
    out = subprocess.DEVNULL if quiet else None
    proc = subprocess.Popen(command, env=env, cwd=cwd, stdout=out, stderr=out)
    try:
        wait_ready(proc, url)
        yield
    finally:
        proc.terminate()
        proc.wait(timeout=10)


@contextlib.contextmanager
def scratch(cache):
    # initdb runs with a restricted token on Windows. Inherit workspace ACLs.
    root = cache / ("phase2-" + secrets.token_hex(12))
    root.mkdir()
    try:
        yield root
    finally:
        if root.resolve().parent == cache.resolve() and not root.is_symlink():
            shutil.rmtree(root)


def run(args):
    if args.live and args.mode not in ("serve","dev"):
        raise ValueError("Use serve or dev for explicitly approved public reads")
    if args.live:
        ENV["RS_LIVE_ENABLED"]="1"
    if args.gmail:
        if args.mode!="serve" or not args.live:
            raise ValueError("Use serve --live for controlled Gmail testing")
        # Inject into backend processes only, never npm, Postgres or Auth.
        MAIL.update(RS_GMAIL_ENABLED="1",RS_MAIL_KEY_V1=secrets.token_hex(32),
                    RS_DRAFT_TARGET="self" if args.self_test else "off")
        if args.self_test:
            MAIL["RS_TEST_SLOT"]=str(ROOT/"private"/"controlled-draft.claim")
    import socket
    for port in (9999, 54326, 8000):
        with socket.socket() as test:
            test.bind(("127.0.0.1", port))
    pg = args.postgres.resolve()
    cli = args.cli.resolve()
    auth = args.auth.resolve()
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    for binary in (pg / "initdb.exe", pg / "pg_ctl.exe", cli, auth):
        if not binary.is_file():
            raise FileNotFoundError(binary)
    with scratch(cache) as root:
        base = Path(root)
        password = secrets.token_hex(24)
        auth_password = secrets.token_hex(24)
        app_password = secrets.token_hex(24)
        worker_password = secrets.token_hex(24)
        signing = secrets.token_hex(48)
        pw = base / "bootstrap"
        pw.write_text(password, encoding="ascii")
        data = base / "pg"
        subprocess.run([pg / "initdb.exe", "-D", data, "-U", "postgres", "--no-locale",
                        "--encoding=UTF8", "--auth=scram-sha-256", f"--pwfile={pw}"],
                       check=True, env=ENV, stdout=subprocess.DEVNULL)
        pw.unlink()
        ctl = [pg / "pg_ctl.exe", "-D", data, "-w"]
        # Avoid persisting failed queries or bound values in Postgres diagnostics.
        subprocess.run([*ctl, "-l", base / "postgres.log", "-o",
                        "-h 127.0.0.1 -p 54326 -c log_min_error_statement=panic -c log_statement=none",
                        "start"], env=ENV, check=True)
        try:
            admin_url = "postgresql://postgres@" + DB
            with psycopg.connect(admin_url, password=password) as conn:
                conn.execute("create role anon nologin")
                conn.execute("create role authenticated nologin")
                conn.execute("create role service_role nologin")
                conn.execute(sql.SQL("create role supabase_auth_admin login password {}")
                             .format(sql.Literal(auth_password)))
                conn.execute("create schema auth authorization supabase_auth_admin")
                conn.execute("alter role supabase_auth_admin set search_path = auth, public")

            auth_env = dict(ENV, GOTRUE_DB_DRIVER="postgres", DB_NAMESPACE="auth",
                            DATABASE_URL=f"postgresql://supabase_auth_admin:{auth_password}@{DB}",
                            API_EXTERNAL_URL=AUTH, GOTRUE_API_HOST="127.0.0.1", PORT="9999",
                            GOTRUE_SITE_URL="http://127.0.0.1:3000", GOTRUE_JWT_SECRET=signing,
                            GOTRUE_JWT_ISSUER=AUTH, GOTRUE_JWT_DEFAULT_GROUP_NAME="authenticated",
                            GOTRUE_JWT_AUD="authenticated", GOTRUE_JWT_ADMIN_ROLES="service_role",
                            GOTRUE_JWT_EXP="900", GOTRUE_PASSWORD_MIN_LENGTH="10",
                            GOTRUE_EXTERNAL_EMAIL_ENABLED="true", GOTRUE_MAILER_AUTOCONFIRM="true",
                            GOTRUE_RATE_LIMIT_TOKEN_REFRESH="500", GOTRUE_LOG_LEVEL="error")
            with service([auth], auth_env, base, AUTH + "/health", quiet=True):
                print("Real Supabase Auth ready", flush=True)
                admin = dict(ENV, PGPASSWORD=password)
                for verb in ("up", "up", "list"):
                    subprocess.run([cli, "migration", verb, "--remote=" + admin_url, "--yes"],
                                   check=True, cwd=ROOT, env=admin)
                if args.advisors:
                    subprocess.run([cli, "db", "advisors", "--remote=" + admin_url],
                                   cwd=ROOT, env=admin, check=False)
                with psycopg.connect(admin_url, password=password) as conn:
                    conn.execute(sql.SQL("alter role rs_api login password {}")
                                 .format(sql.Literal(app_password)))
                    conn.execute(sql.SQL("alter role rs_worker login password {}")
                                 .format(sql.Literal(worker_password)))
                worker_url = f"postgresql://rs_worker:{worker_password}@{DB}"
                api_env = dict(ENV, **MAIL, RASAISCHOLAR_AUTH_URL=AUTH,
                               RASAISCHOLAR_JWT_SECRET=signing,
                               RASAISCHOLAR_ADMIN_TOKEN=jwt.encode({
                                   "role": "service_role", "iss": AUTH,
                                   "exp": int(time.time()) + 86400}, signing, algorithm="HS256"),
                               RASAISCHOLAR_DATABASE_URL=f"postgresql://rs_api:{app_password}@{DB}")
                api = ROOT / "apps/api"
                web = ROOT / "apps/web"
                with service([sys.executable, "-m", "uvicorn", "rasaischolar.main:app",
                              "--host", "127.0.0.1", "--port", "8000", "--no-access-log"],
                             api_env, api, API + "/ready"):
                    print("Private API ready", flush=True)
                    if args.mode in ("test", "pytest"):
                        subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=api,
                                       env=dict(api_env, PGPASSWORD=password, RS_WORKER_URL=worker_url, RS_PHASE2_DISPOSABLE='1',
                                                RASAISCHOLAR_DISPOSABLE_TEST_DATABASE_URL=admin_url),
                                       check=True)
                    with contextlib.ExitStack() as services:
                        if args.mode != "pytest":
                            services.enter_context(worker_process(api, worker_url))
                        if args.gmail and args.self_test:
                            # Nonidentifying observation for the disposable two-tester exercise.
                            last = None
                            while not (base / "stop").exists():
                                with psycopg.connect(admin_url, password=password) as audit:
                                    counts = audit.execute("""
                                      select (select count(*) from rs_private.mailbox where not revoking),
                                      (select count(*) from rs_private.oauth_attempt where expires>now()),
                                      (select count(*) from rs_private.review),
                                      count(*),count(consumed_at),count(provider_id),
                                      count(*) filter(where provider_id is not null and exists(
                                         select 1 from rs_private.mailbox b where b.owner_id=g.owner_id
                                         and b.version=g.mailbox))
                                      from rs_private.draft_guard g""").fetchone()
                                if counts!=last:
                                    print("QA mailboxes, pending, reviewed, reserved, consumed, saved, owner matched",counts,flush=True)
                                    last=counts
                                time.sleep(5)
                        else:
                            frontend(args, cache, web, base)
        finally:
            subprocess.run([*ctl, "-m", "fast", "stop"], env=ENV, check=True)


@contextlib.contextmanager
def worker_process(api, url):
    proc = subprocess.Popen([sys.executable, "-m", "rasaischolar.worker"], cwd=api,
                            env=dict(ENV, **MAIL, RS_WORKER_URL=url))
    try:
        yield
        if proc.poll() is not None:
            raise RuntimeError("Research worker stopped unexpectedly")
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def frontend(args, cache, web, base):
    if args.mode in ("dev", "test", "browser"):
        npm = shutil.which("npm.cmd")
        command = ["run", "dev"] if args.mode == "dev" else ["run", "test:e2e", "--", "--workers=2"]
        if args.mode == "browser" and args.last_failed:
            command = ["run", "test:e2e", "--", "--workers=1", "--last-failed"]
        web_env = dict(ENV, RS_LOCAL_AUTH_TESTS="1", RASAISCHOLAR_SCREENSHOTS=str(cache / "phase3-qa")) if args.mode != "dev" else ENV
        subprocess.run([npm, *command], cwd=web, env=web_env, check=True)
    if args.mode == "serve":
        while not (base / "stop").exists():
            time.sleep(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["serve", "dev", "test", "pytest", "browser"])
    parser.add_argument("--auth", type=Path, default=ROOT / ".cache/supabase-auth.exe")
    parser.add_argument("--postgres", type=Path, default=ROOT / ".cache/phase1-postgres/package/native/bin")
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--advisors", action="store_true")
    parser.add_argument("--last-failed", action="store_true",
                        help="In browser mode rerun failed Playwright cases serially")
    parser.add_argument("--gmail",action="store_true",help="Enable controlled Google consent only")
    parser.add_argument("--self-test",action="store_true",help="Only after separate approval. One self-addressed test draft.")
    parser.add_argument("--live", action="store_true",help="Enable the bounded Phase 4 public lookup option")
    run(parser.parse_args())
