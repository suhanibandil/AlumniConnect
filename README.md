# AlumniConnect (Flask)

A simple, appealing web app to manage alumni data and connect students with alumni.

## Features

- Alumni directory with search by name, year, and industry
- Alumni profile CRUD (create, edit, delete)
- Message alumni (stored in the database for demo)
- Modern, responsive UI

## Setup

1. Create a virtual environment (recommended):
   
   Windows PowerShell:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Initialize and seed the database (optional seed):
   ```powershell
   $env:FLASK_APP = "app.py"
   flask init-db
   flask seed-db
   ```

4. (Optional) Create admin user:
   ```powershell
   $env:ADMIN_EMAIL = "admin@example.com"
   $env:ADMIN_PASSWORD = "ChangeMe!123"
   flask create-admin
   ```

5. (Optional) Configure SMTP to send real emails:
   ```powershell
   $env:MAIL_SERVER = "smtp.gmail.com"
   $env:MAIL_PORT = "587"
   $env:MAIL_USE_TLS = "true"
   $env:MAIL_USERNAME = "your_email@example.com"
   $env:MAIL_PASSWORD = "app_password_or_smtp_password"
   $env:MAIL_DEFAULT_SENDER = "your_email@example.com"
   ```

6. Run the app:
   ```powershell
   python app.py
   ```

7. Open `http://127.0.0.1:5000` in your browser.

## Notes

- For a real deployment, configure email delivery and authentication.
- The secret key is for development only.
- Admin dashboard: `/admin` (requires login). CSV export: `/admin/export/alumni.csv`. CSV import on dashboard.
- Sign in: `/login`, Sign up: `/signup`.

## Deployment (Render one-click)

1. Push this repository to GitHub.
2. Click Deploy to Render and select your repo:

   - Create a new Web Service
   - Use `Python` environment
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn -w 3 -k gthread -t 120 -b 0.0.0.0:$PORT app:app`
   - Add environment variables (optional for email): `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_DEFAULT_SENDER`, `MAIL_USE_TLS`, `MAIL_USE_SSL`.
   - Add `ADMIN_EMAIL` and `ADMIN_PASSWORD` to create your admin in the first boot shell or via `flask create-admin` using Render Shell.

3. After first deploy, open the Render Shell and run:
   ```bash
   flask create-admin
   ```

Your live site URL will be provided by Render, e.g. `https://alumni-connect.onrender.com`.

## Deployment (Railway/Heroku-like)

- Procfile is included. Ensure you set the same env vars and use the start command
  `gunicorn -w 3 -k gthread -t 120 -b 0.0.0.0:$PORT app:app`.


