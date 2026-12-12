# Automated Test Report — Ticketly

**Run date:** 12 December 2026 (UTC)

**Environment:** Linux, Python 3.13.5, FastAPI 0.128.2, SQLAlchemy 2.0.50, Pydantic 2.13.5, Pytest 9.0.2, HTTPX 0.28.1.

**Execution command:** `cd backend && pytest --cov=app --cov-report=term-missing -q`

## Executive results

| Metric | Verified result |
| --- | --- |
| Backend automated tests | **34 passing** |
| Failed / skipped | **0 failed, 0 skipped** |
| Feature groups tested | Authentication, events, search, booking, cancellation, concurrency |
| Database during tests | Independent temporary file-backed SQLite databases |
| Overall measured app package coverage | **87%** across the whole app package (includes untested seed/admin command-line scripts) |
| API routing coverage | **97%** for `app/main.py` routes and business logic |
| Frontend compilation / browser E2E | **Not verified in this offline environment**; requires npm install and browser run |

## What was exercised

**Authentication:** registration, login, password rejection, duplicate email handling, no self-registration as admin, missing/bad/expired tokens, protected bookings.

**Event lifecycle:** admin-only create/update/delete/add seats; duplicate codes on create and update; searchable venue/name/category/date/price; invalid search dates; exclusion of past events; preserving booking history; reject invalid inventory and past event creation.

**Booking rules:** valid bookings reduce seats; price snapshot; rejected ticket counts do not change seats; sold-out handling; cannot book past event; cancellation restores seats; cannot cancel twice, someone else's booking, or after the event starts.

**Event-code regression:** a red test demonstrated that differently cased codes were initially treated as distinct; normalization to uppercase fixed the duplicate check.

**Concurrency:** two different users with independent database sessions try to book the last available seat; expected HTTP outcomes are one `201 Created` and one `409 Conflict`; the final inventory is zero and exactly one booking record exists.

## TDD evidence

`git log --oneline --reverse` begins with tests committed first (`test(red)`) before application code. The next implementation commit made the backend suite pass (`feat(green)`). Later regression and workflow documentation commits demonstrate continued testing and refinement.

## Limitations

Automated tests do not replace manual UI/browser verification and do not provide a formal security penetration test. Frontend build tooling could not download npm dependencies in the environment used to author the project, so actual React app screenshots must be captured on another machine.
