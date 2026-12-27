from pathlib import Path
import textwrap, math

import argparse
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description="Generate the project booklet")
parser.add_argument("--output", type=Path, default=ROOT/"SchoolLibraryProjectBooklet.pdf")
args=parser.parse_args()
OUT=args.output
W,H=595,842
NAV=(.08,.19,.27); TEAL=(.02,.47,.51); INK=(.12,.23,.30)
MUT=(.32,.41,.46); LIGHT=(.92,.96,.97); GOLD=(.75,.54,.25); WHITE=(1,1,1)
pages=[]
ops=[]
def rgb(c): return " ".join(f"{x:.3f}" for x in c)
def rect(x,y,w,h,c):
    ops.append(f"{rgb(c)} rg {x} {H-y-h} {w} {h} re f")
def line(x,y,x2,y2,c=MUT,width=1):
    ops.append(f"{rgb(c)} RG {width} w {x} {H-y} m {x2} {H-y2} l S")
def txt(x,y,s,size=11,font="F1",c=INK):
    s=str(s).encode("latin-1","replace").decode("latin-1").replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
    ops.append(f"BT /{font} {size} Tf {rgb(c)} rg 1 0 0 1 {x} {H-y} Tm ({s}) Tj ET")
def wrap(s,width):
    return textwrap.wrap(s,width=width,break_long_words=True,break_on_hyphens=False) or [""]
def para(y,s,width=87):
    for t in wrap(s,width):
        txt(48,y,t,11)
        y+=16
    return y+9
def section(y,s):
    txt(48,y,s,15,"F2",TEAL)
    return y+24
def start(k,title):
    global ops
    ops=[]
    rect(0,0,W,9,TEAL)
    txt(48,34,"SCHOOL LIBRARY  /  COMPUTER SCIENCE PROJECT",9,"F2",MUT)
    line(48,44,547,44,LIGHT,1.5)
    txt(48,70,k.upper(),9,"F2",TEAL)
    txt(48,103,title,24,"F3",NAV)
    line(48,116,547,116,GOLD,1.2)
def end():
    n=len(pages)+1
    line(48,796,547,796,LIGHT,1.5)
    txt(48,816,"School Library Management System",9,"F1",MUT)
    txt(515,816,str(n),10,"F2",TEAL)
    pages.append("\n".join(ops))
def table(y,headers,rows,widths):
    x0=48
    rect(x0,y,sum(widths),25,NAV)
    x=x0
    for h,w in zip(headers,widths):
        txt(x+8,y+17,h,10,"F2",WHITE);x+=w
    y+=25
    for i,row in enumerate(rows):
        lines=[wrap(str(v),max(8,int((w-16)/5.3))) for v,w in zip(row,widths)]
        h=max(len(t) for t in lines)*14+12
        rect(x0,y,sum(widths),h,LIGHT if i%2==0 else WHITE)
        x=x0
        for ls,w in zip(lines,widths):
            for j,t in enumerate(ls): txt(x+8,y+16+j*14,t,10)
            x+=w
        line(x0,y+h,x0+sum(widths),y+h,(.8,.87,.89),.5)
        y+=h
    return y+15
def box(y,title,body):
    lines=wrap(body,76)
    h=42+len(lines)*15
    rect(48,y,499,h,LIGHT);rect(48,y,4,h,TEAL)
    txt(61,y+19,title,11,"F2",TEAL)
    for i,t in enumerate(lines):txt(61,y+36+i*15,t,10)
    return y+h+14
def node(x,y,w,h,label,sub=""):
    rect(x,y,w,h,LIGHT)
    line(x,y,x+w,y,TEAL,2)
    txt(x+9,y+19,label,11,"F2",NAV)
    if sub:txt(x+9,y+35,sub,9,"F1",MUT)
def arrow(x,y,x2,y2):
    line(x,y,x2,y2,TEAL,1.5)
    a=math.atan2(y2-y,x2-x)
    for d in (-.5,.5):
        line(x2,y2,x2-7*math.cos(a+d),y2-7*math.sin(a+d),TEAL,1.5)

# 3
start("Front matter","Acknowledgement")
y=para(155,"I thank my Computer Science teacher for guidance during the planning, implementation and testing of this project. I also thank the school library staff for helping me understand the daily work of a library desk.")
y=para(y,"The project gave me an opportunity to apply Python functions, classes, exception handling, date arithmetic and relational database concepts to a practical problem.")
y=box(y+18,"Personalise this page","Replace this acknowledgement with the people and support relevant to your own project.")
end()
# 4
start("Front matter","Contents")
table(145,["Chapter","Page"],[
["Acknowledgement","1"],["Problem statement and objectives","3"],["Tools and project scope","4"],["System architecture","5"],["Database design","6"],["Circulation workflow","7"],["Fine calculation and limits","8"],["Interface guide","9"],["Reports and exports","10"],["Example desk session","11"],["Testing and results","12"],["Installation and demonstration","13"],["Conclusion and bibliography","14"],["Source code appendix","15 onwards"]],[380,119])
end()
# 5
start("01 / Introduction","Problem and objectives")
y=para(151,"A school library must know which books are available, who borrowed them and when they are due. Paper registers can make repeated lookups and end-of-term clearance slow.")
y=section(y+6,"Project objectives")
for t in ["Maintain student and book records in a searchable desktop interface.","Issue, return and renew books while keeping copy counts consistent.","Calculate overdue fines and record payments or replacement penalties.","Produce class-wise clearance reports and export tables for sharing."]:
    y=para(y,"- "+t)
y=box(y+12,"Scope","The librarian operates the application. Students do not need separate accounts. The application requires a reachable MySQL server.")
end()
# 6
start("02 / Environment","Tools and project scope")
table(148,["Component","Purpose"],[
["Python 3.10+","Application logic and modular source files"],["Tkinter / ttk","Desktop windows, forms and tables"],["MySQL 8","Relational storage for books, students, loans and fines"],["mysql-connector-python","Python connection to MySQL"],["CSV","Spreadsheet-compatible exports and data backups"],["unittest","Automated tests for borrowing and fine rules"]],[170,329])
y=section(435,"Project files")
para(y,"The central main.py file opens the application. Catalog, circulation, reporting and database operations are kept in separate modules. Configuration values control loan periods and fine rates.")
end()
# 7
start("03 / Design","System architecture")
node(150,145,295,52,"Tkinter desktop interface","main.py and ui_pages.py")
arrow(297,197,297,222)
node(150,222,295,52,"Application modules","catalog.py, circulation.py, reporting.py")
arrow(297,274,297,300)
node(150,300,295,52,"Database adapter","database.py and config.py")
arrow(297,352,297,378)
node(150,378,295,52,"MySQL database","students, books, loans, fines")
y=para(472,"The interface collects input and displays results. Application modules apply library rules and request database operations. Related loan and stock changes are committed together.")
box(y+18,"Separation of responsibilities","The rules module contains calculations that can be tested without a database connection.")
end()
# 8
start("03 / Design","Database design")
node(48,150,220,52,"STUDENTS","PK student_id")
node(327,150,220,52,"BOOKS","PK book_id")
node(150,258,295,67,"LOANS","PK loan_id  /  FK student_id, book_id")
arrow(158,202,220,258);arrow(437,202,375,258)
node(150,385,295,52,"FINES","PK fine_id  /  FK loan_id")
arrow(297,325,297,385)
y=para(477,"One student can have many loans. One book record can appear in many loans over time. A loan can have multiple fine entries, such as an overdue charge and a replacement penalty.")
y=table(y,["Book count","Meaning"],[["Total copies","All copies registered under a book ID"],["Available copies","Copies ready to issue"],["Damaged / lost","Unavailable copies recorded by quantity"]],[150,349])
end()
# 9
start("04 / Algorithms","Circulation workflow")
node(165,145,265,46,"1. Enter student and book IDs")
arrow(297,191,297,211)
node(165,211,265,46,"2. Check student and stock")
arrow(297,257,297,277)
node(165,277,265,46,"3. Check limit and duplicate loan")
arrow(297,323,297,343)
node(165,343,265,46,"4. Create loan and reduce stock")
arrow(297,389,297,409)
node(165,409,265,46,"5. Show confirmation")
y=para(496,"If a validation check fails, the application displays a message and the issue operation stops. For returns, the application closes the loan, updates the copy count and records any overdue fine.")
box(y+10,"Renewal","A renewal extends the existing due date by the configured loan period until the renewal limit is reached.")
end()
# 10
start("04 / Algorithms","Fines and borrowing limits")
y=section(150,"Overdue calculation")
y=para(y,"Overdue days = max(0, return date - due date - grace days). Fine = overdue days x daily rate.")
y=table(y,["Example input","Value"],[["Due date","1 September"],["Return date","5 September"],["Grace period","2 days"],["Daily rate","2.50"],["Calculated fine","(4 - 2) x 2.50 = 5.00"]],[220,279])
y=section(y+10,"Borrowing policy")
y=para(y,"Classes 1 to 8 may borrow up to two books by default. Classes 9 to 12 may borrow up to three. Edit config.py to change these values.")
box(y+10,"Report interpretation","Overdue reports show estimated fines for active loans. Final overdue fines are recorded when a loan is closed.")
end()
# 11
start("05 / Interface","Desktop interface guide")
# diagram illustrative
rect(48,148,499,235,NAV);rect(160,155,380,220,LIGHT)
txt(56,173,"SCHOOL",10,"F2",WHITE);txt(56,188,"LIBRARY",10,"F2",WHITE)
for i,t in enumerate(["Dashboard","Students","Books","Issue / Return","Reports & Fines"]):
    if i==0:rect(53,200+i*29,104,24,TEAL)
    txt(59,216+i*29,t,9,"F2",WHITE)
txt(172,180,"Library overview",15,"F2",NAV)
for i,t in enumerate(["Copies","Issued","Overdue"]):
    rect(171+i*119,193,110,44,WHITE)
    txt(178+i*119,210,t,9,"F2",TEAL)
txt(172,262,"Recent circulation",11,"F2",NAV)
for i in range(3):rect(172,273+i*22,355,15,WHITE)
txt(48,403,"Illustrative layout of the dashboard and navigation.",9,"F1",MUT)
y=section(440,"Working with records")
y=para(y,"Use Students or Books to add a record. Select a table row to edit it, then choose Update. Search fields filter matching records. The Issue / Return desk accepts IDs and provides lookup details.")
para(y,"Select an active loan to return or renew it. Use Copy condition to adjust damaged and lost quantities that are not on loan.")
end()
# 12
start("05 / Interface","Reports and exports")
table(150,["Report","Use"],[["Issued","Find active loans by class, section or student."],["Overdue","Review late loans and estimated fines."],["History","Review past and current loans for a student."],["Class No-Dues","Identify students with pending books or recorded unpaid fines."],["Unpaid Fines","Review charges and mark a fine as paid."]],[150,349])
y=section(435,"Export and backup")
y=para(y,"Use Export table to save the displayed rows to a CSV file. Open the file in a spreadsheet application for printing or sharing.")
para(y,"CSV backup writes separate files for students, books, loans and fines into a timestamped folder. It is a data export and does not restore the database automatically.")
end()
# 13
start("06 / Demonstration","Example desk session")
y=para(150,"The following fictional example illustrates the expected workflow. It is a walkthrough and does not represent a live MySQL test.")
y=box(y,"01  /  Register","Student S101: Aanya Rao, Class 8, Section A, Roll 12. Book B101: The Blue Planet, 3 copies.")
y=box(y,"02  /  Issue","Look up S101 and B101. Issue the book. Available copies change from 3 to 2 and an active loan appears.")
y=box(y,"03  /  Return","Select the active loan and choose Return. Available copies return to 3. If overdue, a fine entry is created.")
y=box(y,"04  /  Review","Open Class No-Dues for Class 8, Section A. Review pending books and unpaid fines before clearance.")
end()
# 14
start("06 / Testing","Testing and results")
y=para(150,"The automated rule tests run without MySQL. The following checks passed in the development environment.")
y=table(y,["Check","Result"],[["Class borrowing limits","Pass"],["Valid issue","Pass"],["Blocked student","Pass"],["No available stock","Pass"],["Borrowing limit reached","Pass"],["Duplicate book","Pass"],["Grace days and early returns","Pass"],["Invalid penalty amounts","Pass"]],[370,129])
y=box(y+5,"Verification boundary","Nine unit tests passed. Live MySQL operations and interactive desktop behavior still require testing on a machine with the database installed.")
end()
# 15
start("07 / User guide","Installation and demonstration")
y=150
for title,body in [
("1. Prepare","Install Python 3.10 or newer with Tkinter and MySQL 8. Extract the project folder."),
("2. Install dependency","Open a terminal in the project folder and run: python -m pip install -r requirements.txt"),
("3. Create tables","Open schema.sql in MySQL Workbench and execute it. Set the connection values in config.py or the documented environment variables."),
("4. Start","Run: python main.py. Add a fictional student and book, issue the book, then return it."),
("5. Verify","Run: python -m unittest discover -s tests -v. Check reports and copy counts after the desk demonstration.")]:
    y=section(y,title);y=para(y,body)
end()
# 16
start("08 / Review","Conclusion and bibliography")
y=para(150,"The project brings student records, inventory and circulation into one desktop application. Its modular structure makes the library rules easier to understand and test. Reports support class clearance and routine desk work.")
y=section(y+5,"Future improvements")
y=para(y,"Possible extensions include individual copy barcodes, scheduled backups and a database restore workflow. Live performance should be measured with the school’s expected record counts.")
y=section(y+5,"References")
for t in ["Python documentation: tkinter, datetime and unittest. https://docs.python.org/3/","MySQL Reference Manual: tables and SQL statements. https://dev.mysql.com/doc/","MySQL Connector/Python Developer Guide. https://dev.mysql.com/doc/connector-python/en/"]:
    y=para(y,"- "+t)
end()
# Source appendix, exact lines with wrapping
files=["main.py","ui_pages.py","catalog.py","circulation.py","rules.py","reporting.py","database.py","config.py","exports.py","schema.sql","tests/test_rules.py"]
for name in files:
    lines=(ROOT/name).read_text(encoding="utf-8-sig").splitlines()
    display=[]
    for n,s in enumerate(lines,1):
        chunks=[s[i:i+91] for i in range(0,len(s),91)] or [""]
        for j,ch in enumerate(chunks):
            display.append((str(n) if j==0 else "+",ch))
    for off in range(0,len(display),52):
        start("Appendix / Source code",name)
        txt(48,135,f"Listing continued  /  part {off//52+1}",9,"F1",MUT)
        rect(48,148,499,628,LIGHT)
        for i,(n,s) in enumerate(display[off:off+52]):
            y=160+i*11.7
            txt(54,y,n,7.5,"F4",MUT)
            txt(80,y,s,7.5,"F4",INK)
        end()

# Minimal PDF writer using the standard built-in PDF fonts.
objects=[]
def add(b):
    objects.append(b if isinstance(b,bytes) else b.encode("latin-1"))
    return len(objects)
add("<< /Type /Catalog /Pages 2 0 R >>")
add("")
fonts=[]
for f in ["Helvetica","Helvetica-Bold","Times-Bold","Courier"]:
    fonts.append(add(f"<< /Type /Font /Subtype /Type1 /BaseFont /{f} >>"))
ids=[]
for p in pages:
    data=p.encode("latin-1")
    stream=add(b"<< /Length "+str(len(data)).encode()+b" >>\nstream\n"+data+b"\nendstream")
    ids.append(add(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Resources << /Font << "+ " ".join(f"/F{i+1} {f} 0 R" for i,f in enumerate(fonts))+f" >> >> /Contents {stream} 0 R >>"))
objects[1]=f"<< /Type /Pages /Count {len(ids)} /Kids [".encode()+b" ".join(f"{i} 0 R".encode() for i in ids)+b"] >>"
buf=bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
offsets=[0]
for i,obj in enumerate(objects,1):
    offsets.append(len(buf))
    buf.extend(f"{i} 0 obj\n".encode()+obj+b"\nendobj\n")
xref=len(buf)
buf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
for o in offsets[1:]:buf.extend(f"{o:010d} 00000 n \n".encode())
buf.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
OUT.write_bytes(buf)
print(f"Created {len(pages)} pages, {len(buf)} bytes")
