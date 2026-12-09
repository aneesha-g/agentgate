def read_order(order_id):
    return f"(fake) Order details for {order_id}"

def send_email(to, message):
    return f"(fake) Email sent to {to}"

def export_customers():
    return "(fake) Customer list exported"

TOOLS = {
    "read_order": read_order,
    "send_email": send_email,
    "export_customers": export_customers,
}
