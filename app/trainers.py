from datetime import datetime
from sqlalchemy import select, or_
from .database import SessionLocal
from models import (
    Trainer,
    TrainerAvailability,
    ScheduledEvent,
    Room,
    Member,
    User
)

def select_trainer():
    with SessionLocal() as session:
        trainers = session.scalars(select(Trainer).order_by(Trainer.trainer_id)).all()
        
        if not trainers:
            print("No trainers found.")
            return None
        
        print("\nAvailable Trainers")
        
        for trainer in trainers:
            print(f"{trainer.trainer_id}. "f"{trainer.first_name} {trainer.last_name}")
        
        try:
            trainer_id = int(input("\nEnter Trainer ID: "))
        except ValueError:
            print("Invalid ID.")
            return None
        
        if session.get(Trainer, trainer_id):
            return trainer_id
        
        print("Trainer not found.")
        return None

def set_availability(trainer_id):
    print("\n========== SET AVAILABILITY ==========")
    print("Enter dates using YYYY-MM-DD HH:MM")
    
    try:
        start_time = datetime.strptime(input("Start time: "), "%Y-%m-%d %H:%M")
        end_time = datetime.strptime(input("End time: "), "%Y-%m-%d %H:%M")
    
    except ValueError:
        print("Invalid date or time format.")
        return
    
    if end_time <= start_time:
        print("End time must be after start time.")
        return
    
    with SessionLocal() as session:
        trainer = session.get(Trainer, trainer_id)
        
        if not trainer:
            print("Trainer not found.")
            return
        
        availability = TrainerAvailability(trainer_id=trainer_id, start_time=start_time, end_time=end_time)
        
        session.add(availability)
        session.commit()
        
        print("Availability added successfully.")

def view_schedule(trainer_id):
    with SessionLocal() as session:
        trainer = session.get(Trainer, trainer_id)
        
        if not trainer:
            print("Trainer not found.")
            return
        
        events = session.scalars(
            select(ScheduledEvent)
            .where(ScheduledEvent.trainer_id == trainer_id)
            .order_by(ScheduledEvent.start_time)
        ).all()

        print(f"\n========== SCHEDULE: "f"{trainer.first_name} {trainer.last_name} ==========")
        
        if not events:
            print("No scheduled events.")
            return
        
        for event in events:
            room = session.get(Room, event.room_id)
            
            print(f"\nEvent ID: {event.event_id}")
            print(f"Type: {event.event_type}")
            print(f"Room: {room.room_name if room else 'Unknown'}")
            print(f"Start: {event.start_time}")
            print(f"End: {event.end_time}")
            print(f"Status: {event.status}")

def search_members():
    search = input("\nEnter member ID or name: ").strip()
    
    if not search:
        print("Search cannot be blank.")
        return
    
    with SessionLocal() as session:
        query = select(Member).join(User, Member.user_id == User.user_id)
        
        if search.isdigit():
            query = query.where(Member.member_id == int(search))
        else:
            query = query.where(
                or_(
                    Member.first_name.ilike(f"%{search}%"),
                    Member.last_name.ilike(f"%{search}%")
                )
            )
        
        members = session.scalars(query.order_by(Member.last_name, Member.first_name)).all()
        
        if not members:
            print("No matching members found.")
            return
        
        print("\n========== MEMBER SEARCH RESULTS ==========")
        
        for member in members:
            user = session.get(User, member.user_id)
            
            print(f"\nMember ID: {member.member_id}")
            print(f"Name: {member.first_name} {member.last_name}")
            print(f"Email: {user.email if user else 'Unknown'}")
            print(f"Phone: {member.phone or 'N/A'}")