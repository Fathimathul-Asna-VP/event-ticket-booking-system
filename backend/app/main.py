"""HTTP layer: translates requests into service calls. Run with `uvicorn --factory`."""
import os
from dataclasses import asdict
from datetime import datetime, timezone

from fastapi import Body, Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.db import connect
from app.domain.booking_rules import BookingRejected, NotFound
from app.domain.refund import CancellationClosed
from app.services.auth import AuthError, AuthService
from app.services.booking import BookingService
from app.services.events import EventError, EventService, Forbidden, MissingEvent


class Credentials(BaseModel):
    email: str
    password: str
    admin_code: str | None = None


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse(data: dict) -> dict:
    """Turn an ISO 8601 string into a datetime; the service rejects anything else."""
    if isinstance(data.get("starts_at"), str):
        try:
            return {**data, "starts_at": datetime.fromisoformat(data["starts_at"])}
        except ValueError:
            raise EventError("Invalid date and time") from None
    return data


def create_app(db_path: str | None = None, secret: str | None = None,
               admin_code: str | None = None) -> FastAPI:
    db_path = db_path or os.getenv("DB_PATH", "tickets.db")
    secret = secret or os.environ["JWT_SECRET"]
    admin_code = admin_code or os.getenv("ADMIN_CODE")
    app = FastAPI(title="Event Ticket Booking")

    for error, status in ((AuthError, 400), (EventError, 400), (BookingRejected, 400),
                          (CancellationClosed, 400), (Forbidden, 403),
                          (MissingEvent, 404), (NotFound, 404)):
        app.add_exception_handler(error, lambda _, exc, status=status:
                                  JSONResponse({"detail": str(exc)}, status))

    def database():
        db = connect(db_path)
        try:
            yield db
        finally:
            db.close()

    def auth(db=Depends(database)):
        return AuthService(db, secret, admin_code)

    def events(db=Depends(database)):
        return EventService(db)

    def bookings(db=Depends(database)):
        return BookingService(db)

    def actor(header: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
              service: AuthService = Depends(auth)) -> dict:
        try:
            claims = service.verify(header.credentials if header else "")
        except AuthError as error:
            raise HTTPException(401, str(error)) from None
        return {"id": int(claims["sub"]), "admin": claims["admin"]}

    @app.post("/api/auth/register", status_code=201)
    def register(body: Credentials, service: AuthService = Depends(auth)):
        return {"id": service.register(body.email, body.password, body.admin_code)}

    @app.post("/api/auth/login")
    def login(body: Credentials, service: AuthService = Depends(auth)):
        try:
            return {"token": service.login(body.email, body.password)}
        except AuthError as error:
            raise HTTPException(401, str(error)) from None

    @app.post("/api/events", status_code=201)
    def add_event(body: dict = Body(), who=Depends(actor), service=Depends(events)):
        return {"id": service.add(who, _parse(body))}

    @app.get("/api/events", dependencies=[Depends(actor)])
    def list_events(service=Depends(events)):
        return service.search(_now())

    @app.get("/api/events/search", dependencies=[Depends(actor)])
    def search(name: str | None = None, venue: str | None = None, category: str | None = None,
               date_from: datetime | None = None, date_to: datetime | None = None,
               min_price: int | None = None, max_price: int | None = None,
               service=Depends(events)):
        return service.search(_now(), name, venue, category, date_from, date_to,
                              min_price, max_price)

    @app.put("/api/events/{event_id}")
    def update_event(event_id: int, body: dict = Body(), who=Depends(actor),
                     service=Depends(events)):
        service.update(who, event_id, _parse(body))
        return {"id": event_id}

    @app.delete("/api/events/{event_id}", status_code=204)
    def delete_event(event_id: int, who=Depends(actor), service=Depends(events)):
        service.delete(who, event_id, _now())

    @app.post("/api/events/{event_id}/add-seats")
    def add_seats(event_id: int, body: dict = Body(), who=Depends(actor), service=Depends(events)):
        service.add_seats(who, event_id, body.get("seats"))
        return {"id": event_id}

    @app.post("/api/events/{event_id}/book", status_code=201)
    def book(event_id: int, body: dict = Body(), who=Depends(actor), service=Depends(bookings)):
        return {"booking_id": service.book(who["id"], event_id, body.get("tickets"), _now())}

    @app.get("/api/bookings/me")
    def my_bookings(who=Depends(actor), service=Depends(bookings)):
        return service.list_for(who["id"], _now())

    @app.get("/api/bookings/{booking_id}/refund-preview")
    def preview(booking_id: int, who=Depends(actor), service=Depends(bookings)):
        return asdict(service.preview(who["id"], booking_id, _now()))

    @app.post("/api/bookings/{booking_id}/cancel")
    def cancel(booking_id: int, who=Depends(actor), service=Depends(bookings)):
        return asdict(service.cancel(who["id"], booking_id, _now()))

    return app
