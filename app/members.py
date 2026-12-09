from datetime import datetime
from decimal import Decimal, InvalidOperation
from sqlalchemy import select
from .database import SessionLocal
from models import (
    Member,
    FitnessGoal,
    HealthMetric,
    PTSession,
    ScheduledEvent,
    ClassRegistration,
    ClassSession,
    ClassType
)

# Helper functions
def get_number(prompt, allow_blank=False):
    while True:
        value = input(prompt).strip()
        
        if allow_blank and value == "":
            return None
        
        try:
            return Decimal(value)
        except InvalidOperation:
            print("Please enter a valid number.")

def get_member(member_id):
    with SessionLocal() as session:
        return session.get(Member, member_id)

def select_member():
    """Select an existing member for demonstration purposes."""

    with SessionLocal() as session:
        members = session.scalars(select(Member).order_by(Member.member_id)).all()

        if not members:
            print("There are no registered members.")
            return None
        
        print("\nAvailable Members")
        print("-----------------")

        for member in members:
            print(f"{member.member_id}. "f"{member.first_name} {member.last_name}")
        
        while True:
            try:
                member_id = int(input("\nEnter Member ID: "))
            except ValueError:
                print("Please enter a valid ID.")
                continue

            if session.get(Member, member_id):
                return member_id
            
            print("Member not found.")

# 1. View Dashboard
def view_dashboard(member_id):
    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if not member:
            print("Member not found.")
            return
        
        print("\n========== MEMBER DASHBOARD ==========")
        print(f"Member: {member.first_name} {member.last_name}")
        print(f"Member ID: {member.member_id}")

        # Fitness goals
        goals = session.scalars(
            select(FitnessGoal).where(
                FitnessGoal.member_id == member_id,
                FitnessGoal.status == "ACTIVE"
            )
        ).all()

        print("\nActive Fitness Goals:")

        if goals:
            for goal in goals:
                print(f"- {goal.goal_type}: "f"Target {goal.target_value}")
        else:
            print("No active fitness goals.")
        
        # Latest health metric
        latest_metric = session.scalar(
            select(HealthMetric)
            .where(HealthMetric.member_id == member_id)
            .order_by(HealthMetric.recorded_at.desc())
            .limit(1)
        )

        print("\nLatest Health Metrics:")

        if latest_metric:
            print(f"Recorded: {latest_metric.recorded_at}")
            print(f"Weight: {latest_metric.weight or 'N/A'} kg")
            print(f"Height: {latest_metric.height or 'N/A'} cm")
            print(f"Heart Rate: {latest_metric.heart_rate or 'N/A'} bpm")
            print(f"Body Fat: "f"{latest_metric.body_fat_percentage or 'N/A'}%")
        else:
            print("No health metrics recorded.")

        # Upcoming personal training sessions
        now = datetime.now().astimezone()
        pt_sessions = session.scalars(
            select(ScheduledEvent)
            .join(
                PTSession,
                PTSession.event_id == ScheduledEvent.event_id
            )
            .where(
                PTSession.member_id == member_id,
                ScheduledEvent.status == "SCHEDULED",
                ScheduledEvent.start_time >= now
            )
            .order_by(ScheduledEvent.start_time)
        ).all()

        print("\nUpcoming Personal Training Sessions:")

        if pt_sessions:
            for event in pt_sessions:
                print(f"- {event.start_time} "f"to {event.end_time}")
        else:
            print("No upcoming personal training sessions.")
        print("======================================")

# 2. Update Profile
def update_profile(member_id):
    with SessionLocal() as session:
        member = session.get(Member, member_id)
        
        if not member:
            print("Member not found.")
            return
        
        print("\n========== UPDATE PROFILE ==========")
        print("Leave a field blank to keep its current value.")

        first_name = input(f"First Name ({member.first_name}): ").strip()
        last_name = input(f"Last Name ({member.last_name}): ").strip()
        phone = input(f"Phone ({member.phone or 'None'}): ").strip()
        gender = input(f"Gender ({member.gender or 'None'}): ").strip()

        if first_name:
            member.first_name = first_name
        if last_name:
            member.last_name = last_name
        if phone:
            member.phone = phone
        if gender:
            member.gender = gender
        
        session.commit()

        print("Profile updated successfully.")

# 3. Manage Fitness Goals
def manage_fitness_goals(member_id):
    while True:
        print("\n========== FITNESS GOALS ==========")
        print("1. View Goals")
        print("2. Add Goal")
        print("3. Update Goal Status")
        print("0. Return")

        try:
            choice = int(input("Enter your choice: "))
        except ValueError:
            print("Invalid choice.")
            continue

        if choice == 0:
            break
        elif choice == 1:
            view_fitness_goals(member_id)
        elif choice == 2:
            add_fitness_goal(member_id)
        elif choice == 3:
            update_fitness_goal(member_id)
        else:
            print("Invalid choice.")

def view_fitness_goals(member_id):
    with SessionLocal() as session:
        goals = session.scalars(
            select(FitnessGoal)
            .where(FitnessGoal.member_id == member_id)
            .order_by(FitnessGoal.created_at.desc())
        ).all()

        print("\nYour Fitness Goals")

        if not goals:
            print("No goals found.")
            return
        
        for goal in goals:
            print(f"\nGoal ID: {goal.goal_id}")
            print(f"Type: {goal.goal_type}")
            print(f"Starting Value: {goal.starting_value or 'N/A'}")
            print(f"Target Value: {goal.target_value}")
            print(f"Status: {goal.status}")
            print(f"Created: {goal.created_at}")
            print(f"Target Date: {goal.target_date or 'N/A'}")

def add_fitness_goal(member_id):
    goal_type = input("Goal Type: ").strip()

    if not goal_type:
        print("Goal type cannot be blank.")
        return
    
    starting_value = get_number("Starting Value (leave blank if unknown): ", allow_blank=True)

    target_value = get_number("Target Value: ")

    if target_value is None or target_value <= 0:
        print("Target value must be greater than zero.")
        return
    
    target_date = input("Target Date (YYYY-MM-DD, optional): ").strip()

    parsed_date = None

    if target_date:
        try:
            parsed_date = datetime.strptime(target_date, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date format.")
            return
    
    with SessionLocal() as session:
        goal = FitnessGoal(
            member_id=member_id,
            goal_type=goal_type,
            starting_value=starting_value,
            target_value=target_value,
            target_date=parsed_date,
            status="ACTIVE"
        )
        session.add(goal)
        session.commit()
        print("Fitness goal added successfully.")

def update_fitness_goal(member_id):
    view_fitness_goals(member_id)

    try:
        goal_id = int(input("\nEnter Goal ID to update: "))
    except ValueError:
        print("Invalid goal ID.")
        return
    
    print("\n1. Active")
    print("2. Completed")
    print("3. Abandoned")

    try:
        choice = int(input("Select new status: "))
    except ValueError:
        print("Invalid choice.")
        return
    
    statuses = {
        1: "ACTIVE",
        2: "COMPLETED",
        3: "ABANDONED"
    }

    if choice not in statuses:
        print("Invalid choice.")
        return
    
    with SessionLocal() as session:
        goal = session.scalar(
            select(FitnessGoal).where(
                FitnessGoal.goal_id == goal_id,
                FitnessGoal.member_id == member_id
            )
        )

        if not goal:
            print("Goal not found.")
            return
        
        goal.status = statuses[choice]
        session.commit()
        print("Goal status updated successfully.")

# 4. Record Health Metrics
def record_health_metrics(member_id):
    print("\n========== RECORD HEALTH METRICS ==========")
    print("Leave a field blank if you do not want to record it.")

    weight = get_number("Weight (kg): ", allow_blank=True)
    height = get_number("Height (cm): ", allow_blank=True)
    heart_rate = get_number("Heart Rate (bpm): ", allow_blank=True)
    body_fat = get_number("Body Fat Percentage: ", allow_blank=True)

    if all(
        value is None
        for value in (weight, height, heart_rate, body_fat)
    ):
        print("You must enter at least one metric.")
        return
    
    if weight is not None and weight <= 0:
        print("Weight must be positive.")
        return
    if height is not None and height <= 0:
        print("Height must be positive.")
        return
    if heart_rate is not None:
        if heart_rate <= 0 or heart_rate != heart_rate.to_integral_value():
            print("Heart rate must be a positive whole number.")
            return
    if body_fat is not None and not (0 <= body_fat <= 100):
        print("Body fat percentage must be between 0 and 100.")
        return
    
    with SessionLocal() as session:
        metric = HealthMetric(
            member_id=member_id,
            weight=weight,
            height=height,
            heart_rate=int(heart_rate) if heart_rate is not None else None,
            body_fat_percentage=body_fat
        )
        session.add(metric)
        session.commit()
        print("Health metrics recorded successfully.")

# 5. View Health History
def view_health_history(member_id):
    with SessionLocal() as session:
        metrics = session.scalars(
            select(HealthMetric)
            .where(HealthMetric.member_id == member_id)
            .order_by(HealthMetric.recorded_at.desc())
        ).all()
        print("\n========== HEALTH HISTORY ==========")
        if not metrics:
            print("No health history found.")
            return
        
        for metric in metrics:
            print(f"\nRecorded: {metric.recorded_at}")
            print(f"Weight: {metric.weight or 'N/A'} kg")
            print(f"Height: {metric.height or 'N/A'} cm")
            print(f"Heart Rate: {metric.heart_rate or 'N/A'} bpm")
            print(f"Body Fat: "f"{metric.body_fat_percentage or 'N/A'}%")
        print("====================================")