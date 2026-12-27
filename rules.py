from decimal import Decimal, InvalidOperation

def borrowing_limit(class_no, lower, upper):
    return lower if int(class_no) <= 8 else upper

def validate_issue(student, book, current, limit):
    if not student or student["status"] != "Active":
        raise ValueError("Student must exist and be Active.")
    if not book or book["available_copies"] < 1:
        raise ValueError("No available copy of this book.")
    if len(current) >= limit:
        raise ValueError("Student has reached the borrowing limit.")
    if any(row["book_id"] == book["book_id"] for row in current):
        raise ValueError("Student already has this book.")

def overdue_fine(due, today, grace, rate):
    days = max(0, (today-due).days-int(grace))
    return days, Decimal(str(rate))*days

def nonnegative_amount(value):
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("Enter a valid amount.") from None
    if not amount.is_finite() or amount < 0:
        raise ValueError("Enter a nonnegative amount.")
    return amount
