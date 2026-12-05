
from backend.database import get_connection


def add_initial_foods():

    foods = [
        ("Paneer Butter Masala", 250, 15, "Main Course"),
        ("Garlic Naan", 50, 8, "Bread"),
        ("Chicken Biryani", 320, 20, "Biryani"),
        ("Dal Makhani", 220, 12, "Main Course"),
        ("Masala Dosa", 120, 10, "South Indian")
    ]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM foods")
    food_count = cursor.fetchone()[0]

    if food_count == 0:
        cursor.executemany("""
            INSERT INTO foods (name, price, preparation_time, category)
            VALUES (?, ?, ?, ?)
        """, foods)

        connection.commit()
        print("Initial food menu added successfully!")

    else:
        print("Food menu already exists. No duplicates added.")

    connection.close()


def get_all_foods():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM foods
        WHERE available = 1
        ORDER BY id
    """)

    foods = cursor.fetchall()

    connection.close()

    return foods


def get_food_by_id(food_id):

    connection =get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM foods
        WHERE id = ?
    """, (food_id,))

    food = cursor.fetchone()

    connection.close()

    return food


def update_food(food_id, name, price, preparation_time, category, description="", image_path=None):

    if not name.strip():
        raise ValueError("Food name cannot be empty.")

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    if preparation_time <= 0:
        raise ValueError("Preparation time must be greater than zero.")

    if not category.strip():
        raise ValueError("Category cannot be empty.")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE foods
        SET name = ?,
            price = ?,
            preparation_time = ?,
            category = ?,
            description = ?,
            image_path = ?
        WHERE id = ?
    """, (
        name.strip(),
        price,
        preparation_time,
        category.strip(),
        description.strip(),
        image_path,
        food_id
    ))

    connection.commit()
    connection.close()

    print(f"{name} updated successfully!")



# def add_food(name, price, preparation_time, category, description="", image_path=None):
#     """Add a new food item to the menu."""

#     if not name.strip():
#         raise ValueError("Food name cannot be empty.")

#     if price <= 0:
#         raise ValueError("Price must be greater than zero.")

#     if preparation_time <= 0:
#         raise ValueError("Preparation time must be greater than zero.")

#     if not category.strip():
#         raise ValueError("Category cannot be empty.")

#     connection = get_connection()
#     cursor = connection.cursor()

#     cursor.execute("""
#         INSERT INTO foods 
#         (name, price, preparation_time, category, description, image_path)
#         VALUES (?, ?, ?, ?, ?, ?)
#     """, (
#         name.strip(),
#         price,
#         preparation_time,
#         category.strip(),
#         description.strip(),
#         image_path
#     ))

#     connection.commit()
#     connection.close()

#     print(f"{name} added successfully!")


def add_food(name, price, preparation_time, category, description="", image_path=None):
    """Add a new food item to the menu."""

    if not name.strip():
        raise ValueError("Food name cannot be empty.")

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    if preparation_time <= 0:
        raise ValueError("Preparation time must be greater than zero.")

    if not category.strip():
        raise ValueError("Category cannot be empty.")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO foods
        (name, price, preparation_time, category, description, image_path)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        name.strip(),
        price,
        preparation_time,
        category.strip(),
        description.strip(),
        image_path
    ))

    connection.commit()
    connection.close()

    print(f"{name} added successfully!")



def update_food_price(food_id, new_price):
    """Update the price of an existing food item."""

    if new_price <= 0:
        raise ValueError("Price must be greater than zero.")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE foods
        SET price = ?
        WHERE id = ? AND available = 1
    """, (new_price, food_id))

    connection.commit()

    if cursor.rowcount == 0:
        print("Food item not found.")
    else:
        print("Food price updated successfully!")

    connection.close()


def delete_food(food_id):
    """Mark a food item as unavailable."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE foods
        SET available = 0
        WHERE id = ? AND available = 1
    """, (food_id,))

    connection.commit()

    if cursor.rowcount == 0:
        print("Food item not found.")
    else:
        print("Food item removed from the menu.")

    connection.close()

def search_foods(search_text):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        sql = """
            SELECT *
            FROM foods
            WHERE available = 1
            AND name LIKE ?
            ORDER BY id
        """

        cursor.execute(sql, (f"%{search_text}%",))

        return cursor.fetchall()

    finally:
        connection.close()


def get_foods_by_category(category):

    if category == "All":
        return get_all_foods()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM foods
            WHERE available = 1
            AND category = ?
            ORDER BY id
        """, (category,))

        return cursor.fetchall()

    finally:
        connection.close()
