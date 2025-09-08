<<<<<<< HEAD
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


=======
# AlumniConnect
A simple, appealing web app to manage alumni data and connect students with alumni.
>>>>>>> 44b50414b9a50c55010417d4bc0ed7aed46e09dd
