import unittest

from app.db import connect
from app.services.auth import AuthError, AuthService


class AuthTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.auth = AuthService(self.db, secret="s" * 32, admin_code="letmein")

    def test_register_then_login_returns_token_for_that_user(self):
        user_id = self.auth.register("A@x.com", "password123")
        claims = self.auth.verify(self.auth.login("a@x.com", "password123"))
        self.assertEqual((claims["sub"], claims["admin"]), (str(user_id), False))

    def test_admin_needs_the_secret_code(self):
        self.auth.register("boss@x.com", "password123", "letmein")
        self.assertTrue(self.auth.verify(self.auth.login("boss@x.com", "password123"))["admin"])
        with self.assertRaises(AuthError):
            self.auth.register("fake@x.com", "password123", "guess")

    def test_rejects_duplicates_weak_input_bad_password_and_bad_token(self):
        self.auth.register("a@x.com", "password123")
        for call in (lambda: self.auth.register("A@x.com", "password123"),
                     lambda: self.auth.register("nope", "password123"),
                     lambda: self.auth.register("b@x.com", "short"),
                     lambda: self.auth.login("a@x.com", "wrong-password"),
                     lambda: self.auth.login("ghost@x.com", "password123"),
                     lambda: self.auth.verify("not-a-token")):
            with self.assertRaises(AuthError):
                call()
