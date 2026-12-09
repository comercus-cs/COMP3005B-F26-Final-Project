from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    String,
    Integer,
    Date,
    DateTime,
    Numeric,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

# 1. USERS AND PROFILES
class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint(
            "role IN ('MEMBER', 'TRAINER', 'ADMIN')",
            name="valid_user_role"
        ),
    )
    member: Mapped["Member"] = relationship(back_populates="user", uselist=False)
    trainer: Mapped["Trainer"] = relationship(back_populates="user", uselist=False)

class Member(Base):
    __tablename__ = "members"

    member_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), unique=True)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    date_of_birth: Mapped[date] = mapped_column(Date)
    gender: Mapped[str] = mapped_column(String(30))
    phone: Mapped[str] = mapped_column(String(25))
    user: Mapped["User"] = relationship(back_populates="member")
    fitness_goals: Mapped[list["FitnessGoal"]] = relationship(back_populates="member")
    health_metrics: Mapped[list["HealthMetric"]] = relationship(back_populates="member")
    pt_sessions: Mapped[list["PTSession"]] = relationship(back_populates="member")
    registrations: Mapped[list["ClassRegistration"]] = relationship(back_populates="member")
    invoices: Mapped[list["Invoice"]] = relationship(back_populates="member")

class Trainer(Base):
    __tablename__ = "trainers"

    trainer_id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), unique=True)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))
    phone: Mapped[str] = mapped_column(String(25))
    certification: Mapped[str] = mapped_column(String(150))
    user: Mapped["User"] = relationship(back_populates="trainer")
    availability: Mapped[list["TrainerAvailability"]] = relationship(back_populates="trainer")
    events: Mapped[list["ScheduledEvent"]] = relationship(back_populates="trainer")

# 2. MEMBER FITNESS TRACKING
class FitnessGoal(Base):
    __tablename__ = "fitness_goals"
    
    goal_id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id"))

    goal_type: Mapped[str] = mapped_column(String(50))
    starting_value: Mapped[Decimal | None] = mapped_column(Numeric(7, 2), nullable=True)
    target_value: Mapped[Decimal] = mapped_column(Numeric(7, 2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE")

    __table_args__ = (
        CheckConstraint("target_value > 0"),
        CheckConstraint("status IN ('ACTIVE', 'COMPLETED', 'ABANDONED')"),
    )
    member: Mapped["Member"] = relationship(back_populates="fitness_goals")

class HealthMetric(Base):
    __tablename__ = "health_metrics"

    metric_id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id"))
    weight: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)
    height: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    heart_rate: Mapped[int | None] = mapped_column(Integer, nullable=True)
    body_fat_percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint(
            "weight IS NOT NULL OR height IS NOT NULL "
            "OR heart_rate IS NOT NULL "
            "OR body_fat_percentage IS NOT NULL",
            name="metric_has_value"
        ),
        CheckConstraint("weight IS NULL OR weight > 0"),
        CheckConstraint("height IS NULL OR height > 0"),
        CheckConstraint("heart_rate IS NULL OR heart_rate > 0"),
        CheckConstraint(
            "body_fat_percentage IS NULL OR "
            "body_fat_percentage BETWEEN 0 AND 100"
        ),
    )

    member: Mapped["Member"] = relationship(back_populates="health_metrics")

# 3. TRAINER AVAILABILITY AND ROOMS
class TrainerAvailability(Base):
    __tablename__ = "trainer_availability"

    availability_id: Mapped[int] = mapped_column(primary_key=True)
    trainer_id: Mapped[int] = mapped_column(ForeignKey("trainers.trainer_id"))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (CheckConstraint("end_time > start_time"),)

    trainer: Mapped["Trainer"] = relationship(back_populates="availability")

class Room(Base):
    __tablename__ = "rooms"

    room_id: Mapped[int] = mapped_column(primary_key=True)
    room_name: Mapped[str] = mapped_column(String(80), unique=True)
    room_type: Mapped[str] = mapped_column(String(50))
    capacity: Mapped[int] = mapped_column(Integer)

    __table_args__ = (CheckConstraint("capacity > 0"),)

    events: Mapped[list["ScheduledEvent"]] = relationship(back_populates="room")

# 4. SCHEDULED EVENTS, PT SESSIONS AND CLASSES
class ScheduledEvent(Base):
    __tablename__ = "scheduled_events"
    
    event_id: Mapped[int] = mapped_column(primary_key=True)
    trainer_id: Mapped[int] = mapped_column(ForeignKey("trainers.trainer_id"))
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.room_id"))
    event_type: Mapped[str] = mapped_column(String(20))
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="SCHEDULED")
    
    __table_args__ = (
        CheckConstraint("end_time > start_time"),
        CheckConstraint("event_type IN ('PT', 'CLASS')"),
        CheckConstraint("status IN ('SCHEDULED', 'COMPLETED', 'CANCELLED')"),
    )
    
    trainer: Mapped["Trainer"] = relationship(back_populates="events")
    room: Mapped["Room"] = relationship(back_populates="events")
    pt_session: Mapped["PTSession | None"] = relationship(back_populates="event", uselist=False)
    class_session: Mapped["ClassSession | None"] = relationship(back_populates="event", uselist=False)

class PTSession(Base):
    __tablename__ = "pt_sessions"
    
    event_id: Mapped[int] = mapped_column(ForeignKey("scheduled_events.event_id"), primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id"))
    event: Mapped["ScheduledEvent"] = relationship(back_populates="pt_session")
    member: Mapped["Member"] = relationship(back_populates="pt_sessions")

class ClassType(Base):
    __tablename__ = "class_types"
    
    class_type_id: Mapped[int] = mapped_column(primary_key=True)
    class_name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(500))
    default_capacity: Mapped[int] = mapped_column(Integer)
    
    __table_args__ = (CheckConstraint("default_capacity > 0"),)

    sessions: Mapped[list["ClassSession"]] = relationship(back_populates="class_type")

class ClassSession(Base):
    __tablename__ = "class_sessions"
    
    event_id: Mapped[int] = mapped_column(ForeignKey("scheduled_events.event_id"), primary_key=True)
    class_type_id: Mapped[int] = mapped_column(ForeignKey("class_types.class_type_id"))
    capacity: Mapped[int] = mapped_column(Integer)
    
    __table_args__ = (CheckConstraint("capacity > 0"),)

    event: Mapped["ScheduledEvent"] = relationship(back_populates="class_session")
    class_type: Mapped["ClassType"] = relationship(back_populates="sessions")
    registrations: Mapped[list["ClassRegistration"]] = relationship(back_populates="class_session")

class ClassRegistration(Base):
    __tablename__ = "class_registrations"
    
    registration_id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("class_sessions.event_id"))
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id"))
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status: Mapped[str] = mapped_column(String(20), default="REGISTERED")
    
    __table_args__ = (
        UniqueConstraint("event_id", "member_id"),
        CheckConstraint(
            "status IN ('REGISTERED', 'CANCELLED', 'ATTENDED')"
        ),
    )
    
    class_session: Mapped["ClassSession"] = relationship(back_populates="registrations")
    member: Mapped["Member"] = relationship(back_populates="registrations")

# 5. BILLING AND PAYMENTS
class Invoice(Base):
    __tablename__ = "invoices"
    
    invoice_id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.member_id"))
    issue_date: Mapped[date] = mapped_column(Date, server_default=func.current_date())
    due_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="UNPAID")
    
    __table_args__ = (CheckConstraint("status IN ('UNPAID', 'PARTIAL', 'PAID', 'CANCELLED')"),)
    
    member: Mapped["Member"] = relationship(back_populates="invoices")
    items: Mapped[list["InvoiceItem"]] = relationship(back_populates="invoice")
    payments: Mapped[list["Payment"]] = relationship(back_populates="invoice")

class InvoiceItem(Base):
    __tablename__ = "invoice_items"
    
    item_id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.invoice_id"))
    description: Mapped[str] = mapped_column(String(200))
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    
    __table_args__ = (
        CheckConstraint("quantity > 0"),
        CheckConstraint("unit_price >= 0"),
    )
    
    invoice: Mapped["Invoice"] = relationship(back_populates="items")

class Payment(Base):
    __tablename__ = "payments"
    
    payment_id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.invoice_id"))
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    payment_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    payment_method: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(20), default="COMPLETED")
    
    __table_args__ = (
        CheckConstraint("amount > 0"),
        CheckConstraint("status IN ('PENDING', 'COMPLETED', 'FAILED', 'REFUNDED')"),
    )
    
    invoice: Mapped["Invoice"] = relationship(back_populates="payments")