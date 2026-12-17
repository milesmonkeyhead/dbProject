import sqlite3
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for

from dbproject.databasecontrol import DatabaseVersionControl, CRUD

DB_PATH = "./tools.db"

app = Flask(__name__)

with sqlite3.connect(DB_PATH) as conn:
    DatabaseVersionControl(conn).init_database()
    
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        columns = ["machine_type", "machine_name", "manufacturer", "model"]
        data = {col: request.form.get(col) for col in columns}
        
        with sqlite3.connect(DB_PATH) as conn:
            CRUD(conn).create_row("tools", data)
            
        return redirect(url_for("index"))
    
    if request.method == "GET":
        with sqlite3.connect(DB_PATH) as conn:
            database_records = CRUD(conn).read_all("tools")
            print("records:", database_records)
        
    return render_template("index.html", database_records=database_records)

@app.route("/delete", methods=["POST"])
def delete():
    record_id = request.form.get("id")
    with sqlite3.connect(DB_PATH) as conn:
        CRUD(conn).delete("tools", record_id)
    return redirect(url_for("index"))

@app.route("/update", methods=["POST"])
def update():
    record_id = request.form.get("id")
    columns = ["machine_type", "machine_name", "manufacturer", "model"]
    values = [request.form.get(col) for col in columns]
    with sqlite3.connect(DB_PATH) as conn:
        CRUD(conn).update_row("tools", record_id, columns, values)
    return redirect(url_for("index"))

@app.route("/update_row", methods=["GET"])
def update_row():
    record_id = request.args.get("id")
    with sqlite3.connect(DB_PATH) as conn:
        record = CRUD(conn).read_row("tools", record_id)
    return render_template("update_row.html", record=record)

def main():
    app.run()

if __name__ == "__main__":
    main()