
from backend.database import get_connection


def create_order(customer_name, phone, cart):
    """Save a customer's order and its items in SQLite."""

    customer_name = customer_name.strip()
    phone = phone.strip()

    if not customer_name:
        raise ValueError("Customer name cannot be empty.")

    if not phone.isdigit() or len(phone) != 10:
        raise ValueError("Enter a valid 10-digit phone number.")

    if not cart:
        raise ValueError("Your cart is empty.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Create customer or update their existing name
        cursor.execute("""
            INSERT INTO customers (name, phone)
            VALUES (?, ?)
            ON CONFLICT(phone)
            DO UPDATE SET name = excluded.name
        """, (customer_name, phone))

        # Find the customer's database ID
        cursor.execute("""
            SELECT id FROM customers
            WHERE phone = ?
        """, (phone,))

        customer_id = cursor.fetchone()["id"]

        # Create an order
        total_amount = 0
        order_items = []

        for food_id, item in cart.items():

            quantity = item["quantity"]

            if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
                raise ValueError("Invalid food quantity.")

            cursor.execute("""
                SELECT id, name, price
                FROM foods
                WHERE id = ? AND available = 1
            """, (food_id,))

            food = cursor.fetchone()

            if food is None:
                raise ValueError(
                    f"{item['name']} is no longer available."
                )

            price = food["price"]
            subtotal = price * quantity

            total_amount += subtotal

            order_items.append(
                (food["id"], quantity, price)
            )

        cursor.execute("""
            INSERT INTO orders (customer_id, total_amount)
            VALUES (?, ?)
        """, (customer_id, total_amount))

        order_id = cursor.lastrowid

        # Save each food item in the order
        for food_id, quantity, price in order_items:

            cursor.execute("""
                INSERT INTO order_items
                (order_id, food_id, quantity, item_price)
                VALUES (?, ?, ?, ?)
            """, (order_id, food_id, quantity, price))

        connection.commit()

        return order_id, total_amount

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

            

def get_order_history():
    """Retrieve all previous customer orders."""

    connection = get_connection()
    cursor = connection.cursor()


    cursor.execute("""
        SELECT
            orders.id,
            customers.name,
            customers.phone,
            orders.total_amount,
            orders.order_status,
            orders.created_at
        FROM orders
        JOIN customers
        ON orders.customer_id = customers.id
        ORDER BY orders.id DESC

    """)

    orders = cursor.fetchall()
    connection.close()

    return orders

def get_order_details(order_id):
    """Retrieve individual food items in an order."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            foods.name,
            order_items.quantity,
            order_items.item_price,
            order_item_price,
            order_items.quantity * order_items.item_price AS subtotal
        FROM order_items
        JOIN foods'
        ON order_items.food_id = foods.id
        WHARE order_items.order_id = ? 
    """, (order_id,))

    items = cursor.fetchall()
    connection.close()

    return items



def update_order_status(order_id, new_status):
    """Update the status of an existing order."""

    allowed_statuses = [
        "Pending",
        "Preparing",
        "Ready",
        "Completed",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid order status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE orders
            SET order_status = ?
            WHERE id = ?
        """, (new_status, order_id))

        connection.commit()

        if cursor.rowcount == 0:
            raise ValueError("Order not found.")

        return True

    finally:
        connection.close()
