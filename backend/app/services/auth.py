"""Registration, login and JWT verification."""
import hashlib
import hmac
import os
import sqlite3
from datetime import datetime, timedelta, timezone

import jwt


class AuthError(Exception):
    """Raised with a user-facing reason."""


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


class AuthService:
    def __init__(self, db: sqlite3.Connection, secret: str, admin_code: str | None):
        self.db, self.secret, self.admin_code = db, secret, admin_code

    def register(self, email: str, password: str, admin_code: str | None = None) -> int:
        email = email.strip().lower()
        if "@" not in email or len(password) < 8:
            raise AuthError("Enter a valid email and a password of 8+ characters")
        if admin_code and not (self.admin_code and hmac.compare_digest(
                admin_code.encode(), self.admin_code.encode())):
            raise AuthError("Invalid admin code")
        salt = os.urandom(16)
        try:
            with self.db:
                return self.db.execute(
                    "INSERT INTO users (email, password_hash, salt, is_admin) VALUES (?,?,?,?)",
                    (email, _hash(password, salt), salt, bool(admin_code))).lastrowid
        except sqlite3.IntegrityError:
            raise AuthError("That email is already registered") from None

    def login(self, email: str, password: str) -> str:
        user = self.db.execute("SELECT * FROM users WHERE email = ?",
                               (email.strip().lower(),)).fetchone()
        if not user or not hmac.compare_digest(user["password_hash"], _hash(password, user["salt"])):
            raise AuthError("Wrong email or password")
        expires = datetime.now(timezone.utc) + timedelta(hours=2)
        return jwt.encode({"sub": str(user["id"]), "admin": bool(user["is_admin"]), "exp": expires},
                          self.secret, algorithm="HS256")

    def verify(self, token: str) -> dict:
        try:
            return jwt.decode(token, self.secret, algorithms=["HS256"])
        except jwt.InvalidTokenError:
            raise AuthError("Please log in again") from None
