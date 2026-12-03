"""security.py - administrator authentication and tamper-evident audit logging."""
import hashlib
import json
import os
import secrets
from datetime import datetime

ADMIN_FILE = "admin.json"
LOG_FILE = "audit.log"
LOG_HASH_FILE = "audit.sha256"


def _hash(password, salt):
    """Derive a salted PBKDF2-HMAC-SHA256 hex digest."""
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()


def validate_password_strength(password):
    """Ensure password has at least 8 characters and contains at least one digit."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    if not any(ch.isdigit() for ch in password):
        raise ValueError("Password must contain at least one digit")


def set_admin_password(password, admin_file=ADMIN_FILE):
    """Validate and save salted password hash."""
    validate_password_strength(password)
    salt = secrets.token_hex(8)
    with open(admin_file, "w", encoding="utf-8") as f:
        json.dump({"salt": salt, "hash": _hash(password, salt)}, f, indent=2)


def check_password(password, admin_file=ADMIN_FILE):
    """Verify password against stored salted hash. Fails securely if file is missing."""
    if not os.path.exists(admin_file):
        return False
    with open(admin_file, encoding="utf-8") as f:
        data = json.load(f)
    return secrets.compare_digest(_hash(password, data["salt"]), data["hash"])


def log_event(message, log_file=LOG_FILE):
    """Append a timestamped event line to the audit log."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{stamp} | {message}\n")


def _compute_file_sha256(filepath):
    with open(filepath, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def save_log_hash(log_file=LOG_FILE, hash_file=LOG_HASH_FILE):
    """Save SHA-256 digest of the audit log to detect external modifications."""
    if os.path.exists(log_file):
        digest = _compute_file_sha256(log_file)
        with open(hash_file, "w", encoding="utf-8") as f:
            f.write(digest)


def verify_log_integrity(log_file=LOG_FILE, hash_file=LOG_HASH_FILE):
    """Return True if audit log matches its saved SHA-256 hash, False if tampered."""
    if not os.path.exists(log_file) or not os.path.exists(hash_file):
        return True
    with open(hash_file, encoding="utf-8") as f:
        expected = f.read().strip()
    actual = _compute_file_sha256(log_file)
    return secrets.compare_digest(expected, actual)
