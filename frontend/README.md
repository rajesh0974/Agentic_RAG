# VeriCampus web workspace

The Next.js application uses the existing FastAPI accounts, PostgreSQL database and role permissions. The public landing page is at `/`. Sign in at `/login` using a campus email or the registration number recorded on the account. Existing accounts retain their passwords.

| Backend role | Home | Additional access |
| --- | --- | --- |
| Student | `/chat` | Saved questions, calendar and class notices |
| Faculty | `/faculty` | Department notices |
| HOD | `/faculty` | Department directory, class assignments and department events |
| Class coordinator | `/coordinator` | Class roster, notices, assignments and events |
| Admin | `/admin` | Staff provisioning, CSV import, account status, document ingestion and version replacement, query traces, feedback review, evaluation and retrieval settings |

## Run locally

From `Backend`, install the requirements, configure `.env` from `.env.example`, then run the following in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\start_server.ps1
```

From `frontend`, copy `.env.example` to `.env.local`, then run `npm ci` and `npm run dev`. Open `http://localhost:3000`. The server-side `API_BASE_URL` defaults to the FastAPI service on port 8000. For production, set `PUBLIC_APP_ORIGIN` to the public HTTPS origin and set `PUBLIC_APP_URL` on the backend to the same origin.

## Accounts and recovery

Students register at `/register`. Provision staff in the admin user screen and give each staff member their temporary password. The API requires a password change before granting campus access. Create the first administrator using the bootstrap script in the root README.

The Next.js server keeps access and refresh tokens in HttpOnly cookies. FastAPI checks the current account and role on protected requests. Refresh tokens rotate, and logout revokes the browser session. Remembered sessions last up to 30 days. Other sessions use browser-session cookies with an eight-hour server limit.

Configure the backend SMTP host, port, sender and optional credentials for reset emails. The server uses STARTTLS and sends a single-use link valid for 15 minutes. Each password change revokes the user's browser sessions.

## Documents, notices and devices

PDF ingestion retains the original for authenticated source viewing. Open a citation in chat to read the retrieved passage and open its page. Previously indexed PDFs need one upload of the original before the viewer can offer a PDF link. Version replacement excludes the superseded source from future retrieval. Text notices are searchable within their campus scope immediately after publication.

Install the PWA from a supporting browser over HTTPS or localhost. Speech recognition and playback use the browser's available English and Telugu support. To enable device alerts, configure the Firebase web variables in the frontend environment before building. Install the backend requirements, set `FCM_ENABLED=true` and provide Firebase Application Default Credentials through the backend process environment. Enable device notifications from the Notifications screen.

## Validation

With the backend environment and migrations in place, run the API integration tests from `Backend`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

Run the frontend checks from `frontend`.

```powershell
npm run lint
npm run build
npm run test:login
```

The browser suite starts a temporary API and frontend on loopback ports 18861 and 18862. Test accounts live in a rolled-back database transaction. The suite uses installed Edge on Windows or Playwright Chromium on other platforms. A working pgvector installation is required for document retrieval. Live answer generation also requires the configured OpenRouter service.

