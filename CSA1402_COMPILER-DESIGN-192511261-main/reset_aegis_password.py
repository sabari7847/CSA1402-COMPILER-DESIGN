"""Place beside Start-Aegis.cmd and run with Python on the Aegis host."""
import getpass
import secrets
import sqlite3
import sys
from contextlib import closing


def main():
    from backend.server import DATA, audit, password

    database = DATA / "soc.sqlite"
    uri = database.resolve().as_uri() + "?mode=rw"
    with closing(sqlite3.connect(uri, uri=True, timeout=15)) as db:
        if not db.execute("SELECT 1 FROM users WHERE name='admin' AND role='admin'").fetchone():
            raise ValueError("The admin account was not found in this installation.")
        new = getpass.getpass("New admin password (12-256 characters): ")
        if not 12 <= len(new) <= 256:
            raise ValueError("Choose a password of 12-256 characters and try again.")
        if new != getpass.getpass("Type it again: "):
            raise ValueError("Passwords did not match. Try again.")
        salt = secrets.token_bytes(16)
        digest = password(new, salt)
        with db:
            if db.execute("UPDATE users SET salt=?, hash=? WHERE name='admin' AND role='admin'",
                          (salt, digest)).rowcount != 1:
                raise ValueError("Account changed during reset.")
            db.execute("DELETE FROM sessions WHERE user='admin'")
            audit(db, "admin", "Password reset from local host")
    print("Password updated. Sign in as admin with your new password.")


if __name__ == "__main__":
    try:
        main()
    except (ImportError, sqlite3.Error, ValueError, EOFError, KeyboardInterrupt) as error:
        sys.exit(f"Reset stopped: {error}. Run this beside Start-Aegis.cmd using your usual AEGIS_DATA directory.")
