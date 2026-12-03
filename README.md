# NetPulse Django

An independent Django application for managing and monitoring network devices. It uses Django templates, the Django ORM, Admin CRUD, and its own SQLite database. It does not connect to the FastAPI, React, or other microservices project.

## Setup on Linux or macOS

```bash
cd django
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py makemigrations devices
python manage.py migrate
python manage.py check
python manage.py test
```

## Setup on Windows PowerShell

```powershell
cd django
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations devices
python manage.py migrate
python manage.py check
python manage.py test
```

Create your own admin account interactively; choose a username and password when prompted. Do not put credentials in source control.

```bash
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

Open the overview at <http://127.0.0.1:8085/>, inventory at <http://127.0.0.1:8085/devices/>, and Django Admin at <http://127.0.0.1:8085/admin/>. Admin users can add, edit, search, filter, and delete devices. The inventory's **Add device** link opens the Admin creation form.

## Seed example devices

```bash
python manage.py seed_devices
python manage.py seed_devices
```

The command uses `get_or_create` with unique device IDs. It never updates or deletes existing records. On a fresh database, the first run creates 15 devices (5 routers, 5 switches, 5 servers; 11 online, 4 offline, 5 locations). The second run creates 0 and reports 15 existing. Any existing learner records are preserved and remain included in the live dashboard totals.

## Django ORM examples

```bash
python manage.py shell
```

```python
from devices.models import Device

Device.objects.all()  # SELECT all device rows
Device.objects.count()  # SELECT COUNT(*)
Device.objects.filter(status="Online")  # WHERE status = 'Online'
Device.objects.filter(device_type="Router")
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
```

The ORM turns these Python querysets into SQL and returns model objects; the default SQLite database stores the rows. The dashboard calculates its totals and distinct locations from these querysets rather than fixed numbers.

## MTV request flow

Browser request -> URL pattern -> view -> model/ORM -> SQLite -> template -> browser response. Admin uses Django's built-in model views for CRUD.

## Useful checks

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test devices
```

## Evidence checklist

- Capture Django Admin with Devices and its add/change controls.
- On a fresh database, capture the dashboard totals (15 / 11 / 4 / 5).
- Capture inventory search and type/status filter results.
- Confirm **Add device** opens the Admin form.
- Capture the first and second seed command outputs and the passing test output.

The local development server is not configured for production deployment. Django's default secret key and debug settings are for local learning only.