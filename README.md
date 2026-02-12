# RE Properties Listings

Real-estate platform with role-based accounts (`Normal User`, `Agent`, `Developer`), listing management, inquiries, and reviews.

## Architecture
- `backend` (Django apps + API): business logic, auth, models, admin.
- `frontend` (Django template frontend): HTML templates and static assets.

Current repository layout:

```text
property_listing_backend/
|-- accounts/                     # auth, profiles, role dashboards
|-- api/                          # DRF endpoints
|-- contacts/                     # inquiries
|-- listings/                     # listings + reviews + CRUD
|-- pages/                        # home/about pages
|-- realtors/                     # realtor model support
|-- property_listing_backend/     # Django project config (settings/urls)
|-- frontend/
|   |-- templates/                # all HTML templates
|   '-- static/                   # source static files (css/js/img/webfonts)
|-- docs/
|-- manage.py
|-- requirements.txt
|-- .env.example
'-- .gitignore
```

## Quick Start
1. Create venv and install deps:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

2. Configure env:
```powershell
Copy-Item .env.example .env
```
Then edit `.env`.

3. Run migrations:
```powershell
python manage.py migrate
```

4. Run server:
```powershell
python manage.py runserver
```

## GitHub Ready Checklist
- `.venv/`, `media/`, `staticfiles/`, `.env` are ignored.
- Use `.env.example` for safe config sharing.
- Keep generated assets out of git (`collectstatic` output goes to `staticfiles/`).
- Add a license before publishing publicly.

## Useful Commands
```powershell
python manage.py check
python manage.py test
python manage.py createsuperuser
python manage.py collectstatic --noinput
```
