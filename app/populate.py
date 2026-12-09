from datetime import date, datetime, timedelta
from decimal import Decimal
from sqlalchemy import select
from .database import SessionLocal
from models import (
    User,
    Member,
    Trainer,
    FitnessGoal,
    HealthMetric,
    TrainerAvailability,
    Room,
    ScheduledEvent,
    PTSession,
    ClassType,
    ClassSession,
    ClassRegistration,
    Invoice,
    InvoiceItem,
    Payment
)


def populate_test_data():

    with SessionLocal() as session:

        # Avoid inserting duplicate demonstration records
        existing_user = session.scalar(
            select(User).where(
                User.email == "alex@example.com"
            )
        )

        if existing_user:
            print("Demonstration data already exists.")
            return

        print("Populating demonstration data...")

        # --------------------------------------------------
        # USERS
        # --------------------------------------------------

        member_user1 = User(
            email="alex@example.com",
            role="MEMBER"
        )

        member_user2 = User(
            email="jordan@example.com",
            role="MEMBER"
        )

        member_user3 = User(
            email="sam@example.com",
            role="MEMBER"
        )

        trainer_user1 = User(
            email="taylor@example.com",
            role="TRAINER"
        )

        trainer_user2 = User(
            email="morgan@example.com",
            role="TRAINER"
        )

        admin_user = User(
            email="admin@example.com",
            role="ADMIN"
        )

        session.add_all([
            member_user1,
            member_user2,
            member_user3,
            trainer_user1,
            trainer_user2,
            admin_user
        ])

        session.flush()

        # --------------------------------------------------
        # MEMBERS
        # --------------------------------------------------

        member1 = Member(
            user_id=member_user1.user_id,
            first_name="Alex",
            last_name="Smith",
            date_of_birth=date(2000, 5, 12),
            gender="Other",
            phone="555-1001"
        )

        member2 = Member(
            user_id=member_user2.user_id,
            first_name="Jordan",
            last_name="Brown",
            date_of_birth=date(1998, 8, 20),
            gender="Other",
            phone="555-1002"
        )

        member3 = Member(
            user_id=member_user3.user_id,
            first_name="Sam",
            last_name="Wilson",
            date_of_birth=date(2002, 3, 15),
            gender="Other",
            phone="555-1003"
        )

        session.add_all([member1, member2, member3])
        session.flush()

        # --------------------------------------------------
        # TRAINERS
        # --------------------------------------------------

        trainer1 = Trainer(
            user_id=trainer_user1.user_id,
            first_name="Taylor",
            last_name="Jones",
            phone="555-2001",
            certification="Personal Training"
        )

        trainer2 = Trainer(
            user_id=trainer_user2.user_id,
            first_name="Morgan",
            last_name="Davis",
            phone="555-2002",
            certification="Strength and Conditioning"
        )

        session.add_all([trainer1, trainer2])
        session.flush()

        # --------------------------------------------------
        # FITNESS GOALS
        # --------------------------------------------------

        goal1 = FitnessGoal(
            member_id=member1.member_id,
            goal_type="Strength Training",
            starting_value=Decimal("40.00"),
            target_value=Decimal("60.00"),
            created_at=datetime.now(),
            target_date=date.today() + timedelta(days=90),
            status="ACTIVE"
        )

        goal2 = FitnessGoal(
            member_id=member1.member_id,
            goal_type="Cardiovascular Fitness",
            starting_value=Decimal("20.00"),
            target_value=Decimal("30.00"),
            created_at=datetime.now(),
            target_date=date.today() + timedelta(days=60),
            status="ACTIVE"
        )

        goal3 = FitnessGoal(
            member_id=member2.member_id,
            goal_type="Flexibility",
            starting_value=Decimal("10.00"),
            target_value=Decimal("20.00"),
            created_at=datetime.now(),
            target_date=date.today() + timedelta(days=120),
            status="ACTIVE"
        )

        session.add_all([goal1, goal2, goal3])

        # --------------------------------------------------
        # HEALTH METRICS
        # --------------------------------------------------

        now = datetime.now()

        metrics = [
            HealthMetric(
                member_id=member1.member_id,
                weight=Decimal("75.00"),
                height=Decimal("175.00"),
                heart_rate=72,
                body_fat_percentage=Decimal("20.00"),
                recorded_at=now - timedelta(days=30)
            ),
            HealthMetric(
                member_id=member1.member_id,
                weight=Decimal("74.50"),
                height=Decimal("175.00"),
                heart_rate=70,
                body_fat_percentage=Decimal("19.50"),
                recorded_at=now - timedelta(days=15)
            ),
            HealthMetric(
                member_id=member1.member_id,
                weight=Decimal("74.00"),
                height=Decimal("175.00"),
                heart_rate=69,
                body_fat_percentage=Decimal("19.00"),
                recorded_at=now
            ),
            HealthMetric(
                member_id=member2.member_id,
                weight=Decimal("68.00"),
                height=Decimal("168.00"),
                heart_rate=75,
                body_fat_percentage=Decimal("22.00"),
                recorded_at=now
            )
        ]

        session.add_all(metrics)

        # --------------------------------------------------
        # ROOMS
        # --------------------------------------------------

        room1 = Room(
            room_name="Main Studio",
            room_type="Fitness Studio",
            capacity=20
        )

        room2 = Room(
            room_name="Training Room",
            room_type="Personal Training",
            capacity=5
        )

        session.add_all([room1, room2])
        session.flush()

        # --------------------------------------------------
        # TRAINER AVAILABILITY
        # --------------------------------------------------

        tomorrow = now + timedelta(days=1)

        availability1 = TrainerAvailability(
            trainer_id=trainer1.trainer_id,
            start_time=tomorrow.replace(hour=9, minute=0),
            end_time=tomorrow.replace(hour=17, minute=0)
        )

        availability2 = TrainerAvailability(
            trainer_id=trainer2.trainer_id,
            start_time=tomorrow.replace(hour=9, minute=0),
            end_time=tomorrow.replace(hour=17, minute=0)
        )

        session.add_all([availability1, availability2])

        # --------------------------------------------------
        # SCHEDULED EVENTS
        # --------------------------------------------------

        pt_start = tomorrow.replace(hour=10, minute=0)
        pt_end = tomorrow.replace(hour=11, minute=0)

        class_start = tomorrow.replace(hour=13, minute=0)
        class_end = tomorrow.replace(hour=14, minute=0)

        pt_event = ScheduledEvent(
            trainer_id=trainer1.trainer_id,
            room_id=room2.room_id,
            event_type="PT",
            start_time=pt_start,
            end_time=pt_end,
            status="SCHEDULED"
        )

        class_event = ScheduledEvent(
            trainer_id=trainer2.trainer_id,
            room_id=room1.room_id,
            event_type="CLASS",
            start_time=class_start,
            end_time=class_end,
            status="SCHEDULED"
        )

        session.add_all([pt_event, class_event])
        session.flush()

        # --------------------------------------------------
        # PERSONAL TRAINING SESSION
        # --------------------------------------------------

        pt_session = PTSession(
            event_id=pt_event.event_id,
            member_id=member1.member_id
        )

        session.add(pt_session)

        # --------------------------------------------------
        # CLASS TYPES
        # --------------------------------------------------

        class_type1 = ClassType(
            class_name="Yoga",
            description="Group yoga session",
            default_capacity=15
        )

        class_type2 = ClassType(
            class_name="Strength Training",
            description="Group strength training session",
            default_capacity=12
        )

        session.add_all([class_type1, class_type2])
        session.flush()

        # --------------------------------------------------
        # CLASS SESSION
        # --------------------------------------------------

        class_session = ClassSession(
            event_id=class_event.event_id,
            class_type_id=class_type1.class_type_id,
            capacity=15
        )

        session.add(class_session)
        session.flush()

        # --------------------------------------------------
        # CLASS REGISTRATIONS
        # --------------------------------------------------

        registration1 = ClassRegistration(
            event_id=class_session.event_id,
            member_id=member1.member_id,
            registered_at=now,
            status="REGISTERED"
        )

        registration2 = ClassRegistration(
            event_id=class_session.event_id,
            member_id=member2.member_id,
            registered_at=now,
            status="REGISTERED"
        )

        session.add_all([registration1, registration2])

        # --------------------------------------------------
        # INVOICES
        # --------------------------------------------------

        invoice1 = Invoice(
            member_id=member1.member_id,
            issue_date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="PARTIAL"
        )

        invoice2 = Invoice(
            member_id=member2.member_id,
            issue_date=date.today(),
            due_date=date.today() + timedelta(days=30),
            status="UNPAID"
        )

        session.add_all([invoice1, invoice2])
        session.flush()

        # --------------------------------------------------
        # INVOICE ITEMS
        # --------------------------------------------------

        item1 = InvoiceItem(
            invoice_id=invoice1.invoice_id,
            description="Monthly Membership",
            quantity=1,
            unit_price=Decimal("50.00")
        )

        item2 = InvoiceItem(
            invoice_id=invoice1.invoice_id,
            description="Personal Training Session",
            quantity=1,
            unit_price=Decimal("25.00")
        )

        item3 = InvoiceItem(
            invoice_id=invoice2.invoice_id,
            description="Monthly Membership",
            quantity=1,
            unit_price=Decimal("50.00")
        )

        session.add_all([item1, item2, item3])

        # --------------------------------------------------
        # PAYMENTS
        # --------------------------------------------------

        payment1 = Payment(
            invoice_id=invoice1.invoice_id,
            amount=Decimal("25.00"),
            payment_date=datetime.now(),
            payment_method="Credit Card",
            status="COMPLETED"
        )

        session.add(payment1)

        # Commit all demonstration records
        session.commit()

        print("Demonstration data populated successfully.")
