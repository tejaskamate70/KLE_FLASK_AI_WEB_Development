# FreshWash animated shopping app

A full-stack Flask + SQLite demo storefront with a responsive animated frontend, product category filters, session-based shopping cart, quantity updates, and a demo checkout that stores orders in SQLite.

## Run in VS Code

1. Extract the ZIP and open the `freshwash_shop` folder in VS Code.
2. Open Terminal → New Terminal.
3. Create a virtual environment (recommended):
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Start the app: `python app.py`
6. Open http://127.0.0.1:5000

The SQLite database (`shop.db`) is created automatically on first run.

## Included
- Flask routes and SQLite order storage
- Product category filters
- Add-to-cart and quantity editing
- Demo checkout and order confirmation
- Responsive CSS, animated product artwork, scroll reveal effects

## Important
This is a learning/demo project. Checkout does not collect payments or arrange delivery. Before deploying publicly, set a strong secret key using an environment variable, disable debug mode, add CSRF protection, validation, authentication/admin tools, and a real payment provider.


## Product CRUD (Admin)
- Open **Admin** in the navigation or visit `http://127.0.0.1:5000/admin`.
- Add products, view the full product list, edit details, and delete products.
- Product records are stored in SQLite in `shop.db`; the six demo products are seeded automatically when the products table is empty.
- The admin area is intentionally unauthenticated for local learning/demo use. Add login/authorization and CSRF protection before deploying publicly.
