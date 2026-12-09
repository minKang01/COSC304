"""Small HTML helpers. Full template engines are not required for this lab."""

from decimal import Decimal
from html import escape


def escape_html(value):
    return escape("" if value is None else str(value), quote=True)


def format_currency(value):
    return f"${Decimal(str(value)):.2f}"


def html_page(title, body):
    return ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"<title>{escape_html(title)}</title>"
            "<link rel='stylesheet' href='/static/style.css'></head>"
            "<body>"
            "<nav class='topbar'>"
            "<a href='/'>Home</a>"
            "<a href='/listprod'>Shop</a>"
            "<a href='/listorder'>Orders</a>"
            "<a href='/customer'>Account</a>"
            "<a href='/recommend'>Recommended</a>"
            "</nav>"
            f"<main>{body}</main>"
            "</body></html>")