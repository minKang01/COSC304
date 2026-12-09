"""Question 2 (10 marks): display/search products and provide cart links."""

from flask import Blueprint, request, current_app, url_for
from db import get_connection
from html_utils import escape_html, format_currency, html_page
from routes.recommend import render_recommendation
bp = Blueprint("listprod", __name__)


@bp.get("/listprod")
def list_products():
    name = request.args.get("productName", "")
    category_name = request.args.get("categoryName", "")
    sort = request.args.get("sort", "")
    connection = None
    try:
        # TODO (Q2): Open a connection with get_connection().
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT categoryName FROM category ORDER BY categoryName")
        categories = [row[0] for row in cursor.fetchall()]

        options = '<option value="">All Categories</option>'
        for cat in categories:
            selected = " selected" if cat == category_name else ""
            options += f'<option value="{escape_html(cat)}"{selected}>{escape_html(cat)}</option>'

        sort_choices = [("", "Default"), ("price_asc", "Price: Low to High"), ("price_desc","Price: High to Low")]
        sort_options = ""
        for value, label in sort_choices:
            selected = " selected" if value == sort else ""
            sort_options += f'<option value="{value}"{selected}>{label}</option>'
        
        form = f"""
            <h1>Search for the products you want to buy:</h1>
            <form method="get" action="/listprod">
            <input type="text" name="productName" size="50" value="{escape_html(name)}">
            <select name="categoryName">{options}</select>
            <select name="sort">{sort_options}</select>
            <input type="submit" value="Submit">
            <input type="reset" value="Reset">
            (Leave blank for all products)
            </form>
        """

        # One combined query
        sql = """SELECT productId, productName, productPrice
                 FROM product JOIN category ON product.categoryId = category.categoryId
                 WHERE 1=1"""
        params = []

        has_name = name.strip() != ""
        has_category_name = category_name.strip() != ""

        if has_name:
            sql += " AND productName LIKE ?"
            params.append(f"%{name}%")
        if has_category_name:
            sql += " AND categoryName = ?"
            params.append(category_name)

        order_by = {
            "price_asc": " ORDER BY productPrice ASC",
            "price_desc": " ORDER BY productPrice DESC",
        }
        sql += order_by.get(sort, " ORDER BY productName")
        cursor.execute(sql, params)
        heading = ""
        # TODO: Display a table with product ID, name, and formatted price.
        if has_name and has_category_name:
            heading += "Products containing with category '" + escape_html(name + " and " + category_name) + "'"
        elif has_category_name:
            heading += "Category products '" + escape_html(category_name) + "'"
        elif has_name:
            heading += "Products containing'" + escape_html(name) + "'"
        else:
            heading = "All Products"

        html = f"""
            <h2>{heading}</h2>
            <table border="1">
            <tr><th></th><th>Product Name</th><th>Price</th></tr>
        """

        # TODO: Each product needs a link to:
        #       /addcart?id=(productId)&name=(productName)&price=(productPrice)
        #       Use flask.url_for('addcart.add_to_cart', id=..., name=..., price=...)
    #           so special characters are URL-encoded correctly.
        # Use escape_html and format_currency when displaying values.
        for product in cursor:
            link = escape_html(url_for("addcart.add_to_cart", id=product[0], name=product[1], price=str(product[2])))
           
            # Lab 8: the product name links to the product detail page
            detail_link = escape_html(url_for("product.product_details", id=product[0]))
            product_name = escape_html(product[1])
            price = format_currency(product[2])

            html += f"""
                <tr><td><a class="button" href="{link}">Add to Cart</a></td><td><a class="button" href="{detail_link}">{product_name}</a></td><td>{price}</td></tr>
            """

        html += """
            </table>
        """
        rec_html = ""
        if not has_name and not has_category_name:
            rec_cursor = connection.cursor()
            rec_html = render_recommendation(rec_cursor)
        return html_page("Min and Harsh Shop", form + rec_html + html)
    
    except Exception:
        current_app.logger.exception("Unable to list products")
        return html_page("Product Search Error",
                         "<p>Unable to search products.</p>"), 500
    
    finally:
        # TODO (Q2): Close the connection if it was opened.
        if connection is not None:
            connection.close()