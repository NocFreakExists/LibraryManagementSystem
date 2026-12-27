import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from ui_pages import CatalogPage, DeskPage, ReportsPage, Grid, guarded
import reporting
import exports
import database

BG = "#eef3f7"
NAV = "#15334a"
ACCENT = "#087f8c"
INK = "#19364b"
MUTED = "#547080"

def apply_theme(root):
    style=ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    root.configure(background=BG)
    style.configure(".",font=("Segoe UI",10),background=BG,foreground=INK)
    style.configure("TFrame",background=BG)
    style.configure("TLabel",background=BG,foreground=INK)
    style.configure("TButton",padding=(10,6),background="#dce7ee",foreground=INK)
    style.map("TButton",background=[("active","#c6dce5")])
    style.configure("TLabelframe",background=BG,bordercolor="#c9d8e1")
    style.configure("TLabelframe.Label",background=BG,foreground=MUTED,font=("Segoe UI",10,"bold"))
    style.configure("Treeview",background="white",fieldbackground="white",foreground=INK,rowheight=28)
    style.configure("Treeview.Heading",background="#d7e5ed",foreground=INK,font=("Segoe UI",10,"bold"))
    style.map("Treeview",background=[("selected",ACCENT)],foreground=[("selected","white")])
    style.configure("Nav.TFrame",background=NAV)
    style.configure("Nav.TLabel",background=NAV,foreground="white")
    style.configure("Nav.TButton",background=NAV,foreground="white",anchor="w",padding=(12,10))
    style.map("Nav.TButton",background=[("active","#28516b")],foreground=[("active","white")])
    style.configure("Selected.Nav.TButton",background=ACCENT,foreground="white",anchor="w",padding=(12,10))
    style.map("Selected.Nav.TButton",background=[("active",ACCENT)])
    style.configure("Card.TFrame",background="white")
    style.configure("Card.TLabel",background="white",foreground=MUTED)
    style.configure("Value.Card.TLabel",background="white",foreground=INK,font=("Segoe UI",22,"bold"))
    style.configure("Title.TLabel",font=("Segoe UI",22,"bold"),foreground=INK)

class Dashboard(ttk.Frame):
    def __init__(self,parent):
        super().__init__(parent,padding=18)
        ttk.Label(self,text="Library overview",style="Title.TLabel").pack(anchor="w")
        ttk.Label(self,text="Circulation and inventory at a glance").pack(anchor="w",pady=(2,18))
        cards=ttk.Frame(self)
        cards.pack(fill="x")
        self.values={}
        for i,(key,label) in enumerate([("books","Total copies"),("issued","Books issued"),("overdue","Overdue loans"),("students","Students"),("fines","Pending fines")]):
            card=ttk.Frame(cards,style="Card.TFrame",padding=12)
            card.grid(row=0,column=i,sticky="nsew",padx=3)
            cards.columnconfigure(i,weight=1)
            ttk.Label(card,text=label,style="Card.TLabel").pack(anchor="w")
            self.values[key]=ttk.Label(card,text="—",style="Value.Card.TLabel")
            self.values[key].pack(anchor="w")
        ttk.Label(self,text="Recent circulation",font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(24,8))
        self.gridview=Grid(self)
        self.gridview.pack(fill="both",expand=True)
        ttk.Button(self,text="Refresh overview",command=guarded(self.refresh)).pack(anchor="w",pady=10)
        guarded(self.refresh)()

    def refresh(self):
        for k,v in reporting.dashboard().items():
            self.values[k].configure(text=str(v))
        rows=database.query("""SELECT l.loan_id,l.student_id,s.name,b.title,l.issue_date,l.due_date,l.status
          FROM loans l JOIN students s ON s.student_id=l.student_id JOIN books b ON b.book_id=l.book_id
          ORDER BY l.loan_id DESC LIMIT 12""")
        self.gridview.fill(rows,["loan_id","student_id","name","title","issue_date","due_date","status"])

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("School Library | Desktop Edition")
        self.geometry("1280x780")
        self.minsize(960,600)
        apply_theme(self)
        self.sidebar=ttk.Frame(self,style="Nav.TFrame",padding=12)
        self.sidebar.pack(side="left",fill="y")
        ttk.Label(self.sidebar,text="SCHOOL LIBRARY",style="Nav.TLabel",font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(10,0))
        ttk.Label(self.sidebar,text="Desktop workspace",style="Nav.TLabel").pack(anchor="w",pady=(0,25))
        self.body=ttk.Frame(self)
        self.body.pack(side="left",fill="both",expand=True)
        self.pages={}
        self.current=None
        self.nav={}
        self.factories={"Dashboard":Dashboard,"Students":lambda p:CatalogPage(p,"Students"),
                        "Books":lambda p:CatalogPage(p,"Books"),"Issue / Return":DeskPage,"Reports & Fines":ReportsPage}
        for name in self.factories:
            button=ttk.Button(self.sidebar,text=name,style="Nav.TButton",command=guarded(lambda n=name:self.show(n)))
            button.pack(fill="x",pady=2)
            self.nav[name]=button
        ttk.Label(self.sidebar,text="TOOLS",style="Nav.TLabel").pack(anchor="w",pady=(25,5))
        ttk.Button(self.sidebar,text="Export table",style="Nav.TButton",command=guarded(self.export)).pack(fill="x")
        ttk.Button(self.sidebar,text="CSV backup",style="Nav.TButton",command=guarded(self.backup)).pack(fill="x")
        self.show("Dashboard")

    def show(self,name):
        if self.current:
            self.pages[self.current].pack_forget()
        if name not in self.pages:
            try:
                self.pages[name]=self.factories[name](self.body)
            except Exception:
                if self.current: self.pages[self.current].pack(fill="both",expand=True)
                raise
        self.current=name
        for key,button in self.nav.items():
            button.configure(style="Selected.Nav.TButton" if key==name else "Nav.TButton")
        page=self.pages[name]
        page.pack(fill="both",expand=True)
        if hasattr(page,"refresh"):
            guarded(page.refresh)()

    def export(self):
        grid=getattr(self.pages[self.current],"gridview",None)
        if not grid or not grid.rows:
            raise ValueError("Open a table with records first.")
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if path: exports.export_rows(path,grid.rows,grid.fields)

    def backup(self):
        folder=filedialog.askdirectory(title="Choose backup folder")
        if folder:
            dest=exports.backup(folder)
            messagebox.showinfo("Backup complete",str(dest))

if __name__ == "__main__":
    App().mainloop()
