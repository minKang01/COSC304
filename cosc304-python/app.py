"""COSC 304 web store — Lab 7 plus Lab 8 routes (Flask)."""

import os

from flask import Flask, render_template, session, current_app
from db import get_connection

from routes import (addcart, checkout, listorder, listprod, loaddata,
                    order, showcart, register)
from routes import (admin, customer, display_image, login, logout,review,
                    product, ship, validate_login, recommend, admin_product, admin_reports)

# The Lab 7 views directory now contains a dynamic Jinja home page.
app = Flask(__name__, template_folder="views")
# Only for local course development; production keys must be private/random.
app.secret_key = os.getenv("FLASK_SECRET_KEY", "cosc304-local-lab-session-secret")


def check_is_admin():
    user_id = session.get("authenticatedUser")
    if not user_id:
        return False

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT role FROM customer WHERE userid = ?", (user_id,))
        row = cursor.fetchone()
        return row is not None and row[0] == "admin"
    except Exception:
        current_app.logger.exception("Error checking admin role")
        return False
    finally:
        if connection is not None:
            connection.close()


@app.get("/")
def index():
    return render_template("index.html", user_name=session.get("authenticatedUser"), is_admin = check_is_admin())


for module in (loaddata, listorder, listprod, addcart, showcart, checkout, order,
               login, validate_login, logout, review, recommend, product, display_image,
               admin, customer, ship, register, admin_product, admin_reports):
    app.register_blueprint(module.bp)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=True)
