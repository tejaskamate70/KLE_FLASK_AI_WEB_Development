from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"
DB = Path(__file__).with_name("shop.db")

SEED_PRODUCTS = [
    ("FreshWash Ultra", "Powerful everyday detergent powder", 249, "🫧", "Laundry"),
    ("FreshWash Liquid", "Easy-pour liquid detergent", 329, "💧", "Laundry"),
    ("Floral Softener", "A soft floral finish for your clothes", 199, "🌸", "Care"),
    ("FreshWash Pods", "Convenient pre-measured laundry pods", 399, "✨", "Laundry"),
    ("Kitchen Spark", "A fresh clean for everyday dishes", 159, "🍋", "Home"),
    ("Fabric Care", "Gentle care for everyday fabrics", 219, "🌿", "Care"),
]
CATEGORIES = ["Laundry", "Care", "Home"]

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
#        con.execute("""CREATE TABLE IF NOT EXISTS products (
#           id INTEGER PRIMARY KEY AUTOINCREMENT,
#           name TEXT NOT NULL,
#            description TEXT NOT NULL,
#          price REAL NOT NULL CHECK(price >= 0),
#           emoji TEXT NOT NULL DEFAULT '🫧',
#           category TEXT NOT NULL
#      )
#        """)
#         con.execute("""
#     CREATE TABLE IF NOT EXISTS Customer (
#         customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
#         customer_name TEXT NOT NULL,
#         customer_address TEXT NOT NULL,
#         order_status TEXT NOT NULL
#     )
# """)
        con.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL, email TEXT NOT NULL, address TEXT NOT NULL,
            items TEXT NOT NULL, total REAL NOT NULL
        )""")
        count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            con.executemany("INSERT INTO products(name,description,price,emoji,category) VALUES(?,?,?,?,?)", SEED_PRODUCTS)

def all_products():
    with connect() as con:
        rows = con.execute("SELECT id,name,description,price,emoji,category FROM products ORDER BY id DESC").fetchall()
    return [tuple(row) for row in rows]

def product_by_id(product_id):
    with connect() as con:
        row = con.execute("SELECT id,name,description,price,emoji,category FROM products WHERE id=?", (product_id,)).fetchone()
    return tuple(row) if row else None

def cart_count():
    return sum(session.get("cart", {}).values())

def product_form_values():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    emoji = request.form.get("emoji", "🫧").strip() or "🫧"
    category = request.form.get("category", "").strip()
    try:
        price = float(request.form.get("price", ""))
    except ValueError:
        raise ValueError("Enter a valid product price.")
    if not name or not description:
        raise ValueError("Product name and description are required.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if category not in CATEGORIES:
        raise ValueError("Choose a valid category.")
    return name, description, price, emoji[:8], category

@app.route("/")
def home():
    category = request.args.get("category", "All")
    products = all_products()
    if category not in ["All"] + CATEGORIES:
        category = "All"
    if category != "All":
        products = [p for p in products if p[5] == category]
    return render_template("index.html", products=products, categories=["All"] + CATEGORIES, selected=category, cart_count=cart_count())


@app.route("/admin")
def admin_products():
    return render_template("admin_products.html", products=all_products(), cart_count=cart_count())

@app.route("/admin/products/new", methods=["GET", "POST"])
def create_product():
    if request.method == "POST":
        try:
            values = product_form_values()
            with connect() as con:
                con.execute("INSERT INTO products(name,description,price,emoji,category) VALUES(?,?,?,?,?)", values)
            flash("Product created successfully.")
            return redirect(url_for("admin_products"))
        except ValueError as error:
            flash(str(error))
    return render_template("product_form.html", product=None, heading="Add a product", cart_count=cart_count())

@app.route("/admin/products/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    product = product_by_id(product_id)
    if not product:
        abort(404)
    if request.method == "POST":
        try:
            values = product_form_values()
            with connect() as con:
                con.execute("UPDATE products SET name=?,description=?,price=?,emoji=?,category=? WHERE id=?", (*values, product_id))
            flash("Product updated successfully.")
            return redirect(url_for("admin_products"))
        except ValueError as error:
            flash(str(error))
    return render_template("product_form.html", product=product, heading="Edit product", cart_count=cart_count())


@app.post("/admin/products/<int:product_id>/delete")
def delete_product(product_id):
    with connect() as con:
        cur = con.execute("DELETE FROM products WHERE id=?", (product_id,))
    if cur.rowcount:
        cart = session.get("cart", {})
        cart.pop(str(product_id), None)
        session["cart"] = cart
        flash("Product deleted.")
    else:
        flash("Product not found.")
    return redirect(url_for("admin_products"))

@app.post("/add/<int:product_id>")
def add_to_cart(product_id):
    if not product_by_id(product_id):
        flash("That product could not be found.")
        return redirect(url_for("home"))
    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    flash("Added to your cart!")
    return redirect(request.referrer or url_for("home"))

@app.route("/cart")
def cart():
    cart_data, total = [], 0
    products = {str(p[0]): p for p in all_products()}
    cart = session.get("cart", {})
    for key, qty in list(cart.items()):
        p = products.get(key)
        if not p:
            cart.pop(key, None)
            continue
        subtotal = p[3] * qty
        total += subtotal
        cart_data.append({"id": p[0], "name": p[1], "price": p[3], "emoji": p[4], "qty": qty, "subtotal": subtotal})
    session["cart"] = cart
    return render_template("cart.html", items=cart_data, total=total, cart_count=cart_count())

@app.post("/update-cart")
def update_cart():
    cart = session.get("cart", {})
    valid_ids = {str(p[0]) for p in all_products()}
    for key in list(cart):
        if key not in valid_ids:
            cart.pop(key, None)
            continue
        try:
            qty = int(request.form.get(key, cart[key]))
            if qty <= 0:
                cart.pop(key, None)
            else:
                cart[key] = min(qty, 20)
        except ValueError:
            pass
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", {})
    products = {str(p[0]): p for p in all_products()}
    items = [products[key] for key, qty in cart.items() if qty and key in products]
    total = sum(p[3] * cart[str(p[0])] for p in items)
    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("home"))
    if request.method == "POST":
        customer = request.form.get("customer", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        if not customer or not email or not address:
            flash("Please complete all checkout fields.")
            return redirect(url_for("checkout"))
        summary = "; ".join(f"{p[1]} x{cart[str(p[0])] }" for p in items)
        with connect() as con:
            cur = con.execute("INSERT INTO orders(customer,email,address,items,total) VALUES(?,?,?,?,?)", (customer, email, address, summary, total))
            order_id = cur.lastrowid
        session["cart"] = {}
        return render_template("success.html", order_id=order_id, customer=customer, total=total, cart_count=0)
    return render_template("checkout.html", items=items, cart=cart, total=total, cart_count=cart_count())

# View Customers
@app.route("/customers")
def customers():
    conn = get_db()
    data = conn.execute("SELECT * FROM Customer").fetchall()
    conn.close()
    return render_template("customers.html", customers=data)


# Add Customer
@app.route("/add_customer", methods=["POST"])
def add_customer():
    name = request.form["customer_name"]
    address = request.form["customer_address"]
    status = request.form["order_status"]

    conn = get_db()
    conn.execute("""
        INSERT INTO Customer
        (customer_name, customer_address, order_status)
        VALUES (?, ?, ?)
    """, (name, address, status))

    conn.commit()
    conn.close()

    return redirect("/customers")


# Edit Customer
@app.route("/edit_customer/<int:id>", methods=["GET", "POST"])
def edit_customer(id):
    conn = get_db()

    if request.method == "POST":
        name = request.form["customer_name"]
        address = request.form["customer_address"]
        status = request.form["order_status"]

        conn.execute("""
            UPDATE Customer
            SET customer_name=?, customer_address=?, order_status=?
            WHERE customer_id=?
        """, (name, address, status, id))

        conn.commit()
        conn.close()
        return redirect("/customers")

    customer = conn.execute(
        "SELECT * FROM Customer WHERE customer_id=?", (id,)
    ).fetchone()

    conn.close()

    if customer is None:
        return "Customer not found", 404

    return render_template("edit_customer.html", customer=customer)


# Delete Customer
@app.route("/delete_customer/<int:id>")
def delete_customer(id):
    conn = get_db()
    conn.execute(
        "DELETE FROM Customer WHERE customer_id=?", (id,)
    )
    conn.commit()
    conn.close()

    return redirect("/customers")


init_db()

if __name__ == "__main__":
    app.run(debug=True)
