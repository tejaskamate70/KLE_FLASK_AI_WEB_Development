from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS Product (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_price REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def index():
    conn = get_db()
    products = conn.execute("SELECT * FROM Product").fetchall()
    conn.close()
    return render_template("index.html", products=products)

@app.route("/add", methods=["POST"])
def add():
    name = request.form["product_name"]
    price = request.form["product_price"]

    conn = get_db()
    conn.execute(
        "INSERT INTO Product (product_name, product_price) VALUES (?, ?)",
        (name, price)
    )
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = get_db()

    if request.method == "POST":
        name = request.form["product_name"]
        price = request.form["product_price"]

        conn.execute(
            "UPDATE Product SET product_name=?, product_price=? WHERE product_id=?",
            (name, price, id)
        )
        conn.commit()
        conn.close()
        return redirect("/")

    product = conn.execute(
        "SELECT * FROM Product WHERE product_id=?", (id,)
    ).fetchone()

    conn.close()
    return render_template("edit.html", product=product)

@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM Product WHERE product_id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    create_table()
    app.run(debug=True)