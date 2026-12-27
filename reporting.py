from database import query
from datetime import date
from decimal import Decimal
import config

def dashboard():
    return query("""SELECT
      (SELECT COALESCE(SUM(total_copies),0) FROM books) AS books,
      (SELECT COUNT(*) FROM loans WHERE status='Issued') AS issued,
      (SELECT COUNT(*) FROM loans WHERE status='Issued' AND due_date < CURDATE()) AS overdue,
      (SELECT COUNT(*) FROM students) AS students,
      (SELECT COALESCE(SUM(amount),0) FROM fines WHERE status='Unpaid') AS fines""")[0]

def report(kind, class_no="", section="", student_id=""):
    filters, args = [], []
    for col, val in (("s.class_no",class_no),("s.section",section),("s.student_id",student_id)):
        if val:
            filters.append(col+"=%s")
            args.append(val)
    where = (" AND "+" AND ".join(filters)) if filters else ""
    if kind in ("Issued","Overdue","History"):
        status = "" if kind == "History" else " AND l.status='Issued'"
        if kind == "Overdue":
            status += " AND l.due_date < CURDATE()"
        rows = query("""SELECT l.loan_id,l.student_id,s.name,s.class_no,s.section,l.book_id,b.title,
          l.issue_date,l.due_date,l.return_date,l.status FROM loans l
          JOIN students s ON s.student_id=l.student_id JOIN books b ON b.book_id=l.book_id
          WHERE 1=1"""+status+where+" ORDER BY l.due_date",tuple(args))
        if kind == "Overdue":
            for r in rows:
                days = max(0,(date.today()-r["due_date"]).days-config.GRACE_DAYS)
                r["overdue_days"] = days
                r["estimated_fine"] = Decimal(config.DAILY_FINE)*days
        return rows
    if kind == "Unpaid Fines":
        return query("""SELECT f.fine_id,l.student_id,s.name,s.class_no,s.section,b.title,f.kind,f.amount,f.status
          FROM fines f JOIN loans l ON l.loan_id=f.loan_id JOIN students s ON s.student_id=l.student_id
          JOIN books b ON b.book_id=l.book_id WHERE f.status='Unpaid'"""+where+" ORDER BY s.class_no,s.section,s.name",tuple(args))
    if kind == "Class No-Dues":
        return query("""SELECT s.student_id,s.name,s.class_no,s.section,s.roll_no,
          (SELECT COUNT(*) FROM loans l WHERE l.student_id=s.student_id AND l.status='Issued') AS pending_books,
          (SELECT COALESCE(SUM(f.amount),0) FROM fines f JOIN loans l ON l.loan_id=f.loan_id
           WHERE l.student_id=s.student_id AND f.status='Unpaid') AS unpaid_fines
          FROM students s WHERE 1=1"""+where+" ORDER BY s.class_no,s.section,s.roll_no",tuple(args))
    raise ValueError("Unknown report.")
