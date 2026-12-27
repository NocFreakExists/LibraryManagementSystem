from database import query, execute

STUDENT_FIELDS = ("student_id", "roll_no", "name", "class_no", "section", "contact_no", "status")
BOOK_FIELDS = ("book_id", "title", "author", "publisher", "isbn", "subject", "rack_no")

def students(search=""):
    s = "%" + search + "%"
    return query("SELECT * FROM students WHERE student_id LIKE %s OR name LIKE %s OR CAST(class_no AS CHAR) LIKE %s OR section LIKE %s OR CAST(roll_no AS CHAR) LIKE %s ORDER BY class_no,section,roll_no LIMIT 1000", (s,)*5)

def save_student(data, update=False):
    if not data["student_id"].strip() or not data["name"].strip() or not data["section"].strip():
        raise ValueError("Student ID, name and section are required.")
    if int(data["roll_no"]) < 1 or not 1 <= int(data["class_no"]) <= 12:
        raise ValueError("Enter a positive roll number and class 1–12.")
    vals = tuple(data[k] for k in STUDENT_FIELDS)
    if update:
        execute("UPDATE students SET roll_no=%s,name=%s,class_no=%s,section=%s,contact_no=%s,status=%s WHERE student_id=%s", vals[1:]+vals[:1])
    else:
        execute("INSERT INTO students (student_id,roll_no,name,class_no,section,contact_no,status) VALUES (%s,%s,%s,%s,%s,%s,%s)", vals)

def delete_student(identifier):
    execute("DELETE FROM students WHERE student_id=%s", (identifier,))

def books(search=""):
    s = "%" + search + "%"
    return query("SELECT * FROM books WHERE book_id LIKE %s OR title LIKE %s OR author LIKE %s OR subject LIKE %s OR isbn LIKE %s ORDER BY title LIMIT 1000", (s,)*5)

def save_book(data, update=False):
    if not all(data[k].strip() for k in ("book_id","title","author")):
        raise ValueError("Book ID, title and author are required.")
    total = int(data["total_copies"])
    if total < 1:
        raise ValueError("Total copies must be positive.")
    vals = tuple(data[k] for k in BOOK_FIELDS)
    if update:
        from database import connection
        with connection() as conn:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute("SELECT * FROM books WHERE book_id=%s FOR UPDATE", (vals[0],))
                old = cur.fetchone()
                if not old:
                    raise ValueError("Book not found.")
                available = old["available_copies"] + total - old["total_copies"]
                if available < 0:
                    raise ValueError("Total cannot be below copies already in use or unavailable.")
                cur.execute("UPDATE books SET title=%s,author=%s,publisher=%s,isbn=%s,subject=%s,rack_no=%s,total_copies=%s,available_copies=%s WHERE book_id=%s", vals[1:]+(total,available,vals[0]))
            finally:
                cur.close()
    else:
        execute("INSERT INTO books (book_id,title,author,publisher,isbn,subject,rack_no,total_copies,available_copies) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", vals+(total,total))

def delete_book(identifier):
    execute("DELETE FROM books WHERE book_id=%s", (identifier,))

def condition(identifier, damaged, lost):
    from database import connection
    damaged, lost = int(damaged), int(lost)
    if min(damaged,lost) < 0:
        raise ValueError("Condition counts cannot be negative.")
    with connection() as conn:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM books WHERE book_id=%s FOR UPDATE",(identifier,))
            b = cur.fetchone()
            if not b:
                raise ValueError("Book not found.")
            off_shelf = b["total_copies"] - b["available_copies"] - b["damaged_copies"] - b["lost_copies"]
            available = b["total_copies"] - off_shelf - damaged - lost
            if available < 0:
                raise ValueError("Condition counts exceed copies not on loan.")
            cur.execute("UPDATE books SET damaged_copies=%s,lost_copies=%s,available_copies=%s WHERE book_id=%s",(damaged,lost,available,identifier))
        finally:
            cur.close()
