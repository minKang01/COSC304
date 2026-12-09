from decimal import Decimal, InvalidOperation

from flask import Blueprint, request, current_app, redirect, url_for
from db import get_connection
from html_utils import escape_html, format_currency, html_page
from routes.admin import require_admin

bp = Blueprint("admin_products", __name__)

MESSAGES = {
    "added":   ("green", "Product added."),
    "saved":   ("green", "Product updated."),
    "deleted": ("green", "Product deleted."),
    "inuse":   ("red", "This product appears in past orders, so it can't be deleted."),
    "missing": ("red", "Product not found."),
}


def get_categories(cursor):
    cursor.execute("SELECT categoryId, categoryName FROM category ORDER BY categoryName")
    return cursor.fetchall()


def product_form(values, categories, action, title, error=None, show_stock=False):
    html = f"<h1>{escape_html(title)}</h1>"
    if error:
        html += f'<p class="error">{escape_html(error)}</p>'
    html += f'<form method="post" action="{escape_html(action)}"><table>'
    html += (f'<tr><td>Name</td><td><input type="text" name="productName" maxlength="40" '
             f'value="{escape_html(values.get("productName", ""))}" required></td></tr>')
    html += (f'<tr><td>Price</td><td><input type="text" name="productPrice" '
             f'value="{escape_html(values.get("productPrice", ""))}" required></td></tr>')
    options = ""
    for cid, cname in categories:
        selected = " selected" if str(cid) == str(values.get("categoryId", "")) else ""
        options += f'<option value="{cid}"{selected}>{escape_html(cname)}</option>'
    html += f'<tr><td>Category</td><td><select name="categoryId" required>{options}</select></td></tr>'
    html += (f'<tr><td>Description</td><td><textarea name="productDesc" maxlength="1000" rows="4" cols="50">'
             f'{escape_html(values.get("productDesc", ""))}</textarea></td></tr>')
    html += (f'<tr><td>Image URL</td><td><input type="text" name="productImageURL" maxlength="100" '
             f'value="{escape_html(values.get("productImageURL", ""))}"></td></tr>')
    if show_stock:
        html += (f'<tr><td>Initial stock</td><td><input type="number" name="initialStock" min="0" '
                 f'max="1000000" value="{escape_html(values.get("initialStock", ""))}"> '
                 f'<small>(optional, first warehouse)</small></td></tr>')
    html += '</table><input type="submit" value="Save"> <a class="button" href="/admin/products">Cancel</a></form>'
    return html


def parse_product_form(form, categories, need_stock=False):
    """Returns (values, price, error)."""
    values = {k: form.get(k, "").strip() for k in
              ("productName", "productPrice", "categoryId", "productDesc",
               "productImageURL", "initialStock")}
    price = None
    error = None

    if values["productName"] == "":
        error = "Name is required."
    elif len(values["productName"]) > 40:
        error = "Name must be at most 40 characters."

    if error is None:
        try:
            price = Decimal(values["productPrice"])
            if (not price.is_finite() or price < 0 or price >= Decimal("100000000")
                    or price != price.quantize(Decimal("0.01"))):
                raise InvalidOperation
        except InvalidOperation:
            error = "Price must be a number of 0 or more with at most 2 decimals."

    if error is None and values["categoryId"] not in {str(c[0]) for c in categories}:
        error = "Please choose a valid category."
    if error is None and len(values["productDesc"]) > 1000:
        error = "Description must be at most 1000 characters."
    if error is None and len(values["productImageURL"]) > 100:
        error = "Image URL must be at most 100 characters."
    if error is None and need_stock and values["initialStock"] != "":
        if not values["initialStock"].isdecimal() or int(values["initialStock"]) > 1000000:
            error = "Initial stock must be a whole number from 0 to 1000000."
    return values, price, error


# ---------- List ----------
@bp.get("/admin/products")
def list_admin_products():
    denied = require_admin()
    if denied is not None:
        return denied

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT p.productId, p.productName, p.productPrice, c.categoryName
            FROM product p LEFT JOIN category c ON p.categoryId = c.categoryId
            ORDER BY p.productName
        """)
        html = "<h1>Manage Products</h1>"
        message = MESSAGES.get(request.args.get("msg", ""))
        if message:
            html += f'<p style="color:{message[0]}">{escape_html(message[1])}</p>'
        html += '<p><a class="button" href="/admin/products/new">Add a product</a></p>'
        html += ('<table border="1"><tr><th>ID</th><th>Name</th><th>Category</th>'
                 '<th>Price</th><th></th></tr>')
        for pid, pname, price, cname in cursor:
            html += f"""
                <tr>
                  <td>{pid}</td>
                  <td>{escape_html(pname)}</td>
                  <td>{escape_html(cname or "")}</td>
                  <td>{format_currency(price)}</td>
                  <td>
                    <a class="button" href="/admin/products/{pid}/edit">Edit</a>
                    <form method="post" action="/admin/products/{pid}/delete" style="display:inline"
                          onsubmit="return confirm('Delete this product?');">
                      <input type="submit" value="Delete">
                    </form>
                  </td>
                </tr>"""
        html += '</table><p><a class="button" href="/admin">Admin</a> | <a class="button" href="/">Main Page</a></p>'
        return html_page("Manage Products", html)
    except Exception:
        current_app.logger.exception("Error listing products")
        return html_page("Manage Products", "<h1>Unable to load products</h1>"), 500
    finally:
        if connection is not None:
            connection.close()


# ---------- Add ----------
@bp.route("/admin/products/new", methods=["GET", "POST"])
def add_product():
    denied = require_admin()
    if denied is not None:
        return denied

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        categories = get_categories(cursor)

        if request.method == "GET":
            return html_page("Add Product", product_form(
                {}, categories, "/admin/products/new", "Add Product", show_stock=True))

        values, price, error = parse_product_form(request.form, categories, need_stock=True)
        if error is not None:
            return html_page("Add Product", product_form(
                values, categories, "/admin/products/new", "Add Product",
                error, show_stock=True)), 400

        cursor.execute(
            "INSERT INTO product (productName, productPrice, categoryId, productDesc, productImageURL) "
            "OUTPUT INSERTED.productId VALUES (?, ?, ?, ?, ?)",
            (values["productName"], price, int(values["categoryId"]),
             values["productDesc"] or None, values["productImageURL"] or None))
        new_id = cursor.fetchone()[0]

        if values["initialStock"] != "":
            cursor.execute("SELECT TOP 1 warehouseId FROM warehouse ORDER BY warehouseId")
            warehouse = cursor.fetchone()
            if warehouse is not None:
                cursor.execute(
                    "INSERT INTO productinventory (productId, warehouseId, quantity, price) "
                    "VALUES (?, ?, ?, ?)",
                    (new_id, warehouse[0], int(values["initialStock"]), price))
        connection.commit()
        return redirect(url_for("admin_products.list_admin_products", msg="added"))
    except Exception:
        current_app.logger.exception("Error adding product")
        if connection is not None:
            connection.rollback()
        return html_page("Add Product", "<h1>Unable to add the product</h1>"), 500
    finally:
        if connection is not None:
            connection.close()


# ---------- Edit ----------
@bp.route("/admin/products/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    denied = require_admin()
    if denied is not None:
        return denied

    action = f"/admin/products/{product_id}/edit"
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        categories = get_categories(cursor)

        if request.method == "GET":
            cursor.execute(
                "SELECT productName, productPrice, categoryId, productDesc, productImageURL "
                "FROM product WHERE productId = ?", (product_id,))
            row = cursor.fetchone()
            if row is None:
                return redirect(url_for("admin_products.list_admin_products", msg="missing"))
            values = {"productName": row[0], "productPrice": str(row[1]),
                      "categoryId": row[2], "productDesc": row[3] or "",
                      "productImageURL": row[4] or ""}
            return html_page("Edit Product", product_form(
                values, categories, action, "Edit Product"))

        values, price, error = parse_product_form(request.form, categories)
        if error is not None:
            return html_page("Edit Product", product_form(
                values, categories, action, "Edit Product", error)), 400

        cursor.execute(
            "UPDATE product SET productName = ?, productPrice = ?, categoryId = ?, "
            "productDesc = ?, productImageURL = ? WHERE productId = ?",
            (values["productName"], price, int(values["categoryId"]),
             values["productDesc"] or None, values["productImageURL"] or None, product_id))
        if cursor.rowcount == 0:
            connection.rollback()
            return redirect(url_for("admin_products.list_admin_products", msg="missing"))
        connection.commit()
        return redirect(url_for("admin_products.list_admin_products", msg="saved"))
    except Exception:
        current_app.logger.exception("Error editing product")
        if connection is not None:
            connection.rollback()
        return html_page("Edit Product", "<h1>Unable to save the product</h1>"), 500
    finally:
        if connection is not None:
            connection.close()


# ---------- Delete ----------
@bp.post("/admin/products/<int:product_id>/delete")
def delete_product(product_id):
    denied = require_admin()
    if denied is not None:
        return denied

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM orderproduct WHERE productId = ?", (product_id,))
        if cursor.fetchone()[0] > 0:
            return redirect(url_for("admin_products.list_admin_products", msg="inuse"))

        cursor.execute("DELETE FROM incart WHERE productId = ?", (product_id,))
        cursor.execute("DELETE FROM productinventory WHERE productId = ?", (product_id,))
        cursor.execute("DELETE FROM product WHERE productId = ?", (product_id,))
        if cursor.rowcount == 0:
            connection.rollback()
            return redirect(url_for("admin_products.list_admin_products", msg="missing"))
        connection.commit()
        return redirect(url_for("admin_products.list_admin_products", msg="deleted"))
    except Exception:
        current_app.logger.exception("Error deleting product")
        if connection is not None:
            connection.rollback()
        return html_page("Manage Products", "<h1>Unable to delete the product</h1>"), 500
    finally:
        if connection is not None:
            connection.close()