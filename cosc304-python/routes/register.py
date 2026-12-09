from flask import Blueprint, request, current_app, redirect, url_for
from db import get_connection
from html_utils import escape_html, html_page

bp = Blueprint("register", __name__)

REG_FIELDS = [
    ("userid",     "User ID",        20, True,  "text"),
    ("password",   "Password",       30, True,  "password"),
    ("firstName",  "First Name",     40, True,  "text"),
    ("lastName",   "Last Name",      40, True,  "text"),
    ("email",      "Email",          50, True,  "text"),
    ("phonenum",   "Phone Number",   20, False, "text"),
    ("address",    "Address",        50, False, "text"),
    ("city",       "City",           40, False, "text"),
    ("state",      "State/Province", 20, False, "text"),
    ("postalCode", "Postal Code",    20, False, "text"),
    ("country",    "Country",        40, False, "text"),
]

def register_form(values, error=None):
    html = "<h1>Create an Account</h1>"
    if error:
        html += f'<p class="error">{escape_html(error)}</p>'
    html += '<form method="post" action="/register"><table>'
    for column, label, max_len, required, input_type in REG_FIELDS:
        # never re-fill the password field
        value = "" if input_type == "password" else escape_html(values.get(column, ""))
        req = " required" if required else ""
        html += (f'<tr><td>{label}</td><td>'
                 f'<input type="{input_type}" name="{column}" maxlength="{max_len}" '
                 f'value="{value}"{req}></td></tr>')
    html += ('<tr><td>Confirm Password</td><td>'
             '<input type="password" name="confirm" maxlength="30" required></td></tr>')
    html += '</table><input type="submit" value="Register"> '
    html += '<a class="button" href="/login">Already have an account?</a></form>'
    return html


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return html_page("Register", register_form({}))

    values = {}
    error = None
    for column, label, max_len, required, _ in REG_FIELDS:
        value = request.form.get(column, "")
        if column != "password":
            value = value.strip()
        values[column] = value
        if error is None:
            if required and value == "":
                error = f"{label} is required."
            elif len(value) > max_len:
                error = f"{label} must be at most {max_len} characters."

    if error is None and "@" not in values["email"]:
        error = "Please enter a valid email address."
    if error is None and values["password"] != request.form.get("confirm", ""):
        error = "Passwords do not match."
    if error is not None:
        return html_page("Register", register_form(values, error)), 400

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT 1 FROM customer WHERE userid = ?", (values["userid"],))
        if cursor.fetchone() is not None:
            return html_page("Register",
                             register_form(values, "That User ID is already taken.")), 409

        columns = ", ".join(f[0] for f in REG_FIELDS)
        placeholders = ", ".join("?" for _ in REG_FIELDS)
        params = [values[f[0]] or None for f in REG_FIELDS]
        cursor.execute(f"INSERT INTO customer ({columns}) VALUES ({placeholders})", params)
        connection.commit()
        return redirect(url_for("/login") + "?registered=1")
    except Exception:
        current_app.logger.exception("Error registering customer")
        if connection is not None:
            connection.rollback()
        return html_page("Register",
                         register_form(values, "Unable to create your account.")), 500
    finally:
        if connection is not None:
            connection.close()