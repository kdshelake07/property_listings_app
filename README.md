# RE_Properties_Listings

A Django-based real estate property listings application. This project provides models, admin, views and templates for managing property listings, realtors, contacts, and pages. It includes static assets and media handling for property photos.

## Features
- Property listings with images
- Realtor profiles and contact management
- Basic search and listing pages
- Admin interface customization

## Tech Stack
- Python 3.10+
- Django 4.x
- SQLite (default) — configurable in `sonita_properties/settings.py`

## Repository Structure (high-level)
- `listings/` — property models, views, urls
- `realtors/` — realtor models and views
- `contacts/` — contact forms and models
- `accounts/` — user accounts and auth views
- `pages/` — static site pages (about, index)
- `media/` — uploaded property photos
- `static/` — project static assets (css/js)
- `sonita_properties/` — project settings and wsgi/asgi

## Setup & Installation
1. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure settings (optional):
- Edit `sonita_properties/settings.py` for database, `ALLOWED_HOSTS`, and media/static paths.

4. Apply migrations:

```bash
python manage.py migrate
```

5. Create a superuser to access Django admin:

```bash
python manage.py createsuperuser
```

6. Collect static files (production):

```bash
python manage.py collectstatic
```

7. Run the development server:

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ to view the site and http://127.0.0.1:8000/admin/ for the admin.

## Media & Static
- Uploaded images are stored in the `media/` directory. Ensure `MEDIA_ROOT` and `MEDIA_URL` are configured in settings.
- Static files are under the `static/` directory; during development Django serves them automatically when `DEBUG=True`.

## Running Tests

```bash
python manage.py test
```

## Contributing
PRs and issues welcome. When contributing, please:
- Fork the repo and create a feature branch
- Add tests for significant changes
- Keep changes focused and well-documented

## License
This project does not include an explicit license file. Add a `LICENSE` if you want to define terms.

## Contact
For questions, open an issue in the repository or contact the project owner.
