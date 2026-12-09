from flask import Blueprint, request,session, current_app, url_for, redirect
from db import get_connection
from html_utils import escape_html, html_page
from routes.auth import require_login

bp = Blueprint("review", __name__)

def error_page(msg, product_id = None):
    back = (f'<a href="/product?id={product_id}">Back to product</a>'
            if product_id else '<a class="button" href = "/listprod">Countinue Shopping</a>')
    return html_page("Review Error", f"<h1>{escape_html(msg)}</h1><p>{back}</p>")

@bp.post("/review")
def review_products():
    redirect_responce = require_login()
    if redirect_responce is not None:
        return redirect_responce
    product_id_text = request.form.get("productId", "")
    rating_text = request.form.get("rating", "")
    comment = request.form.get("comment","").strip()
    if not product_id_text.isdecimal() or int(product_id_text) <= 0:
        return error_page("Invalid product ID")
    product_id = int(product_id_text)

    if not rating_text.isdecimal() or not (1 <= int(rating_text) <= 5):
        return error_page("Invalid rating", product_id= product_id)
    rating = int(rating_text)

    if len(comment) > 1000:
        return error_page("Too long comment", product_id=product_id)
    
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT customerId FROM customer WHERE userid = ?", (session["authenticatedUser"],))
        customer = cursor.fetchone()
        if customer is None:
            return error_page("Customer DNE", product_id=product_id)
        customer_id = customer[0]
        insert = """INSERT INTO review (reviewRating, reviewDate, customerId, productId, reviewComment) 
                    SELECT ?, GETDATE(), ?,?,? 
                    WHERE EXISTS (SELECT 1 FROM product WHERE productId = ?)"""

        cursor.execute(insert, rating, customer_id, product_id, comment, product_id)
        if cursor.rowcount == 0:
            connection.rollback()
            return error_page("Product ID does not exist")
        connection.commit()
        return redirect(url_for("product.product_details", id = product_id))
    except Exception:
        current_app.logger.exception("Error retrieving customer information")
        if connection is not None:
            connection.rollback()
        return html_page("Review Error", 
                         "<h1>Unable to save you review</h1>"), 500
    finally:
        if connection is not None:
            connection.close()