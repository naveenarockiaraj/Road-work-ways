# Database Operations: Migrations, First Administrator, Deployment

This guide covers how the Road Work Ways PostgreSQL schema is created, migrated, and
initialized. It applies from **Phase 1B-2** onward.

## 1. Who owns what

| Concern | Owner | Notes |
| --- | --- | --- |
| Extensions `pg_trgm`, `uuid-ossp` | `roadworks-db/init.sql` | Runs once from `docker-entrypoint-initdb.d` on an empty data volume. Alembic never creates or drops these extensions, and no table depends on them. |
| Tables, enum types, sequences, constraints, indexes | Alembic (`roadworks-api/alembic/versions/`) | Baseline revision **`d2fa37494fac`** reproduces the schema verified in Phase 1B-1. |
| First `SUPER_ADMIN` account | `python -m app.cli.create_admin` | This is the only way to create an administrator. It is explicit and never runs automatically. |
| Demo data | `roadworks-db/seed.sql` | Development only. Load it manually **after** `alembic upgrade head`. It no longer creates an administrator. |

The application **never** changes the schema at startup: `Base.metadata.create_all()` was
removed. Neither the container command nor the Compose files run `alembic upgrade head`
automatically any more.

Retired paths:

- `app/db/init_db.py` and the `FIRST_SUPERUSER_*` settings, which relied on a hardcoded default password, were removed.
  Any `FIRST_SUPERUSER_*` values left in an existing `.env` are ignored.
- The `SUPER_ADMIN` row in `seed.sql` was removed.
- `roadworks-compose` no longer mounts `seed.sql` into `docker-entrypoint-initdb.d`. Postgres ran it
  before any tables existed, which was the broken seed ordering.

## 2. New installation (empty database)

Run all commands from `roadworks-compose/` unless stated otherwise.

```bash
# 1. Build the API image.
docker compose build roadworks-api

# 2. Start only the database. init.sql installs the extensions on first start.
docker compose up -d postgres

# 3. Apply migrations as a one-off container (explicit step).
docker compose run --rm --no-deps roadworks-api alembic upgrade head
docker compose run --rm --no-deps roadworks-api alembic current   # expect: d2fa37494fac (head)

# 4. Create the first administrator. The password is prompted for and never echoed.
docker compose run --rm --no-deps roadworks-api python -m app.cli.create_admin

# 5. Start the rest of the stack.
docker compose up -d

# 6. (Development only) load demo data after migrations.
docker compose exec -T postgres psql -U postgres -d roadworks_db < ../roadworks-db/seed.sql
```

The same steps apply without Docker. From `roadworks-api/`, with `DATABASE_URL` set,
run `alembic upgrade head`, then `python -m app.cli.create_admin`, then `uvicorn app.main:app`.

## 3. Deployment order (every release)

1. **Back up** the database (section 5).
2. Build the new images.
3. Review pending migrations: `alembic history` and `alembic current`.
4. Run `alembic upgrade head` as a one-off command (section 2, step 3).
5. Verify with `alembic current`, which should report `(head)`.
6. Restart or roll out the API containers.
7. Check `/health` and log in.

Never start a new API image against a database that has not been migrated first.

## 4. Existing database adoption (documented; do NOT run without explicit approval)

The live database was created by `create_all()`. Its `alembic_version` table exists but has
**zero rows**. Running `alembic upgrade head` against it would try to create tables that already exist and **fail**.
Do not run it. Adoption means *stamping*: recording that the existing schema already
equals revision `d2fa37494fac`.

Prerequisites:

- Written approval for a live change.
- A verified backup (section 5).
- A schema comparison with **no differences** (section 6).

Procedure, to be run only after approval (from `roadworks-compose/`):

```bash
# a. Build the new API image first. It contains revision d2fa37494fac.
#    Building does not touch running containers or the database.
#    The currently running image predates the baseline and cannot stamp it.
docker compose build roadworks-api

# b. Offline check that the new image knows the baseline. `alembic heads` reads only the
#    migration scripts and does not connect to the database.
docker compose run --rm --no-deps roadworks-api alembic heads      # expect: d2fa37494fac (head)

# c. Stop writes: stop the API (and anything else that writes) during the change window.
docker compose stop roadworks-api apisix

# d. Back up and verify the backup (section 5).

# e. Compare the live schema with the baseline (section 6). It must be identical.

# f. Stamp, using the image built in step a. This writes one row to alembic_version and
#    makes no other changes.
docker compose run --rm --no-deps roadworks-api alembic stamp d2fa37494fac
docker compose run --rm --no-deps roadworks-api alembic current   # expect: d2fa37494fac (head)

# g. Start the API from the same image (no create_all, no automatic migrations).
#    Do not add --build here, so the API runs exactly the image that performed the stamp.
docker compose up -d roadworks-api apisix
```

If step b does not print `d2fa37494fac (head)`, stop: the image is stale or was built from the
wrong checkout. If step f fails, nothing has been written. Do not retry with `upgrade head`.

Do **not** run `create_admin` on the live database: it already has a `SUPER_ADMIN`. If it is
run anyway, it refuses to change anything. It exits with `4` for a different username, or `0`
("already completed") if the username is the existing administrator's.

If the comparison shows *any* difference, stop. Do not stamp. Resolve the difference first,
and rehearse the fix on a restored copy in a disposable database.

## 5. Backups (before any live migration or stamp)

```bash
# Full logical backup in custom format, written inside the DB container and then copied out.
docker exec roadworks-postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc -f /tmp/roadworks_$(date +%Y%m%d_%H%M%S).dump'
docker cp roadworks-postgres:/tmp/<file>.dump ./backups/

# Schema-only dump, used for the comparison in section 6.
docker exec roadworks-postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --schema-only --no-owner --no-privileges' > live_schema.sql
```

Verify every backup by restoring it into a **disposable** PostgreSQL 15 container (section 9)
with `pg_restore --no-owner -d <disposable db> <file>.dump`. Store backups outside the
Docker volume. Never print or commit the credentials used.

## 6. Comparing the live schema before stamping (read-only)

1. Build a reference database on a disposable server. Apply `init.sql`, then `alembic upgrade head`
   (section 9), and dump it with the same command and the same `pg_dump` major version as the live dump.
2. Dump the live schema read-only (section 5).
3. Ignore the `\restrict` / `\unrestrict` token lines, then diff the two dumps:

   ```bash
   diff <(grep -v '^\\\(un\)\?restrict ' live_schema.sql) <(grep -v '^\\\(un\)\?restrict ' fresh_schema.sql)
   ```

   An empty diff is required. In Phase 1B-2 the Alembic-built schema matched the Phase 1B-1
   live dump exactly (995 lines, 0 differences).
4. You can also compare the catalog inventory against
   `roadworks-api/tests/schema_reference/phase1b1_live_catalog.txt` with a read-only session
   (`PGOPTIONS='-c default_transaction_read_only=on'`). Use the queries in
   `roadworks-api/tests/schema_inventory.py`.

## 7. Creating the first administrator

```bash
# Interactive: prompts for any missing values; the password is entered twice via getpass.
python -m app.cli.create_admin --username admin --email admin@example.com --full-name "System Administrator"

# Non-interactive: the password is read from the first line of stdin, e.g. from a secret store.
printf '%s\n' "$ADMIN_PASSWORD" | python -m app.cli.create_admin \
  --username admin --email admin@example.com --full-name "System Administrator" --password-stdin
```

- You can also supply the identity through `ROADWORKS_ADMIN_USERNAME`, `ROADWORKS_ADMIN_EMAIL` and
  `ROADWORKS_ADMIN_FULL_NAME`.
- The password is **never** accepted as an argument or environment variable, and it is never printed. Neither is its hash.
- Validation reuses `UserCreate`: username 3–50 characters, a valid email, full name 2–255 characters, and a password of at least 8 characters.
  The password may be at most 72 bytes, which is the bcrypt limit.
- The command refuses to run unless the database is at the Alembic head revision.
- The whole operation is one transaction, serialized with a PostgreSQL advisory lock, so concurrent runs are safe.
- It never promotes, edits, or re-passwords an existing account.

| Exit code | Meaning |
| --- | --- |
| 0 | Administrator created, **or** the same username is already the SUPER_ADMIN (no changes). |
| 1 | Unexpected database error; the transaction was rolled back. |
| 2 | Invalid or missing input (usage, validation, password entry, password passed as an argument). |
| 3 | Database unreachable, or not at the Alembic head revision. |
| 4 | Conflict: another SUPER_ADMIN exists, or the username/email (case-insensitive) belongs to another account. |
| 5 | Another `create_admin` run held the lock for more than 30 seconds. |
| 130 | Interrupted (Ctrl+C); nothing was committed. |

## 8. Recovering from an interrupted `create_admin`

The account is inserted and committed in a single transaction, so an interruption before
the commit leaves **no** partial state. To recover:

1. Re-run the **same** command with the same username.
   - Exit `0` with "already completed" means the earlier run did commit.
   - Exit `0` with "created" means it did not, and the account has now been created.
2. Exit `4` means a *different* administrator or a conflicting account exists. Investigate it
   read-only. Do not delete or edit accounts to force the command through.
3. Exit `5` means another run is still in progress. Wait for it to finish, then retry.
4. A forgotten password cannot be fixed with this command, by design. Password resets need a
   separately approved procedure.

## 9. Disposable database for testing and rehearsals

Never use the `roadworks_postgres_data` volume, the `roadworks-postgres` container, or port 5432 for tests.

```powershell
# PostgreSQL 15 with pgvector (required by revision a7c4e91b3d52), tmpfs storage, loopback-only port 55432.
# --locale=C --encoding=UTF8 is required: the schema-reference tests compare constraint ordering,
# which depends on the collation, and init.sql contains non-ASCII characters.
docker run -d --name rww-test-pgvector --tmpfs /var/lib/postgresql/data `
  -e POSTGRES_USER=rww_test -e POSTGRES_PASSWORD=<random> -e POSTGRES_DB=roadworks_db `
  -e POSTGRES_INITDB_ARGS="--locale=C --encoding=UTF8" `
  -p 127.0.0.1:55432:5432 `
  -v "${PWD}\roadworks-db\init.sql:/docker-entrypoint-initdb.d/01-init.sql:ro" `
  pgvector/pgvector:pg15

# From roadworks-api/: point Alembic at the disposable DB explicitly. The environment variable
# overrides roadworks-api/.env, which may point at a real database.
$env:DATABASE_URL = "postgresql://rww_test:<random>@127.0.0.1:55432/roadworks_db"
alembic upgrade head
alembic check            # expect "No new upgrade operations detected."

# Clean up afterwards: tmpfs storage disappears with the container.
docker rm -f rww-test-pgvector
```

### Downgrading (disposable databases only)

`alembic downgrade base` drops all application tables (including the AI tables), their sequences,
and the application enum types. **It destroys all data.** Only run it against a disposable database. Never run it
against the live database or any database with data you need. The `alembic_version` table and the
extensions (`uuid-ossp`, `pg_trgm`, and `vector` once installed) are left in place.

## 10. Running the backend tests

```powershell
cd roadworks-api
python -m venv .venv; .venv\Scripts\activate
pip install -r requirements-dev.txt

# Unit and smoke tests only; database tests are skipped.
python -m pytest

# Full suite: migrations and create_admin run against a disposable server (section 9).
$env:RWW_TEST_DATABASE_URL = "postgresql://rww_test:<random>@127.0.0.1:55432/postgres"
python -m pytest
```

Safeguards:

- Tests force `DATABASE_URL` to an unreachable port.
- Database tests run only if `RWW_TEST_DATABASE_URL` is set.
- The pytest run **aborts before any test** if that URL is not a loopback host, has no
  explicit port, uses port 5432, or points at the same server as the application's
  `DATABASE_URL` or `.env`.
- Every test database is created with a `rww_test_` prefix and dropped afterwards. Each one is built only
  by `init.sql` plus Alembic; `create_all()` is never used.
- Document upload tests write only to pytest temporary directories, never to `DOCUMENT_STORAGE_DIR`.

## 11. Alembic import shadowing (resolved)

`roadworks-api/alembic/` used to contain an empty `__init__.py`. That made it a regular Python
package, which shadowed the installed `alembic` library whenever `roadworks-api/` was on
`sys.path` (`python -m ...`, pytest). The result was failures such as `from alembic import command`.
The file was removed. The directory is now only a migration-script location: Alembic loads
`env.py` and the revision files by path, and `import alembic` resolves to the installed
package. Paths in `alembic.ini`, the Dockerfiles, and the Compose files are unchanged.
