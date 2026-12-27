import csv
from pathlib import Path
from datetime import datetime
import database

def export_rows(path, rows, fields=None):
    fields = fields or (list(rows[0]) if rows else [])
    with open(path,"w",newline="",encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

def backup(folder):
    dest = Path(folder)/datetime.now().strftime("library_backup_%Y%m%d_%H%M%S")
    dest.mkdir(parents=True,exist_ok=False)
    for table in ("students","books","loans","fines"):
        rows = database.query("SELECT * FROM "+table)
        export_rows(dest/(table+".csv"),rows)
    return dest
