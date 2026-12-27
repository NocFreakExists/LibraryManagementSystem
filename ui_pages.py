import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import catalog
import circulation
import reporting
import exports
import database

def guarded(fn):
    def run(*args):
        try:
            return fn(*args)
        except Exception as exc:
            import mysql.connector
            if isinstance(exc, mysql.connector.Error):
                if exc.errno == 1062:
                    message = "This ID already exists. Choose a different ID."
                elif exc.errno == 1451:
                    message = "This record has loan history and cannot be deleted."
                elif exc.errno in (2002, 2003, 2006, 2013):
                    message = "Cannot reach the MySQL server. Check that it is running and try again."
                else:
                    message = "Database operation failed. Check the database setup and try again."
            elif isinstance(exc, ValueError):
                message = str(exc)
            else:
                message = str(exc)
            messagebox.showerror("Library system", message)
    return run

class Grid(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, show="headings", selectmode="browse")
        y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        x = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        self.tree.grid(row=0,column=0,sticky="nsew")
        y.grid(row=0,column=1,sticky="ns")
        x.grid(row=1,column=0,sticky="ew")
        self.rowconfigure(0,weight=1)
        self.columnconfigure(0,weight=1)
        self.rows = []
        self.fields = []

    def fill(self, rows, fields=None):
        self.rows = rows
        self.fields = fields or (list(rows[0]) if rows else self.fields)
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = self.fields
        for field in self.fields:
            self.tree.heading(field,text=field.replace("_"," ").title())
            self.tree.column(field,width=125,minwidth=75,stretch=True)
        for i,row in enumerate(rows):
            self.tree.insert("","end",iid=str(i),values=[str(row.get(k) if row.get(k) is not None else "") for k in self.fields])

    def selected(self):
        selected = self.tree.selection()
        if not selected:
            raise ValueError("Select a row first.")
        return self.rows[int(selected[0])]

class CatalogPage(ttk.Frame):
    def __init__(self,parent,kind):
        super().__init__(parent,padding=14)
        self.kind = kind
        self.is_student = kind == "Students"
        self.fields = (list(catalog.STUDENT_FIELDS) if self.is_student else list(catalog.BOOK_FIELDS)+["total_copies"])
        self.vars = {}
        ttk.Label(self,text=kind,font=("Segoe UI",20,"bold")).pack(anchor="w")
        form = ttk.LabelFrame(self,text="Record details",padding=10)
        form.pack(fill="x",pady=10)
        for i,k in enumerate(self.fields):
            row,col = divmod(i,3)
            cell = ttk.Frame(form)
            cell.grid(row=row,column=col,sticky="ew",padx=6,pady=4)
            ttk.Label(cell,text=k.replace("_"," ").title()).pack(anchor="w")
            self.vars[k] = tk.StringVar(value="Active" if k=="status" else "")
            if k=="status":
                widget=ttk.Combobox(cell,textvariable=self.vars[k],values=["Active","Blocked","Passed Out"],state="readonly")
            else:
                widget=ttk.Entry(cell,textvariable=self.vars[k])
            widget.pack(fill="x")
        for col in range(3):
            form.columnconfigure(col,weight=1)
        buttons = ttk.Frame(self)
        buttons.pack(fill="x",pady=4)
        for label,fn in [("Add",lambda:self.save(False)),("Update",lambda:self.save(True)),("Delete",self.delete),("Clear",self.clear)]:
            ttk.Button(buttons,text=label,command=guarded(fn)).pack(side="left",padx=3)
        if not self.is_student:
            ttk.Button(buttons,text="Copy condition",command=guarded(self.condition)).pack(side="left",padx=3)
        searchbar=ttk.Frame(self)
        searchbar.pack(fill="x",pady=8)
        ttk.Label(searchbar,text="Search").pack(side="left",padx=4)
        self.search=tk.StringVar()
        entry=ttk.Entry(searchbar,textvariable=self.search)
        entry.pack(side="left",fill="x",expand=True)
        entry.bind("<KeyRelease>",lambda e:self.schedule())
        ttk.Button(searchbar,text="Refresh",command=guarded(self.refresh)).pack(side="left",padx=4)
        self.gridview=Grid(self)
        self.gridview.pack(fill="both",expand=True)
        self.gridview.tree.bind("<<TreeviewSelect>>",guarded(self.select))
        self.pending=None
        guarded(self.refresh)()

    def schedule(self):
        if self.pending:
            self.after_cancel(self.pending)
        self.pending=self.after(300,guarded(self.refresh))

    def refresh(self):
        self.pending=None
        rows=(catalog.students if self.is_student else catalog.books)(self.search.get())
        fields=self.fields if self.is_student else self.fields+["available_copies","damaged_copies","lost_copies"]
        self.gridview.fill(rows,fields)

    def select(self,*_):
        if not self.gridview.tree.selection():
            return
        row=self.gridview.selected()
        for k,v in self.vars.items():
            v.set(str(row.get(k) if row.get(k) is not None else ""))

    def clear(self):
        for k,v in self.vars.items():
            v.set("Active" if k=="status" else "")
        self.gridview.tree.selection_remove(*self.gridview.tree.selection())

    def save(self,update):
        data={k:v.get().strip() for k,v in self.vars.items()}
        if update:
            row=self.gridview.selected()
            if data[self.fields[0]] != row[self.fields[0]]:
                raise ValueError("Keep the selected ID unchanged when updating.")
        (catalog.save_student if self.is_student else catalog.save_book)(data,update)
        self.clear()
        self.refresh()

    def delete(self):
        row=self.gridview.selected()
        if messagebox.askyesno("Delete record","Delete the selected record? Records with loan history cannot be deleted."):
            (catalog.delete_student if self.is_student else catalog.delete_book)(row[self.fields[0]])
            self.clear()
            self.refresh()

    def condition(self):
        from tkinter import simpledialog
        row=self.gridview.selected()
        damaged=simpledialog.askinteger("Copy condition","Total damaged copies",initialvalue=row["damaged_copies"],minvalue=0,parent=self)
        if damaged is None: return
        lost=simpledialog.askinteger("Copy condition","Total lost copies",initialvalue=row["lost_copies"],minvalue=0,parent=self)
        if lost is None: return
        catalog.condition(row["book_id"],damaged,lost)
        self.refresh()

class DeskPage(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=14)
        ttk.Label(self,text="Issue / Return Desk",font=("Segoe UI",20,"bold")).pack(anchor="w")
        panel=ttk.LabelFrame(self,text="Issue a book",padding=10)
        panel.pack(fill="x",pady=10)
        self.student=tk.StringVar()
        self.book=tk.StringVar()
        self.student_info=tk.StringVar(value="Enter ID and press Look up")
        self.book_info=tk.StringVar(value="Enter ID and press Look up")
        for i,(label,var,info,fn) in enumerate([
            ("Student ID",self.student,self.student_info,self.lookup_student),
            ("Book ID",self.book,self.book_info,self.lookup_book)]):
            ttk.Label(panel,text=label).grid(row=i,column=0,sticky="w",padx=4,pady=4)
            ent=ttk.Entry(panel,textvariable=var)
            ent.grid(row=i,column=1,sticky="ew",padx=4)
            ent.bind("<Return>",guarded(fn))
            ttk.Button(panel,text="Look up",command=guarded(fn)).grid(row=i,column=2,padx=4)
            ttk.Label(panel,textvariable=info,wraplength=420).grid(row=i,column=3,sticky="w",padx=5)
        panel.columnconfigure(1,weight=1)
        ttk.Button(panel,text="Issue book",command=guarded(self.issue)).grid(row=2,column=1,sticky="w",pady=6)
        bar=ttk.Frame(self)
        bar.pack(fill="x",pady=5)
        ttk.Label(bar,text="Active loans").pack(side="left",padx=4)
        self.search=tk.StringVar()
        ent=ttk.Entry(bar,textvariable=self.search)
        ent.pack(side="left",fill="x",expand=True,padx=4)
        ent.bind("<Return>",guarded(self.refresh))
        for label,fn in [("Find",self.refresh),("Return",self.finish),("Lost / damaged",self.loss),("Renew",self.renew)]:
            ttk.Button(bar,text=label,command=guarded(fn)).pack(side="left",padx=2)
        self.gridview=Grid(self)
        self.gridview.pack(fill="both",expand=True)
        guarded(self.refresh)()

    def lookup_student(self, *_):
        rows=database.query("SELECT s.*,(SELECT COUNT(*) FROM loans l WHERE l.student_id=s.student_id AND l.status='Issued') AS borrowed FROM students s WHERE student_id=%s",(self.student.get().strip(),))
        if not rows: raise ValueError("Student not found.")
        r=rows[0]
        self.student_info.set(f"{r['name']} · Class {r['class_no']}{r['section']} · Roll {r['roll_no']} · {r['borrowed']} borrowed · {r['status']}")

    def lookup_book(self, *_):
        rows=database.query("SELECT * FROM books WHERE book_id=%s",(self.book.get().strip(),))
        if not rows: raise ValueError("Book not found.")
        r=rows[0]
        self.book_info.set(f"{r['title']} · {r['author']} · {r['available_copies']} available")

    def issue(self):
        circulation.issue(self.student.get().strip(),self.book.get().strip())
        self.refresh()
        self.lookup_student()
        self.lookup_book()
        self.book.set("")
        self.book_info.set("Enter ID and press Look up")
        messagebox.showinfo("Issue","Book issued.")

    def refresh(self,*_):
        self.gridview.fill(circulation.active(self.search.get()),["loan_id","student_id","name","class_no","section","book_id","title","issue_date","due_date","renewals"])

    def finish(self):
        r=self.gridview.selected()
        if messagebox.askyesno("Return book","Mark selected loan as returned?"):
            circulation.finish(r["loan_id"])
            self.refresh()

    def loss(self):
        from tkinter import simpledialog
        r=self.gridview.selected()
        outcome=simpledialog.askstring("Condition","Enter Lost or Damaged",parent=self)
        if outcome is None: return
        amount=simpledialog.askstring("Penalty","Replacement or damage penalty amount",initialvalue="0",parent=self)
        if amount is None: return
        circulation.finish(r["loan_id"],outcome.strip().title(),amount)
        self.refresh()

    def renew(self):
        circulation.renew(self.gridview.selected()["loan_id"])
        self.refresh()

class ReportsPage(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=14)
        ttk.Label(self,text="Reports & Fines",font=("Segoe UI",20,"bold")).pack(anchor="w")
        bar=ttk.Frame(self)
        bar.pack(fill="x",pady=10)
        self.kind=tk.StringVar(value="Overdue")
        ttk.Combobox(bar,textvariable=self.kind,state="readonly",values=["Overdue","Issued","History","Class No-Dues","Unpaid Fines"],width=17).pack(side="left",padx=3)
        self.filters=[]
        for label in ("Class","Section","Student ID"):
            ttk.Label(bar,text=label).pack(side="left",padx=3)
            v=tk.StringVar()
            self.filters.append(v)
            ttk.Entry(bar,textvariable=v,width=10).pack(side="left",padx=3)
        for label,fn in [("Show",self.refresh),("Export CSV",self.export),("Mark paid",self.pay)]:
            ttk.Button(bar,text=label,command=guarded(fn)).pack(side="left",padx=3)
        self.gridview=Grid(self)
        self.gridview.pack(fill="both",expand=True)
        guarded(self.refresh)()

    def refresh(self):
        self.gridview.fill(reporting.report(self.kind.get(),*(v.get().strip() for v in self.filters)))

    def export(self):
        if not self.gridview.rows: raise ValueError("There are no rows to export.")
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if path: exports.export_rows(path,self.gridview.rows,self.gridview.fields)

    def pay(self):
        if self.kind.get()!="Unpaid Fines": raise ValueError("Open Unpaid Fines first.")
        row=self.gridview.selected()
        if messagebox.askyesno("Payment","Mark this fine as paid?"):
            circulation.settle(row["fine_id"])
            self.refresh()
