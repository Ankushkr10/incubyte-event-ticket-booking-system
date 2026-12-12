"""Create a privileged account explicitly using environment variables.

Example: ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='choose-a-long-password' python -m app.create_admin
"""
import os

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import User
from .security import hash_password


def main():
    email = os.getenv('ADMIN_EMAIL', '').strip().lower()
    password = os.getenv('ADMIN_PASSWORD', '')
    name = os.getenv('ADMIN_NAME', 'Event Administrator').strip()
    if not email or '@' not in email or len(password) < 8:
        raise SystemExit('Set ADMIN_EMAIL and ADMIN_PASSWORD (at least 8 characters) first.')
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)):
            raise SystemExit('This email already exists. Use a different admin email.')
        db.add(User(email=email, full_name=name, password_hash=hash_password(password), is_admin=True))
        db.commit()
    print(f'Created admin account: {email}')


if __name__ == '__main__':
    main()
