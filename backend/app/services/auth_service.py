import hashlib
import hmac
import json
import logging
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict
from pathlib import Path

import jwt

logger = logging.getLogger(__name__)

TOKEN_ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(hours=24)
MIN_SECRET_BYTES = 32

# Used only when AUTH_SECRET_KEY is not set: sessions then end on every restart.
_ephemeral_secret = secrets.token_hex(32)

SCRYPT_N, SCRYPT_R, SCRYPT_P = 2**14, 8, 1

# Simple file-based user store (demo purposes)
USERS_FILE = Path(__file__).parent.parent.parent / "users.json"

DEFAULT_USERS = [
    {
        "id": "user_caregiver_001",
        "name": "Sarah Johnson",
        "email": "sarah@example.com",
        "role": "caregiver",
        "resident_id": "resident_001",
        "password_hash": "scrypt$16384$8$1$0fd55a55a34cb6231830ed709f0df71b$4658f5e005ceed7d19bdb85fbbbd1cae890bc3691212b24776384010ecf41becff1ccad41f9b5e23eb15b16b4b9c1f89c894b1107a6cb4dc9143ca02aac140e7",
    },
    {
        "id": "user_supervisor_001",
        "name": "Dr. Michael Chen",
        "email": "michael@example.com",
        "role": "supervisor",
        "resident_id": "resident_001",
        "password_hash": "scrypt$16384$8$1$183904733c77c4fe7d0fccebac19f9ff$a40ed8bd525141c5f9bcf477101e670886604f200d98230556dfc1a586552f13a008644cd27470bb15a70b5343a4408c372ac54ddfc10e6884ebd1b36dc1c6c0",
    },
    {
        "id": "user_family_001",
        "name": "Emily Johnson",
        "email": "emily@example.com",
        "role": "family",
        "resident_id": "resident_001",
        "password_hash": "scrypt$16384$8$1$9084bc45d688d5b3665d8d2d6e3b9206$b9a3585ef2bc50c44082ca8a067389a9f2b4f66d178dd454c232de46e1e3a5422a9275157120e22f282965fef4f9b76c47b0d730546347aa1b71ff3a9e05f425",
    },
]


def load_users() -> list:
    """Load users from file or create default"""
    if USERS_FILE.exists():
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    else:
        save_users(DEFAULT_USERS)
        return DEFAULT_USERS


def save_users(users: list):
    """Save users to file"""
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


def find_user_by_email(email: str) -> Optional[Dict]:
    """Find user by email"""
    users = load_users()
    for user in users:
        if user.get("email") == email:
            return user
    return None


def find_user_by_id(user_id: str) -> Optional[Dict]:
    """Find user by ID"""
    users = load_users()
    for user in users:
        if user.get("id") == user_id:
            return user
    return None


def hash_password(password: str) -> str:
    """Hash a password as scrypt$n$r$p$salt$hash"""
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P)
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    """Check a password against a hash made by hash_password"""
    try:
        _, n, r, p, salt, expected = password_hash.split("$")
        digest = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p)
        )
        return hmac.compare_digest(digest, bytes.fromhex(expected))
    except ValueError:
        return False


# Checked when the email is unknown, so both failures take the same time.
_DUMMY_HASH = hash_password(secrets.token_hex(16))


def public_user(user: Dict) -> Dict:
    """Copy of a user that is safe to return to clients"""
    return {key: value for key, value in user.items() if key not in {"password", "password_hash"}}


def authenticate_user(email: str, password: str) -> Optional[Dict]:
    """Authenticate user with email and password"""
    user = find_user_by_email(email)
    password_hash = user.get("password_hash", "") if user else _DUMMY_HASH
    if not verify_password(password, password_hash) or not user:
        return None
    return public_user(user)


def _token_secret() -> str:
    return os.getenv("AUTH_SECRET_KEY", "").strip() or _ephemeral_secret


def log_auth_startup_status() -> None:
    secret = os.getenv("AUTH_SECRET_KEY", "").strip()
    if not secret:
        logger.warning("AUTH_SECRET_KEY is not set; using a temporary key, so logins will not survive a restart")
    elif len(secret.encode()) < MIN_SECRET_BYTES:
        logger.warning("AUTH_SECRET_KEY is shorter than %s bytes; use a longer random value", MIN_SECRET_BYTES)


def generate_session_token(user_id: str) -> str:
    """Create a signed session token that expires after TOKEN_LIFETIME"""
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": user_id, "iat": now, "exp": now + TOKEN_LIFETIME},
        _token_secret(),
        algorithm=TOKEN_ALGORITHM,
    )


def validate_session_token(token: str) -> Optional[Dict]:
    """Return the token's user, or None if the token is invalid or expired"""
    try:
        claims = jwt.decode(
            token,
            _token_secret(),
            algorithms=[TOKEN_ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        return None

    user = find_user_by_id(claims["sub"])
    return public_user(user) if user else None
