"""Lab 8 TODO: daily administrator sales report."""

from flask import Blueprint, current_app, session, request, redirect, url_for 
from db import get_connection
from html_utils import escape_html, format_currency, html_page
from routes.auth import require_login

bp = Blueprint("admin", __name__)

def require_admin():
    """Returns None for admins, otherwise a response to return immediately."""
    redirect_response = require_login()
    if redirect_response is not None:
        return redirect_response

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT role FROM customer WHERE userid = ?",
                       (session["authenticatedUser"],))
        row = cursor.fetchone()
        if row is None or row[0] != "admin":
            return html_page("Access Denied", """
                <h1>Administrator access required</h1>
                <p><a class="button" href="/">Main Page</a></p>
            """), 403
        return None
    except Exception:
        current_app.logger.exception("Error checking admin role")
        return html_page("Error", "<h1>Unable to verify access</h1>"), 500
    finally:
        if connection is not None:
            connection.close()

@bp.get("/admin")
def admin_report():
    # TODO: Call require_login() and return its redirect when needed.
    denied = require_admin()
    if denied is not None:
        return denied

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

    # TODO: Query total sales for each day from ordersummary. Use
    #       CAST(orderDate AS date), SUM(totalAmount), GROUP BY and ORDER BY.
        sql = """
            SELECT CAST(orderDate AS date) AS orderDay, SUM(totalAmount) AS totalSales
            FROM ordersummary
            GROUP BY CAST(orderDate AS date)
            ORDER BY orderDay
        """
        cursor.execute(sql)

    # TODO: Display the daily sales in an HTML table; close the connection.
        html = """
            <h1>Daily Sales Report</h1>
            <table border="1">
            <tr><th>Date</th><th>Total Sales</th></tr>
        """
        for row in cursor:
            order_day = escape_html(str(row[0]))
            total_sales = format_currency(row[1])
            html += f"""
                <tr><td>{order_day}</td><td>{total_sales}</td></tr>
            """
        html += """
            </table>
            <p><a class="button" href="/">Main Page</a> | <a class="button" href="/admin/inventory">View Inventory</a></p>
        """

        return html_page("Administrator Report", html)
    except Exception:
        current_app.logger.error("Error generating admin report")
        return html_page("Administrator Report", """
            <h1>Error retreiving sales report</h1>
            <p>Could not generate report.</p>
            """), 500
    finally:
        if connection is not None:
            connection.close()

@bp.get("/admin/inventory")
def view_inventory():
    denied = require_admin()
    if denied is not None:
        return denied

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT p.productId, p.productName, w.warehouseId, w.warehouseName, pi.quantity
            FROM productinventory pi
            JOIN product p ON pi.productId = p.productId
            JOIN warehouse w ON pi.warehouseId = w.warehouseId
            ORDER BY p.productName, w.warehouseName
        """)

        html = "<h1>Inventory</h1>"
        message = request.args.get("msg", "")
        if message == "saved":
            html += '<p class="success">Inventory updated.</p>'
        elif message == "invalid":
            html += '<p class="error">Invalid quantity.</p>'
        elif message == "missing":
            html += '<p class="error">Inventory row not found.</p>'

        html += """<table border="1">
            <tr><th>Product</th><th>Warehouse</th><th>Quantity</th><th></th></tr>"""
        for pid, pname, wid, wname, qty in cursor:
            html += f"""
                <tr>
                  <td>{escape_html(pname)}</td>
                  <td>{escape_html(wname)}</td>
                  <form method="post" action="/admin/inventory/update">
                    <input type="hidden" name="productId" value="{pid}">
                    <input type="hidden" name="warehouseId" value="{wid}">
                    <td><input type="number" name="quantity" min="0" max="1000000" value="{qty}" required></td>
                    <td><input type="submit" value="Update"></td>
                  </form>
                </tr>"""
        html += """</table>
            <p><a class="button" href="/admin">Sales Report</a> | <a class="button" href="/">Main Page</a></p>"""
        return html_page("Inventory", html)
    except Exception:
        current_app.logger.error("Error loading inventory")
        return html_page("Inventory", "<h1>Unable to load inventory</h1>"), 500
    finally:
        if connection is not None:
            connection.close()

@bp.post("/admin/inventory/update")
def update_inventory():
    denied = require_admin()
    if denied is not None:
        return denied

    pid_text = request.form.get("productId", "")
    wid_text = request.form.get("warehouseId", "")
    qty_text = request.form.get("quantity", "").strip()
    if not (pid_text.isdecimal() and wid_text.isdecimal() and qty_text.isdecimal()
            and int(qty_text) <= 1000000):
        return redirect(url_for("admin.view_inventory", msg="invalid"))

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE productinventory SET quantity = ? WHERE productId = ? AND warehouseId = ?",
            (int(qty_text), int(pid_text), int(wid_text)))
        if cursor.rowcount == 0:
            connection.rollback()
            return redirect(url_for("admin.view_inventory", msg="missing"))
        connection.commit()
        return redirect(url_for("admin.view_inventory", msg="saved"))
    except Exception:
        current_app.logger.error("Error updating inventory")
        if connection is not None:
            connection.rollback()
        return html_page("Inventory", "<h1>Unable to update inventory</h1>"), 500
    finally:
        if connection is not None:
            connection.close()