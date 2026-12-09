import json
from datetime import datetime, timedelta

from flask import Blueprint, request, current_app
from db import get_connection
from html_utils import escape_html, format_currency, html_page
from routes.admin import require_admin

bp = Blueprint("admin_reports", __name__)


def parse_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        return None


def to_json(data):
    # "<" is escaped so a product name like "</script>" can't break out of the script tag
    return json.dumps(data).replace("<", "\\u003c")


def labels_and_values(rows):
    return {"labels": [str(r[0]) for r in rows],
            "values": [float(r[1] or 0) for r in rows]}


@bp.get("/admin/reports")
def reports():
    denied = require_admin()
    if denied is not None:
        return denied

    start_text = request.args.get("start", "")
    end_text = request.args.get("end", "")
    start, end = parse_date(start_text), parse_date(end_text)
    if start is None:
        start_text = ""
    if end is None:
        end_text = ""

    where, params = "WHERE 1=1", []
    if start is not None:
        where += " AND os.orderDate >= ?"
        params.append(start)
    if end is not None:
        where += " AND os.orderDate < ?"
        params.append(end + timedelta(days=1))   # include the whole end day

    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(f"""
            SELECT CAST(os.orderDate AS date) AS d, SUM(os.totalAmount)
            FROM ordersummary os {where}
            GROUP BY CAST(os.orderDate AS date) ORDER BY d""", params)
        daily = labels_and_values(cursor.fetchall())

        cursor.execute(f"""
            SELECT TOP 10 p.productName, SUM(op.quantity * op.price) AS revenue
            FROM orderproduct op
            JOIN ordersummary os ON op.orderId = os.orderId
            JOIN product p ON op.productId = p.productId
            {where}
            GROUP BY p.productName ORDER BY revenue DESC""", params)
        top_products = labels_and_values(cursor.fetchall())

        cursor.execute(f"""
            SELECT c.categoryName, SUM(op.quantity * op.price) AS revenue
            FROM orderproduct op
            JOIN ordersummary os ON op.orderId = os.orderId
            JOIN product p ON op.productId = p.productId
            JOIN category c ON p.categoryId = c.categoryId
            {where}
            GROUP BY c.categoryName ORDER BY revenue DESC""", params)
        by_category = labels_and_values(cursor.fetchall())

        cursor.execute(f"""
            SELECT TOP 5 c.firstName + ' ' + c.lastName, SUM(os.totalAmount) AS spent
            FROM ordersummary os
            JOIN customer c ON os.customerId = c.customerId
            {where}
            GROUP BY c.customerId, c.firstName, c.lastName ORDER BY spent DESC""", params)
        top_customers = labels_and_values(cursor.fetchall())

        cursor.execute(f"""
            SELECT COUNT(*), ISNULL(SUM(os.totalAmount), 0)
            FROM ordersummary os {where}""", params)
        order_count, revenue = cursor.fetchone()

        # Low stock is a current snapshot, so the date filter doesn't apply
        cursor.execute("""
            SELECT p.productName, SUM(pi.quantity) AS stock
            FROM productinventory pi JOIN product p ON pi.productId = p.productId
            GROUP BY p.productName HAVING SUM(pi.quantity) <= 3
            ORDER BY stock, p.productName""")
        low_stock = cursor.fetchall()

        avg_order = (revenue / order_count) if order_count else 0

        low_rows = "".join(
            f"<tr><td>{escape_html(n)}</td><td>{q}</td></tr>" for n, q in low_stock
        ) or '<tr><td colspan="2">Nothing is running low.</td></tr>'

        page = """
        <h1>Sales Reports</h1>
        <form method="get" action="/admin/reports">
          From <input type="date" name="start" value="__START__">
          To <input type="date" name="end" value="__END__">
          <input type="submit" value="Apply"> <a href="/admin/reports">Clear</a>
        </form>
        <p><b>Orders:</b> __COUNT__ &nbsp; <b>Revenue:</b> __REVENUE__ &nbsp;
           <b>Average order:</b> __AVG__</p>

        <div style="max-width:800px"><h3>Daily sales</h3><canvas id="daily"></canvas></div>
        <div style="max-width:800px"><h3>Top 10 products by revenue</h3><canvas id="products"></canvas></div>
        <div style="max-width:420px"><h3>Revenue by category</h3><canvas id="category"></canvas></div>
        <div style="max-width:800px"><h3>Top 5 customers</h3><canvas id="customers"></canvas></div>

        <h3>Low stock (3 or fewer)</h3>
        <table border="1"><tr><th>Product</th><th>Units</th></tr>__LOW__</table>
        <p><a class="button" href="/admin">Admin</a> | <a class="button" href="/">Main Page</a></p>

        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script>
        const D = __DATA__;
        const money = v => '$' + Number(v).toFixed(2);
        const opts = {plugins: {legend: {display: false}},
                      scales: {y: {beginAtZero: true, ticks: {callback: money}}}};
        new Chart(document.getElementById('daily'), {type: 'line',
          data: {labels: D.daily.labels, datasets: [{data: D.daily.values, tension: 0.2}]},
          options: opts});
        new Chart(document.getElementById('products'), {type: 'bar',
          data: {labels: D.products.labels, datasets: [{data: D.products.values}]},
          options: opts});
        new Chart(document.getElementById('category'), {type: 'doughnut',
          data: {labels: D.category.labels, datasets: [{data: D.category.values}]}});
        new Chart(document.getElementById('customers'), {type: 'bar',
          data: {labels: D.customers.labels, datasets: [{data: D.customers.values}]},
          options: Object.assign({indexAxis: 'y'}, {plugins: {legend: {display: false}}}) });
        </script>
        """
        page = (page.replace("__START__", escape_html(start_text))
                    .replace("__END__", escape_html(end_text))
                    .replace("__COUNT__", str(order_count))
                    .replace("__REVENUE__", format_currency(revenue))
                    .replace("__AVG__", format_currency(avg_order))
                    .replace("__LOW__", low_rows)
                    .replace("__DATA__", to_json({
                        "daily": daily, "products": top_products,
                        "category": by_category, "customers": top_customers})))
        return html_page("Sales Reports", page)
    except Exception:
        current_app.logger.exception("Error building reports")
        return html_page("Sales Reports", "<h1>Unable to build reports</h1>"), 500
    finally:
        if connection is not None:
            connection.close()