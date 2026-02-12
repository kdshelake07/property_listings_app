# Project Architecture

## Separation Strategy

- Backend: Django apps and API live at repository root app folders (`accounts`, `listings`, `contacts`, `api`, etc.) plus project config in `property_listing_backend/`.
- Frontend: all UI templates and static assets are isolated under `frontend/`.

## Runtime Wiring

`property_listing_backend/settings.py`:
- `TEMPLATES[0]['DIRS'] = BASE_DIR / 'frontend' / 'templates'`
- `STATICFILES_DIRS = [BASE_DIR / 'frontend' / 'static']`
- `STATIC_ROOT = BASE_DIR / 'staticfiles'`

This keeps source frontend files separate from generated static output.

## Deployment Notes

1. Build/install dependencies.
2. Set environment variables from `.env`.
3. Run migrations.
4. Run `collectstatic` to produce `staticfiles/`.
5. Serve app with Gunicorn/Uvicorn + reverse proxy.

## Git Hygiene

Ignored from version control:
- Local env files (`.env`)
- Virtual environments (`.venv`)
- User uploads (`media`)
- Generated static output (`staticfiles`)
- Python cache artifacts
