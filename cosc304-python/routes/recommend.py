from flask import Blueprint, session, current_app, url_for
from db import get_connection
from html_utils import escape_html, format_currency, html_page
from routes.auth import require_login

bp = Blueprint("recommend", __name__)

def get_customer_id(cursor, user_id):
    cursor.execute("SELECT customerId FROM customer WHERE userid = ?", (user_id,))
    row = cursor.fetchone()
    return row[0] if row else None


def get_recommendation(cursor, customer_id, count=5):
    if customer_id is not None:
        cursor.execute("""
            SELECT p.productId, p.productName, p.productPrice
            FROM product AS p
            JOIN (
                SELECT p2.categoryId, SUM(op.quantity) AS qty
                FROM ordersummary AS os
                JOIN orderproduct AS op ON os.orderId = op.orderId
                JOIN product p2 ON op.productId = p2.productId
                WHERE os.customerId = ?
                GROUP BY p2.categoryId
            ) AS fav ON p.categoryId = fav.categoryId
            WHERE p.productId NOT IN (
                SELECT op.productId
                FROM ordersummary AS os
                JOIN orderproduct op ON os.orderId = op.orderId
                WHERE os.customerId = ?
            )
            ORDER BY fav.qty DESC, p.productName
        """, [customer_id, customer_id])
        rows = cursor.fetchmany(count)
        if rows:
            return rows

    cursor.execute("""
        SELECT p.productId, p.productName, p.productPrice
        FROM product p
        JOIN orderproduct op ON p.productId = op.productId
        GROUP BY p.productId, p.productName, p.productPrice
        ORDER BY SUM(op.quantity) DESC
    """)
    return cursor.fetchmany(count)

def render_recommendation(cursor):
    user_id = session.get("authenticatedUser")
    customer_id = get_customer_id(cursor, user_id) if user_id else None
    recs = get_recommendation(cursor, customer_id)
    html = "<h3>Recommended for you</h3><ul>"
    for r in recs:
        detail = escape_html(url_for("product.product_details", id=r[0]))
        html += f'<p><li><a class="button" href="{detail}">{escape_html(r[1])}</a> - {format_currency(r[2])}</li></p>'
    return html + "</ul>"

@bp.get("/recommend")
def recommend_page():
    redirect_response = require_login()
    if redirect_response is not None:
        return redirect_response

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        return html_page("Recommendations", render_recommendation(cursor))
    except Exception:
        current_app.logger.exception("Unable to load recommendations")
        return html_page("Error", "<p>Unable to load recommendations.</p>"), 500
    finally:
        if connection is not None:
            connection.close()