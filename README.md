# Event Ticket Booking System

## Project Overview

A web-based event ticket booking system built with FastAPI and React. Users can browse events, book tickets, view their bookings, and cancel bookings subject to the refund policy. Administrators can create, edit, and delete events and add seats.

## Technology Stack

- Backend: Python, FastAPI
- Frontend: React, TypeScript, Vite
- Database: SQLite
- Authentication: JWT-based authentication
- Testing: Python unittest, Vitest

## Main Features

### User Features
- User registration and login
- Browse and search events
- Book event tickets
- View booking history
- Cancel bookings and view refund information
- Automatic seat restoration after cancellation

### Administrator Features
- Create events
- Edit event details
- Add seats to existing events
- Delete events with a confirmation warning

## Running the Project

### Backend

Open PowerShell in the `backend` directory:

```powershell
.\.venv\Scripts\Activate.ps1
$env:JWT_SECRET = "replace-with-a-secure-secret"
$env:ADMIN_CODE = "replace-with-your-admin-code"
uvicorn app.main:create_app --factory --reload
```

Backend URL: `http://127.0.0.1:8000`

### Frontend

Open another terminal in the `frontend` directory:

```powershell
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

## Running Tests

Backend:

```powershell
python -m unittest discover -s tests -v
```

Frontend:

```powershell
npm test
```

Production build:

```powershell
npm run build
```

See `TEST_REPORT.md` for the recorded test results.

## Refund Policy

The application provides a cancellation and refund preview based on the configured refund policy. The applicable cancellation fee is calculated by the backend and displayed to the user before cancellation. The backend is the source of the refund calculation.

## My AI Usage

I used ChatGPT and Claude as AI development assistants during this project.

- **ChatGPT:** Assisted with debugging, step-by-step development guidance, troubleshooting backend startup, testing workflows, and submission preparation.
- **Claude:** Assisted with test-first development and implementation of the administrator interface.

I reviewed and tested the generated changes, ran the automated tests and production build, and manually checked the booking and administrator workflows.

## Security Notes

- Do not commit real passwords, JWT secrets, or environment files.
- Configure secrets through environment variables.
- Use a unique, secure JWT secret outside local development.
