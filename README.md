# Magazyn Paczek v2

Production-ready package warehouse management system with Django REST Framework.

## Features

✅ Package tracking with automatic courier detection  
✅ PDF utilization documents  
✅ Email notifications (console or SMTP)  
✅ Batch operations  
✅ REST API  
✅ Admin dashboard  
✅ SQLite (dev) + PostgreSQL support (prod)  

## Quick Start

### 1. Clone & Setup

```bash
cd magazyn_paczek_v2
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update values:

```bash
cp .env.example .env
```

Edit `.env`:
```
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### 3. Initialize Database

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
```

### 5. Run Server

```bash
python manage.py runserver
```

Access:
- **Web UI**: http://localhost:8000/api/packages/web/
- **Admin**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/packages/

## API Endpoints

```
POST   /api/packages/                          Create package
GET    /api/packages/                          List packages
GET    /api/packages/web/                      Web UI

POST   /api/packages/{id}/utilize/             Utilize package (PDF + email)
POST   /api/packages/{id}/unload/              Mark as unloaded
POST   /api/packages/{id}/change-status/       Change status
POST   /api/packages/{id}/send-email/          Send email manually

POST   /api/packages/batch-change-status/      Batch status change
POST   /api/packages/batch-utilize/            Batch utilization
```

## Production Deployment

### 1. Update `.env` for Production

```
DEBUG=False
SECRET_KEY=generate-a-secure-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

DB_ENGINE=django.db.backends.postgresql
DB_NAME=magazyn_paczek
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=your-db-host
DB_PORT=5432

EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp-mail.outlook.com
EMAIL_HOST_USER=your-email@hotmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### 2. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 3. Use Gunicorn

```bash
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### 4. Use Nginx

```nginx
upstream django {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://django;
    }

    location /static/ {
        alias /path/to/staticfiles/;
    }
}
```

## Database

### SQLite (Development)

Default, no configuration needed.

### PostgreSQL (Production)

1. Create database:
```sql
CREATE DATABASE magazyn_paczek;
CREATE USER magazyn_user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE magazyn_paczek TO magazyn_user;
```

2. Update `.env`:
```
DB_ENGINE=django.db.backends.postgresql
DB_NAME=magazyn_paczek
DB_USER=magazyn_user
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432
```

3. Migrate:
```bash
python manage.py migrate
```

## Email Configuration

### Development (Console Backend)

Email prints to terminal:
```
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### Production (SMTP)

Using Outlook/Hotmail:
```
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp-mail.outlook.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@hotmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

Get App Password: https://account.microsoft.com/

## Courier Detection

Automatic detection based on tracking number prefix:
- `1Z` → UPS
- `60` → Inpost
- `%` → DPD
- `A0` → ONE
- else → Unknown

## File Structure

```
magazyn_paczek_v2/
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── .gitignore
├── config/
│   ├── settings.py             # Main Django settings
│   ├── urls.py                 # URL routing
│   ├── wsgi.py                 # WSGI config
│   └── asgi.py                 # ASGI config
└── packages/
    ├── models.py               # Package, Location models
    ├── views.py                # API views + email logic
    ├── serializers.py          # REST serializers
    ├── admin.py                # Django admin config
    ├── urls.py                 # Package URLs
    ├── apps.py                 # App config
    ├── migrations/             # Database migrations
    └── templates/
        └── packages/
            └── package_list.html   # Web UI
```

## Testing

Run test package creation:
```bash
python manage.py shell
>>> from packages.models import Package
>>> p = Package.objects.create(tracking_number='1Z123456789')
>>> p.courier  # Should be 'UPS'
'UPS'
```

## License

MIT

## Support

For issues or questions, check the documentation or create an issue.
