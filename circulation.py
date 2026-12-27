from datetime import date, timedelta
from decimal import Decimal
from database import connection, query, execute
import config
from rules import borrowing_limit, validate_issue, overdue_fine, nonnegative_amount

def issue(student_id, book_id):
    today = date.today()
    with connection() as conn:
        c = conn.cursor(dictionary=True)
        try:
            c.execute("SELECT * FROM students WHERE student_id=%s FOR UPDATE",(student_id,))
            student = c.fetchone()
            if not student or student["status"] != "Active":
                raise ValueError("Student must exist and be Active.")
            c.execute("SELECT * FROM books WHERE book_id=%s FOR UPDATE",(book_id,))
            book = c.fetchone()
            if not book or book["available_copies"] < 1:
                raise ValueError("No available copy of this book.")
            c.execute("SELECT book_id FROM loans WHERE student_id=%s AND status='Issued'",(student_id,))
            current = c.fetchall()
            limit = borrowing_limit(student["class_no"], config.LOWER_CLASS_LIMIT, config.UPPER_CLASS_LIMIT)
            validate_issue(student, book, current, limit)
            c.execute("INSERT INTO loans (student_id,book_id,issue_date,due_date) VALUES (%s,%s,%s,%s)",(student_id,book_id,today,today+timedelta(days=config.LOAN_DAYS)))
            c.execute("UPDATE books SET available_copies=available_copies-1 WHERE book_id=%s",(book_id,))
        finally:
            c.close()

def finish(loan_id, outcome="Returned", penalty="0"):
    if outcome not in ("Returned","Lost","Damaged"):
        raise ValueError("Invalid return outcome.")
    penalty = nonnegative_amount(penalty)
    today = date.today()
    with connection() as conn:
        c = conn.cursor(dictionary=True)
        try:
            c.execute("SELECT * FROM loans WHERE loan_id=%s FOR UPDATE",(loan_id,))
            loan = c.fetchone()
            if not loan or loan["status"] != "Issued":
                raise ValueError("This loan is no longer active.")
            days, amount = overdue_fine(loan["due_date"], today, config.GRACE_DAYS, config.DAILY_FINE)
            c.execute("UPDATE loans SET status=%s,return_date=%s WHERE loan_id=%s",(outcome,today,loan_id))
            if outcome == "Returned":
                c.execute("UPDATE books SET available_copies=available_copies+1 WHERE book_id=%s",(loan["book_id"],))
            elif outcome == "Lost":
                c.execute("UPDATE books SET lost_copies=lost_copies+1 WHERE book_id=%s",(loan["book_id"],))
            else:
                c.execute("UPDATE books SET damaged_copies=damaged_copies+1 WHERE book_id=%s",(loan["book_id"],))
            if amount > 0:
                c.execute("INSERT INTO fines (loan_id,amount,kind) VALUES (%s,%s,'Overdue')",(loan_id,amount))
            if outcome != "Returned" and penalty > 0:
                c.execute("INSERT INTO fines (loan_id,amount,kind) VALUES (%s,%s,%s)",(loan_id,penalty,"Replacement" if outcome=="Lost" else "Damage"))
        finally:
            c.close()

def renew(loan_id):
    with connection() as conn:
        c = conn.cursor(dictionary=True)
        try:
            c.execute("SELECT * FROM loans WHERE loan_id=%s FOR UPDATE",(loan_id,))
            loan = c.fetchone()
            if not loan or loan["status"] != "Issued":
                raise ValueError("This loan is no longer active.")
            if loan["renewals"] >= config.MAX_RENEWALS:
                raise ValueError("Maximum renewals reached.")
            c.execute("UPDATE loans SET due_date=%s,renewals=renewals+1 WHERE loan_id=%s",(loan["due_date"]+timedelta(days=config.LOAN_DAYS),loan_id))
        finally:
            c.close()

def active(search=""):
    s = "%"+search+"%"
    return query("SELECT l.loan_id,l.student_id,s.name,s.class_no,s.section,l.book_id,b.title,l.issue_date,l.due_date,l.renewals FROM loans l JOIN students s ON s.student_id=l.student_id JOIN books b ON b.book_id=l.book_id WHERE l.status='Issued' AND (l.student_id LIKE %s OR l.book_id LIKE %s OR s.name LIKE %s) ORDER BY l.due_date LIMIT 1000",(s,s,s))

def settle(fine_id):
    execute("UPDATE fines SET status='Paid',settled_date=%s WHERE fine_id=%s AND status='Unpaid'",(date.today(),fine_id))
