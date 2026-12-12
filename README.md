# Ticketly — Event Ticket Booking System

**An AI-assisted TDD kata for Incubyte | FastAPI · React · Tailwind CSS · SQLite**

Ticketly is a full-stack, responsive event discovery and ticket-booking application. Members can register, sign in, explore events, search and filter, reserve tickets, review their booking history, and cancel eligible bookings. Administrators can create, edit and delete events, and add seats. Its REST API enforces inventory, role, uniqueness and time-window rules in the database layer.

> **Assessment readiness:** Backend automated tests run and pass. The React source has been syntax-checked, but a browser-based end-to-end run and genuine UI screenshots still need to be completed on a machine with access to npm. **Original, complete AI chat exports must also be placed in `prompts/` before submission.** See [Submission checklist](docs/SUBMISSION_CHECKLIST.md). This is an AI-assisted project; review and understand the solution before submitting it as your own assessment.

## Features

| Member experience | Admin experience | Reliability and safety |
| --- | --- | --- |
| Register, sign in, and view user session | Add events with unique event codes | Persistent relational database |
| Discover upcoming events | Update event details or pricing | JWT-protected endpoints, admin authorization |
| Search by name, venue, category, dates and price range | Delete events without booking history | Strict positive integer ticket validation |
| Book one or more available seats | Add additional seats to an event | Conditional atomic inventory updates |
| View personal booking history and status | See live availability and event list | No bookings or cancellations after event starts |
| Cancel own confirmed bookings before start | Refuse duplicate event codes | Cancellation restores inventory exactly once |

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React 19, Vite 6, HTML5, CSS3, Tailwind CSS 3, Lucide icons |
| Backend | Python 3.12+, FastAPI, Pydantic 2, SQLAlchemy 2 |
| Database | SQLite **file-backed** by default (not in memory), PostgreSQL-ready SQLAlchemy connection |
| Authentication | Signed HS256 JWT; PBKDF2-HMAC-SHA256 salted password hashes |
| Tests | Pytest, FastAPI TestClient, HTTPX, pytest-cov |
| Version control | Git commits with documented red → green → refactor stages and AI co-authorship |

## Project structure

```text
incubyte-event-ticket-booking/
├── backend/
│   ├── app/
│   │   ├── main.py              # Protected REST routes and booking rules
│   │   ├── models.py            # SQLAlchemy User / Event / Booking tables
│   │   ├── schemas.py           # Request validation and output schemas
│   │   ├── security.py          # Password hashing and JWT authentication
│   │   ├── database.py          # Persistent database configuration
│   │   ├── create_admin.py      # Explicit administrator setup
│   │   └── seed_demo.py         # Optional demo events
│   ├── tests/                   # Functional and concurrency integration tests
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── Dockerfile
├── frontend/
│   ├── src/App.jsx              # React pages, cards, filters, dialogs
│   ├── src/index.css            # Responsive styling / Tailwind layers
│   ├── src/main.jsx
│   ├── vite.config.js           # Local /api proxy
│   ├── tailwind.config.js
│   └── Dockerfile
├── docs/
│   ├── TEST_REPORT.md
│   ├── SUBMISSION_CHECKLIST.md
│   ├── coverage.xml
│   ├── pytest-output.txt
│   └── screenshots/            # Add authentic application screenshots
├── prompts/                    # MUST add full original AI chats here
├── compose.yaml
└── README.md
```

## Local setup and run

### Requirements

Install **Python 3.12 or newer**, **Node.js 20 or newer** with npm, and **Git**. Use two terminals: one for the backend and one for the frontend. Backend and frontend operate locally without accounts with third-party services. An internet connection is required initially to install npm packages.

### Step 1 — Start the backend

From the project root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux:
source .venv/bin/activate

# Windows PowerShell:
# .venv\Scripts\Activate.ps1
```

Install packages, set a JWT signing secret, and start the API:

```bash
python -m pip install -r requirements-dev.txt

# macOS / Linux (choose your own long random secret):
export JWT_SECRET='replace-with-your-own-long-random-secret'

# Windows PowerShell instead:
# $env:JWT_SECRET='replace-with-your-own-long-random-secret'

uvicorn app.main:app --reload
```

Backend: **http://localhost:8000**. Interactive API documentation: **http://localhost:8000/docs**. The database file is automatically created at `backend/data/tickets.db`. `DATABASE_URL` can point to another supported SQLAlchemy database (PostgreSQL requires its driver to be installed). Do not commit secrets or database files.

### Step 2 — Seed example events

In another terminal, navigate into `backend` and use the same environment:

```bash
python -m app.seed_demo
```

This creates six upcoming sample events in several categories, including one sold-out event. Re-running the command does not duplicate them. Event dates are calculated relative to the time of seeding.

### Step 3 — Create an admin account

Admin access is deliberately **not** available through public registration. From the `backend` directory:

```bash
# macOS / Linux:
ADMIN_EMAIL='admin@example.com' ADMIN_PASSWORD='choose-a-unique-long-password' python -m app.create_admin

# Windows PowerShell:
# $env:ADMIN_EMAIL='admin@example.com'
# $env:ADMIN_PASSWORD='choose-a-unique-long-password'
# python -m app.create_admin
```

This creates a real administrator in the database. You can sign in using those credentials in the web app. **Never deploy using the example password.** Ordinary members can sign up through the registration screen.

### Step 4 — Start the React frontend

In a second terminal, from the project root:

```bash
cd frontend
npm install
npm run build      # Verify the production build
npm run dev
```

Open **http://localhost:5173** in your browser. Vite forwards `/api` requests to port 8000 automatically. For a separately deployed backend, set `VITE_API_BASE_URL` to that backend's origin before building (`frontend/.env.example`). Ensure `FRONTEND_ORIGINS` on the backend includes your frontend's origin.

### Optional: Docker Compose

With Docker Desktop / Docker Engine installed, from the project root:

```bash
# macOS / Linux:
export JWT_SECRET='replace-with-your-own-long-random-secret'
docker compose up --build

# Windows PowerShell: first set $env:JWT_SECRET, then run docker compose up --build
```

Then visit `http://localhost:5173`. Demo setup with the container running:

```bash
docker compose exec backend python -m app.seed_demo
docker compose exec -e ADMIN_EMAIL=admin@example.com -e ADMIN_PASSWORD='choose-a-unique-long-password' backend python -m app.create_admin
```

Compose stores the SQLite database in a named volume to preserve data across container restarts.

## REST API specification

All routes below except `register`, `login`, and `health` require the bearer token from `/api/auth/login`. Event lists and searches are protected as requested in the assignment. Admin-only routes reject non-admin users with HTTP 403.

| Method | Route | Permission | Purpose |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register` | Public | Create account |
| `POST` | `/api/auth/login` | Public | Sign in and obtain JWT |
| `GET` | `/api/auth/me` | Member | View current session |
| `GET` | `/api/events` | Member | List upcoming events |
| `GET` | `/api/events/search` | Member | Filter upcoming events |
| `POST` | `/api/events` | Admin | Add event |
| `PUT` | `/api/events/{id}` | Admin | Update event fields |
| `DELETE` | `/api/events/{id}` | Admin | Delete event if no booking history |
| `POST` | `/api/events/{id}/book` | Member | Book tickets |
| `POST` | `/api/events/{id}/add-seats` | Admin | Add inventory |
| `GET` | `/api/bookings/me` | Member | View own bookings |
| `POST` | `/api/bookings/{id}/cancel` | Booking owner | Cancel and restore seats |
| `GET` | `/api/health` | Public | Health probe |

Example booking request (substitute a genuine event ID and JWT):

```bash
curl -X POST 'http://localhost:8000/api/events/1/book' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -d '{"tickets":2}'
```

Example search:

```text
GET /api/events/search?name=music&venue=delhi&category=concert&from_date=2027-01-01&to_date=2027-12-31&min_price=100&max_price=2000
```

Prices are stored with two decimal places, and booking `total_price` is a snapshot that does not change when an event's price is edited. Dates must include a timezone on create/update and are persisted in UTC.

## Business rules and architecture

**Inventory:** Booking uses a conditional SQL statement: decrease inventory only when the event is still upcoming and sufficient seats exist. If zero rows are updated, booking fails without modifying any seats. The `UPDATE` and booking-row creation share one transaction. This is essential for near-simultaneous purchases of a final ticket. A dedicated integration test uses two independent database sessions to verify that only one of two competing purchases succeeds.

**Cancellation:** Booking ownership, confirmed status and event start time are checked. Status changes only from `confirmed` to `cancelled`; the seat restoration and status change occur in one transaction. Cancellation does not delete history.

**Data integrity:** Unique indexes protect event codes and user emails; database constraints disallow negative inventory and invalid booking statuses. Deleting an event with booking history is rejected to preserve personal booking history. Admins are created only through a controlled setup command.

**Validation and security:** Strict Pydantic integer fields reject fractional, zero, negative, boolean, and numeric-string ticket counts. Passwords are not stored in plaintext. JWTs expire after 12 hours; the API accepts a configured signing secret. The frontend stores the current session in sessionStorage; for a production-grade application, replace this with a more rigorous session strategy, add rate limiting, structured logging and production database migrations.

## Tests and TDD workflow

Run from the `backend` directory:

```bash
pytest -q
pytest --cov=app --cov-report=term-missing -q
```

Latest verified run: **34 tests passing** (see [`docs/TEST_REPORT.md`](docs/TEST_REPORT.md) and the raw [`docs/pytest-output.txt`](docs/pytest-output.txt)). Tests cover authentication, duplicate event codes, permissions, searching, booking validation, seat updates, ownership, cancellation, price snapshots, expired events, and concurrent reservations.

### Red → Green → Refactor

The repository begins with a *real tests-first red commit* containing acceptance tests before an application implementation. The next commit introduces backend code and makes the tests green. Following commits add the frontend and expand regression checks, then refine and document the implementation. Refer to `git log --oneline --reverse` for the actual history. This is a development history—not a claim that every feature was built without AI assistance.

## Screenshots

**Required before submission:** Launch the actual React application and save authentic screenshots in `docs/screenshots/`. The image references below become visible after screenshots are captured.

<!-- Replace these placeholders by actual image references only after capturing the live application. -->

| Screenshot | File to capture |
| --- | --- |
| Login / registration | `docs/screenshots/01-sign-in.png` |
| Explore upcoming events | `docs/screenshots/02-discover.png` |
| Book tickets dialog | `docs/screenshots/03-book-tickets.png` |
| My bookings page | `docs/screenshots/04-my-bookings.png` |
| Admin event management | `docs/screenshots/05-admin-events.png` |

After capturing, you can embed them with standard Markdown, for example `![Explore events](docs/screenshots/02-discover.png)`.

## My AI Usage

**AI tools used:** ChatGPT (OpenAI).

**How I used AI:** ChatGPT assisted with interpreting the uploaded Incubyte requirements; choosing a Python FastAPI, SQLAlchemy SQLite and React/Tailwind architecture; drafting backend acceptance tests; implementing authentication, event CRUD, booking and cancellation flows; building the responsive user interface; writing test utilities, demo seed data, instructions, and submission documentation; and diagnosing failures during initial test runs. Every commit produced in this assisted work includes the required `Co-authored-by: ChatGPT <AI@users.noreply.github.com>` trailer. I did not copy an existing event-ticket repository.

**What the tests showed:** Tests were authored before backend implementation, then used to identify two problems during development: timezone handling in serialized event data and a test expectation for insufficient inventory. These were corrected and the suite was rerun. Additional edge-case and simultaneous-last-seat tests were added afterwards.

**My reflection:** AI sped up scaffolding and suggested implementation patterns, while executable tests provided stronger verification than code generation alone. AI output still requires human review: I should run the entire stack, inspect the frontend UX and accessibility, review authentication and race conditions, and be able to explain key decisions in an interview. The backend has been automatically tested in this environment, but npm was unavailable here for building/running the React frontend, so I must perform that verification before submission.

**Mandatory chat transcript evidence:** The complete, original, unedited transcript of this and every other AI conversation used for the assessment must be saved in `prompts/` in the exact original export format, or supplied as public chat-share links. Only explicitly permitted redactions should be made. The current `prompts/README.md` is **not** an export and does **not** meet the requirement on its own. See the submission checklist for details.

## Important limitations

This kata focuses on core booking rules. Payments are modeled only as ticket-price totals; **no real money is collected**. There are no email confirmations or QR-code ticket validation, as these are not requested in the assignment. SQLite is appropriate for a local assessment demonstration; a production multi-instance deployment should use PostgreSQL, proper migrations and stronger operational controls.

## Submission

Choose **one** method required by Incubyte: publish a **new, public GitHub repository** and submit the link, or create and verify a **Git bundle** after committing all final artifacts:

```bash
git add .
git commit -m "docs: add verified screenshots and full AI transcripts" \
  -m "Captured the running application and included original AI chats." \
  -m "Co-authored-by: ChatGPT <AI@users.noreply.github.com>"
git bundle create Ankush-Kumar.bundle --all
git bundle verify Ankush-Kumar.bundle
```

**Do not** submit an incomplete bundle or a chat-history summary. See [full checklist](docs/SUBMISSION_CHECKLIST.md).
