from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from sqlalchemy import select, func
from .database import SessionLocal
from models import (
    Member,
    Trainer,
    Room,
    ScheduledEvent,
    ClassType,
    ClassSession,
    Invoice,
    InvoiceItem,
    Payment
)

# Helper functions
def get_decimal(prompt):
    try:
        return Decimal(input(prompt))
    except InvalidOperation:
        print("Invalid amount.")
        return None

def get_datetime(prompt):
    try:
        return datetime.strptime(
            input(prompt), "%Y-%m-%d %H:%M"
        )
    except ValueError:
        print("Invalid date or time. Use YYYY-MM-DD HH:MM.")
        return None

# CLASS MANAGEMENT
def manage_classes():
    while True:
        print("\n========== MANAGE CLASSES ==========")
        print("1. View Class Types")
        print("2. Add Class Type")
        print("3. Schedule Class")
        print("0. Return")
        
        try:
            choice = int(input("Enter your choice: "))
        except ValueError:
            print("Invalid choice.")
            continue
        
        if choice == 0:
            break
        elif choice == 1:
            view_class_types()
        elif choice == 2:
            add_class_type()
        elif choice == 3:
            schedule_class()
        else:
            print("Invalid choice.")

def view_class_types():
    with SessionLocal() as session:
        classes = session.scalars(select(ClassType).order_by(ClassType.class_name)).all()

        print("\n========== CLASS TYPES ==========")
        if not classes:
            print("No class types found.")
            return
        
        for class_type in classes:
            print(f"\nID: {class_type.class_type_id}")
            print(f"Name: {class_type.class_name}")
            print(f"Description: {class_type.description or 'N/A'}")
            print(f"Default Capacity: {class_type.default_capacity}")

def add_class_type():
    name = input("Class Name: ").strip()
    description = input("Description: ").strip()

    try:
        capacity = int(input("Default Capacity: "))
    except ValueError:
        print("Capacity must be a whole number.")
        return
    
    if not name or capacity <= 0:
        print("Invalid class information.")
        return
    
    with SessionLocal() as session:
        class_type = ClassType(
            class_name=name,
            description=description or None,
            default_capacity=capacity
        )

        session.add(class_type)
        session.commit()

        print("Class type added successfully.")
        print(f"Class Type ID: {class_type.class_type_id}")

def schedule_class():
    print("\n========== SCHEDULE CLASS ==========")
    try:
        class_type_id = int(input("Class Type ID: "))
        trainer_id = int(input("Trainer ID: "))
        room_id = int(input("Room ID: "))
    except ValueError:
        print("IDs must be whole numbers.")
        return
    
    start_time = get_datetime("Start time (YYYY-MM-DD HH:MM): ")
    if start_time is None:
        return
    
    end_time = get_datetime("End time (YYYY-MM-DD HH:MM): ")
    if end_time is None:
        return
    
    if end_time <= start_time:
        print("End time must be after start time.")
        return
    
    try:
        capacity = int(input("Class Capacity: "))
    except ValueError:
        print("Capacity must be a whole number.")
        return
    
    with SessionLocal() as session:
        class_type = session.get(ClassType, class_type_id)
        trainer = session.get(Trainer, trainer_id)
        room = session.get(Room, room_id)

        if not class_type:
            print("Class type not found.")
            return
        
        if not trainer:
            print("Trainer not found.")
            return
        
        if not room:
            print("Room not found.")
            return
        
        if capacity <= 0 or capacity > room.capacity:
            print("Invalid capacity for the selected room.")
            return
        
        event = ScheduledEvent(
            trainer_id=trainer_id,
            room_id=room_id,
            event_type="CLASS",
            start_time=start_time,
            end_time=end_time,
            status="SCHEDULED"
        )

        session.add(event)
        session.flush()

        class_session = ClassSession(
            event_id=event.event_id,
            class_type_id=class_type_id,
            capacity=capacity
        )

        session.add(class_session)
        session.commit()

        print("Class scheduled successfully.")
        print(f"Event ID: {event.event_id}")

# BILLING MANAGEMENT
def manage_billing():
    while True:
        print("\n========== MANAGE BILLING ==========")
        print("1. View Member Invoices")
        print("2. Create Invoice")
        print("3. Record Payment")
        print("0. Return")

        try:
            choice = int(input("Enter your choice: "))
        except ValueError:
            print("Invalid choice.")
            continue

        if choice == 0:
            break
        elif choice == 1:
            view_invoices()
        elif choice == 2:
            create_invoice()
        elif choice == 3:
            record_payment()
        else:
            print("Invalid choice.")

def view_invoices():
    try:
        member_id = int(input("Enter Member ID: "))
    except ValueError:
        print("Invalid member ID.")
        return
    
    with SessionLocal() as session:
        member = session.get(Member, member_id)
        
        if not member:
            print("Member not found.")
            return
        
        invoices = session.scalars(
            select(Invoice)
            .where(Invoice.member_id == member_id)
            .order_by(Invoice.issue_date.desc())
        ).all()

        print(
            f"\n========== INVOICES FOR "
            f"{member.first_name} {member.last_name} =========="
        )

        if not invoices:
            print("No invoices found.")
            return
        
        for invoice in invoices:
            total = session.scalar(
                select(
                    func.coalesce(
                        func.sum(
                            InvoiceItem.quantity *
                            InvoiceItem.unit_price
                        ), 0
                    )
                ).where(
                    InvoiceItem.invoice_id == invoice.invoice_id
                )
            )

            print(f"\nInvoice ID: {invoice.invoice_id}")
            print(f"Issue Date: {invoice.issue_date}")
            print(f"Due Date: {invoice.due_date}")
            print(f"Total: ${total}")
            print(f"Status: {invoice.status}")

def create_invoice():
    try:
        member_id = int(input("Enter Member ID: "))
    except ValueError:
        print("Invalid member ID.")
        return
    
    description = input("Charge Description: ").strip()

    if not description:
        print("Description cannot be blank.")
        return
    
    try:
        quantity = int(input("Quantity: "))
    except ValueError:
        print("Invalid quantity.")
        return
    
    if quantity <= 0:
        print("Quantity must be positive.")
        return
    
    unit_price = get_decimal("Unit Price: ")

    if unit_price is None or unit_price < 0:
        print("Invalid unit price.")
        return
    
    with SessionLocal() as session:
        member = session.get(Member, member_id)

        if not member:
            print("Member not found.")
            return
        
        invoice = Invoice(
            member_id=member_id,
            issue_date=date.today(),
            due_date=date.today(),
            status="UNPAID"
        )

        session.add(invoice)
        session.flush()

        item = InvoiceItem(
            invoice_id=invoice.invoice_id,
            description=description,
            quantity=quantity,
            unit_price=unit_price
        )

        session.add(item)
        session.commit()

        print("Invoice created successfully.")
        print(f"Invoice ID: {invoice.invoice_id}")

def record_payment() -> None:
    try:
        invoice_id = int(input("Enter Invoice ID: "))
    except ValueError:
        print("Invalid invoice ID.")
        return
    
    amount = get_decimal("Payment Amount: ")

    if amount is None or amount <= 0:
        print("Payment must be greater than zero.")
        return
    
    payment_method = input("Payment Method: ").strip()

    if not payment_method:
        print("Payment method cannot be blank.")
        return
    
    with SessionLocal() as session:
        invoice = session.get(Invoice, invoice_id)

        if not invoice:
            print("Invoice not found.")
            return
        
        if invoice.status in ("PAID", "CANCELLED"):
            print("This invoice cannot receive payments.")
            return
        
        total = session.scalar(
            select(
                func.coalesce(
                    func.sum(
                        InvoiceItem.quantity *
                        InvoiceItem.unit_price
                    ), 0
                )
            ).where(
                InvoiceItem.invoice_id == invoice_id
            )
        )

        paid = session.scalar(
            select(
                func.coalesce(func.sum(Payment.amount), 0)
            ).where(
                Payment.invoice_id == invoice_id,
                Payment.status == "COMPLETED"
            )
        )

        balance = Decimal(str(total)) - Decimal(str(paid))

        if amount > balance:
            print(f"Outstanding balance is ${balance}.")
            return
        
        payment = Payment(
            invoice_id=invoice_id,
            amount=amount,
            payment_date=datetime.now(),
            payment_method=payment_method,
            status="COMPLETED"
        )

        session.add(payment)

        new_paid = Decimal(str(paid)) + amount

        if new_paid >= Decimal(str(total)):
            invoice.status = "PAID"
        else:
            invoice.status = "PARTIAL"
        
        session.commit()

        print("Payment recorded successfully.")
        print(f"Remaining Balance: ${balance - amount}")
        print(f"Invoice Status: {invoice.status}")