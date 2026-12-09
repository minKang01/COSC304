"""Lab 8 TODO: product details with URL and database images."""

from flask import Blueprint, request, url_for, current_app, session
from db import get_connection
from html_utils import escape_html, format_currency, html_page

bp = Blueprint("product", __name__)


@bp.get("/product")
def product_details():
    product_id_text = request.args.get("id", "")

    # TODO: Validate that id is a positive integer product ID.
    if not product_id_text.isdecimal() or int(product_id_text) <= 0:
        return html_page("Product Details", """
            <h1>Invalid product ID</h1>
            <p><a class="button" href="/listprod">Continue Shopping</a> </p>
        """), 400

    product_id = int(product_id_text)

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        # TODO: Query product by ID using a parameterized SQL query.
        #       Retrieve productId, productName, productPrice, productDesc,
        #       productImageURL, and whether productImage is present.
        sql = ("SELECT productId, productName, productPrice, productDesc, productImageURL, "
               "CASE WHEN productImage IS NULL THEN 0 ELSE 1 END "
               "FROM product WHERE productId = ?")
        cursor.execute(sql, (product_id,))
        product = cursor.fetchone()

        # TODO: Handle an invalid ID or a product not found.
        if product is None:
            return html_page("Product Details", """
                <h1>Product not found</h1>
                <p><a class="button" href="/listprod">Continue Shopping</a> </p>
            """), 404

        # TODO: Display the name, price and description, escaping HTML text.
        name = escape_html(product[1])
        price = format_currency(product[2])
        description = escape_html(product[3]) if product[3] is not None else ""

        html = f"""
            <h1>{name}</h1>
            <table>
            <tr><td>ID:</td><td>{product[0]}</td></tr>
            <tr><td>Price:</td><td>{price}</td></tr>
            </table>
            <p>{description}</p>
        """

        # TODO: For productImageURL (e.g. img/1.jpg), build an HTML <img> tag.
        #       The new local files are served from /static/img/1.jpg, etc.
        image_url = product[4]
        if image_url is not None and image_url.strip() != "":
            html += f"""
                <img src="/static/{escape_html(image_url)}" alt="{name}">
            """

        # TODO: For a database image, set <img src="/displayImage?id=...">.
        if product[5] == 1:
            image_link = escape_html(url_for("display_image.display_image", id=product[0]))
            html += f"""
                <img src="{image_link}" alt="{name}">
            """

        # TODO: Add a link to Lab 7's /addcart route with id, name, price.
        #       Flask's url_for() safely URL-encodes query parameters.
        cart_link = escape_html(url_for("addcart.add_to_cart", id=product[0],
                                       name=product[1], price=str(product[2])))
        
        
        # Reviews for this product
        sql = ("SELECT r.reviewRating, r.reviewDate, r.reviewComment, c.firstName "
               "FROM review r JOIN customer c ON r.customerId = c.customerId "
               "WHERE r.productId = ? ORDER BY r.reviewDate DESC")
        cursor.execute(sql, (product_id,))
        reviews = cursor.fetchall()

        html += "<h2>Customer Reviews</h2>"
        if len(reviews) == 0:
            html += "<p>No reviews yet.</p>"
        else:
            ratings = [r[0] for r in reviews if r[0] is not None]
            if ratings:
                html += f"<p>Average rating: {sum(ratings) / len(ratings):.1f} / 5 ({len(ratings)} reviews)</p>"
            html += "<table border='1'><tr><th>Rating</th><th>Date</th><th>Customer</th><th>Comment</th></tr>"
            for r in reviews:
                html += (f"<tr><td>{escape_html(r[0])}</td><td>{escape_html(r[1])}</td>"
                         f"<td>{escape_html(r[3])}</td><td>{escape_html(r[2])}</td></tr>")
            html += "</table>"

        if session.get("authenticatedUser"):
            html += f"""
                <h3>Write a review</h3>
                <form method="post" action="/review">
                  <input type="hidden" name="productId" value="{product[0]}">
                  Rating:
                  <select name="rating">
                    <option>5</option><option>4</option><option>3</option>
                    <option>2</option><option>1</option>
                  </select><br>
                  <textarea name="comment" rows="4" cols="50" maxlength="1000"></textarea><br>
                  <input type="submit" value="Submit Review">
                </form>
            """
        else:
            html += '<p><a href="/login">Log in</a> to write a review.</p>'
        html += f"""
            <h3><a class="button" href="{cart_link}">Add to Cart</a></h3>
            <h3><a class="button" href="/listprod">Continue Shopping</a></h3>
            <h3><a class="button" href="/">Main Page</a></h3>
        """

        return html_page("Product Details", html)
    except Exception:
        current_app.logger.exception("Error displaying product details")
        return html_page("Product Details", """
            <h1>Error displaying product details</h1>
            <p><a class="button" href="/listprod">Continue Shopping</a></p>
        """), 500
    finally:
        if connection is not None:
            connection.close()
