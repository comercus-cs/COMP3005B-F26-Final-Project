from .database import initialize_database, engine
from sqlalchemy import text
from .members import (
    select_member,
    view_dashboard,
    update_profile,
    manage_fitness_goals,
    record_health_metrics,
    view_health_history
)
from .trainers import (
    select_trainer,
    set_availability,
    view_schedule,
    search_members
)
from .admins import (
    manage_classes,
    manage_billing
)
from .populate import populate_test_data

def getInput():
    print()
    try:
        return int(input("Enter your choice: "))
    except ValueError:
        return -1

def adminUser():
    print("1. Manage Classes")
    print("2. Manage Billing")
    print("0. Logout")
    return getInput()

def trainerUser():
    print("1. Set Availability")
    print("2. View Schedule")
    print("3. Search Members")
    print("0. Logout")
    return getInput()

def memberUser():
    print("1. View Dashboard")
    print("2. Update Profile")
    print("3. Manage Fitness Goals")
    print("4. Record Health Metrics")
    print("5. View Health History")
    print("0. Logout")
    return getInput()

def selectUser():
    print("1. Member Login")
    print("2. Trainer Login")
    print("3. Administrator Login")
    print("0. Exit")
    return getInput()

def runTrainerMenu():
    trainer_id = select_trainer()
    
    if trainer_id is None:
        return
    
    while True:
        choice = trainerUser()
        
        if choice == 0:
            break
        elif choice == 1:
            set_availability(trainer_id)
        elif choice == 2:
            view_schedule(trainer_id)
        elif choice == 3:
            search_members()
        else:
            print("Invalid choice.")

def runAdminMenu():
    while True:
        choice = adminUser()
        
        if choice == 0:
            break
        elif choice == 1:
            manage_classes()
        elif choice == 2:
            manage_billing()
        else:
            print("Invalid choice.")

def runMemberMenu():
    member_id = select_member()
    
    if member_id is None:
        return
    
    while True:
        choice = memberUser()
        
        if choice == 0:
            break
        elif choice == 1:
            view_dashboard(member_id)
        elif choice == 2:
            update_profile(member_id)
        elif choice == 3:
            manage_fitness_goals(member_id)
        elif choice == 4:
            record_health_metrics(member_id)
        elif choice == 5:
            view_health_history(member_id)
        else:
            print("Invalid choice.")

def mainMenu():
    print("Welcome.")
    while True:
        choice = selectUser()
        
        if choice == 0:
            print("Goodbye!")
            break
        elif choice == 1:
            runMemberMenu()
        elif choice == 2:
            runTrainerMenu()
        elif choice == 3:
            runAdminMenu()
        else:
            print("Invalid choice.")

def startUp():
    try:
        initialize_database()

        # Test database connection
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        
        print("Health and Fitness Club Management System")
        print("Database connection successful.")
        print("Database tables initialized.")
        
        return True
    
    except Exception as error:
        print("Database initialization failed:")
        print(error)
        return False

def main():
    if startUp():
        populate_test_data()
        mainMenu()

if __name__ == "__main__":
    main()