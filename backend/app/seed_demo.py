"""Optional idempotent data seeding for local demonstration."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Event

DEMO_EVENTS = [
    ('COSMIC-101', 'Neon Nights Music Festival', 'JLN Stadium, New Delhi', 'concert', 1799, 245,
     'An unforgettable open-air experience featuring live music, lights and high energy performances.'),
    ('CODE-202', 'FutureStack Developer Summit', 'India Habitat Centre, New Delhi', 'conference', 999, 180,
     'Meet developers, explore the next big thing in tech and connect with the community.'),
    ('ARENA-303', 'Champions League Fan Arena', 'Sector 17 Plaza, Chandigarh', 'sports', 699, 90,
     'Big-screen match screenings, fan activities and high-octane sports energy.'),
    ('STAGE-404', 'The Midnight Theatre', 'Tagore Theatre, Chandigarh', 'theatre', 549, 66,
     'A captivating evening of live theatre and stories that stay with you.'),
    ('BEATS-505', 'Indie Sessions: Live & Loud', 'Bharat Mandapam, New Delhi', 'concert', 1299, 0,
     'A curated lineup of breakthrough indie artists. Fully booked!'),
    ('DESIGN-606', 'Design Forward 2027', 'Pragati Maidan, New Delhi', 'conference', 1499, 120,
     'Fresh ideas, inspiring talks and workshops from top creative professionals.'),
]


def main():
    Base.metadata.create_all(bind=engine)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    with SessionLocal() as db:
        created = 0
        for i, (code, name, venue, category, price, seats, description) in enumerate(DEMO_EVENTS):
            if db.scalar(select(Event.id).where(Event.event_code == code)):
                continue
            db.add(Event(event_code=code, name=name, venue=venue, category=category,
                         date_time=now + timedelta(days=(i + 1) * 8),
                         ticket_price=Decimal(price), seats_available=seats, description=description))
            created += 1
        db.commit()
    print(f'Created {created} demo events. Existing events were left unchanged.')


if __name__ == '__main__':
    main()
