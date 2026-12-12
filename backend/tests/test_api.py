import importlib.util
import os
import tempfile
import unittest

READY = all(importlib.util.find_spec(m) for m in ("fastapi", "httpx"))


@unittest.skipUnless(READY, "install requirements.txt to run the API tests")
class ApiTest(unittest.TestCase):
    def setUp(self):
        from fastapi.testclient import TestClient

        from app.main import create_app
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        app = create_app(os.path.join(folder.name, "api.db"), "s" * 32, "letmein")
        self.client = TestClient(app)

    def login(self, email, code=None):
        body = {"email": email, "password": "password123"}
        self.client.post("/api/auth/register", json={**body, "admin_code": code})
        token = self.client.post("/api/auth/login", json=body).json()["token"]
        return {"Authorization": f"Bearer {token}"}

    def test_events_and_bookings_end_to_end(self):
        admin, user = self.login("a@x.com", "letmein"), self.login("u@x.com")
        event = {"code": "E1", "name": "Show", "venue": "Hall", "category": "concert",
                 "starts_at": "2099-01-01T18:00:00Z", "price": 50000, "seats": 3}
        post = self.client.post
        self.assertEqual(self.client.get("/api/events").status_code, 401)
        self.assertEqual(post("/api/events", json=event, headers=user).status_code, 403)
        self.assertEqual(post("/api/events", json=event, headers=admin).status_code, 201)
        self.assertEqual(post("/api/events", json=event, headers=admin).status_code, 400)
        for bad in (0, 4, "2", 1.5):
            r = post("/api/events/1/book", json={"tickets": bad}, headers=user)
            self.assertEqual(r.status_code, 400)
        self.assertEqual(post("/api/events/1/book", json={"tickets": 2}, headers=user).status_code, 201)
        found = self.client.get("/api/events/search?name=sho", headers=user).json()
        self.assertEqual(found[0]["seats"], 1)
        self.assertEqual(post("/api/bookings/1/cancel", headers=admin).status_code, 404)
        self.assertEqual(post("/api/bookings/1/cancel", headers=user).json()["refund"], 100000)
        self.assertEqual(self.client.get("/api/bookings/me", headers=user).json()[0]["status"],
                         "cancelled")
