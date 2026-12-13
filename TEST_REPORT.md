# Test Report — Event Ticket Booking System

## Automated Test Results

| Component | Result |
|---|---:|
| Backend tests | 22 passed |
| Frontend tests | 10 passed |
| Total automated tests | 32 passed |
| Frontend production build | Successful |

## Manual Testing

| Feature | Result |
|---|---|
| User login | Passed |
| Event listing | Passed |
| Ticket booking | Passed |
| Seat count update after booking | Passed |
| Booking history | Passed |
| Booking cancellation | Passed |
| Seat restoration after cancellation | Passed |
| Administrator event creation | Passed |
| Administrator event editing | Passed |
| Administrator seat addition | Passed |
| Administrator event deletion confirmation | Passed |

## Build Verification

The frontend TypeScript check and Vite production build completed successfully using:

```powershell
npm run build
```

## Backend Verification

The backend started successfully using Uvicorn with the application factory after configuring the required `JWT_SECRET` and `ADMIN_CODE` environment variables.

Backend automated tests were run using:

```powershell
python -m unittest discover -s tests -v
```

## Frontend Verification

Frontend tests were run using:

```powershell
npm test
```

Recorded result: 3 test files passed, 10 tests passed.

## Notes

Manual administrator testing covered creating, editing, adding seats to, and deleting a temporary test event. The deletion confirmation warning was displayed successfully.
