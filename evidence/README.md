# NetPulse Assignment Evidence

The Django project was checked against the Capstone Hands-on 8 document. It uses its own Django project, SQLite database, Device model, Django Admin, server-rendered templates, ORM-backed dashboard totals, server-side inventory search/type/status filters, and an idempotent `seed_devices` command.

## Screenshots

- `01-dashboard.png` — final dashboard totals: 15 devices, 11 online, 4 offline, 5 locations.
- `02-inventory.png` — all 15 seeded devices.
- `03-search-server.png` — inventory search for `Server`.
- `04-router-online-filter.png` — combined Router and Online filters.
- `05-add-device-login-required.png` — Add Device route before Admin sign-in.

## Command Evidence

- `seed-runs-fresh-db.txt` — first seed creates 15 devices; second creates 0. This uses a separate temporary database so the project database is preserved.
- `verification.txt` — Django system check, 11 passing tests, and repeat seed output on the project database.

## Admin Screenshot

The authenticated Admin Devices list and Add form still need a screenshot. The app has no user-provided Admin password. Set a private password for the local `netpulse_admin` account from the `django` directory:

```bash
.venv/bin/python manage.py changepassword netpulse_admin
```

Then sign in at <http://127.0.0.1:8085/admin/> and capture the Devices list and Add Device form. Do not put the password in this folder or source control.