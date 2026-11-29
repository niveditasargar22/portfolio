# Portfolio backend

Flask API scaffold using PostgreSQL. The database connection is configured in
`config/database.py`; local settings are loaded from `.env`.

## Run locally

1. Make sure PostgreSQL is running and the `portfolio` database exists.
2. Create and activate a virtual environment, then install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Start the API:

   ```powershell
   python app.py
   ```

The health endpoint is `GET http://localhost:5000/api/health`. It checks the
PostgreSQL connection and returns HTTP 503 if the database is unavailable.
Update `.env` for your local PostgreSQL settings; it is excluded from Git.

## Deploy on Render

Set the service root directory to `backend` and use this start command:

```sh
gunicorn --bind 0.0.0.0:$PORT app:app
```

Set `FLASK_DEBUG=false` in the Render environment. If you set `HOST`, use
`0.0.0.0`; the example configuration defaults to this so Render can detect the
listening port. Set `FRONTEND_ORIGIN` to the deployed frontend origin, such as
`https://your-site.netlify.app`, to allow its browser requests to the API.

For a frontend hosted separately on Netlify, set the Netlify environment
variable `VITE_API_BASE_URL` to the Render service's base URL (for example,
`https://your-backend.onrender.com`, without `/api`). Redeploy the frontend
after adding it.

## Portfolio admin

Set `ADMIN_PASSWORD` and `ADMIN_SESSION_SECRET` in `.env` to long, unique
values before opening `/admin` in the frontend. The backend creates the
portfolio content, project, and skill tables on startup and seeds initial
content only when those tables are empty. The admin API requires a signed
bearer token; tokens expire after eight hours.

To enable **Forgot password** without an email provider, set
`ADMIN_RECOVERY_CODE` in `.env` to a private random value of at least 32
characters. Generate one with
`py -c "import secrets; print(secrets.token_urlsafe(32))"`. Enter that code on
the reset form with the admin username and a new password. The new password
must be at least 12 characters; changing it invalidates existing admin
sessions. Keep the recovery code out of source control and do not share it.
