"""Lab 8 TODO: show information for the currently logged-in customer."""

from flask import Blueprint, session, current_app, request, redirect, url_for
from db import get_connection
from html_utils import escape_html, html_page
from routes.auth import require_login

bp = Blueprint("customer", __name__)


@bp.get("/customer")
def customer_information():
    redirect_response = require_login()
    if redirect_response is not None:
        return redirect_response

    username = session["authenticatedUser"]
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
    
    # TODO: Use a parameterized SQL query to find customer.userid = username.
    #       Do not use a customer ID submitted in the URL.
        sql = "SELECT firstName, lastName, email, phonenum, address, city, state, postalCode, country FROM customer WHERE userid = ?"
        cursor.execute(sql, username)
        customer = cursor.fetchone()

    # TODO: Display customer name/contact/address, but NEVER the password.
        if customer is None:
            return html_page("Customer Information", """
                <h1>Customer info not found</h1>
                <p><a class="button" href="/">Main Page</a></p>
            """), 404

    # TODO: Handle a missing customer record; close database resources.
        labels = ["First Name", "Last Name", "Email", "Phone Number", "Address", "City", "State", "Postal Code", "Country"]
        html = "<h1>Customer Info</h1><table border='1'>"
        for i in range(len(labels)):
            if customer[i] is None:
                value = ""
            else:
                value = escape_html(str(customer[i]))
            html += f"<tr><td>{labels[i]}</td><td>{value}</td></tr>"
        html += "</table><p><a class='button' href='/customer/edit'>Edit Information</a> | <a class='button' href='/'>Main Page</a></p>"
        return html_page("Customer Information", html)
    except Exception:
        current_app.logger.exception("Error retrieving customer information")
        return html_page("Customer Information", """
            <h1>Error retrieving customer information</h1>
            <p><a class="button" href="/">Main Page</a></p>
        """), 500
    finally:
        if connection is not None:
            connection.close()


FIELDS = [
    ("firstName",  "First Name",     40, True),
    ("lastName",   "Last Name",      40, True),
    ("email",      "Email",          50, True),
    ("phonenum",   "Phone Number",   20, False),
    ("address",    "Address",        50, False),
    ("city",       "City",           40, False),
    ("state",      "State/Province", 20, False),
    ("postalCode", "Postal Code",    20, False),
    ("country",    "Country",        40, False),
]

def edit_form(values, error = None):
    html = "<h1>Edit customer info</h1>"
    if error:
        html += f'<p style="color:red">{escape_html(error)}</p>'
    html += '<form method="post" action="/customer/update"><table>'
    for column, label, max_len, required in FIELDS:
        value = escape_html(values.get(column) or "")
        req = " required" if required else ""
        html += (f'<tr><td>{label}</td><td>'
                 f'<input type="text" name="{column}" maxlength="{max_len}" '
                 f'value="{value}"{req}></td></tr>')
    html += '</table><input type="submit" value="Save"> '
    html += '<a class="button" href="/customer">Cancel</a></form>'
    return html

@bp.get("/customer/edit")
def edit_customer():
    redirect_response = require_login()
    if redirect_response is not None:
        return redirect_response

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        columns = ", ".join(f[0] for f in FIELDS)
        cursor.execute(f"SELECT {columns} FROM customer WHERE userid = ?",
                       (session["authenticatedUser"],))
        row = cursor.fetchone()
        if row is None:
            return html_page("Customer Information",
                             "<h1>Customer info not found</h1>"), 404
        values = {f[0]: row[i] for i, f in enumerate(FIELDS)}
        return html_page("Edit Customer Information", edit_form(values))
    except Exception:
        current_app.logger.exception("Error loading edit form")
        return html_page("Customer Information",
                         "<h1>Unable to load your information</h1>"), 500
    finally:
        if connection is not None:
            connection.close()

@bp.post("/customer/update")
def update_customer():
    redirect_response = require_login()
    if redirect_response is not None:
        return redirect_response

    values = {}
    error = None
    for column, label, max_len, required in FIELDS:
        value = request.form.get(column, "").strip()
        values[column] = value
        if required and value == "":
            error = f"{label} is required."
        elif len(value) > max_len:
            error = f"{label} must be at most {max_len} characters."
    if error is None and "@" not in values["email"]:
        error = "Please enter a valid email address."
    if error is not None:
        return html_page("Edit Customer Information", edit_form(values, error)), 400

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        set_clause = ", ".join(f"{f[0]} = ?" for f in FIELDS)
        params = [values[f[0]] or None for f in FIELDS] + [session["authenticatedUser"]]
        cursor.execute(f"UPDATE customer SET {set_clause} WHERE userid = ?", params)
        if cursor.rowcount == 0:
            connection.rollback()
            return html_page("Customer Information",
                             "<h1>Customer info not found</h1>"), 404
        connection.commit()
        return redirect(url_for("customer.customer_information"))
    except Exception:
        current_app.logger.exception("Error updating customer information")
        if connection is not None:
            connection.rollback()
        return html_page("Customer Information",
                         "<h1>Unable to save your changes</h1>"), 500
    finally:
        if connection is not None:
            connection.close()
