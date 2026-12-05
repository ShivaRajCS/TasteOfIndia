import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog

from backend.food_service import (
    get_all_foods,
    add_food,
    get_food_by_id,
    update_food,
    update_food_price,
    delete_food

)

from backend.order_service import (
    get_order_history,
    update_order_status
)

import shutil
import uuid
from pathlib import Path 


class AdminDashboard:

    def __init__(self, parent, on_back):

        self.on_back = on_back

        self.window = tk.Frame(
            parent,
            bg="#f5f5f5"
        )
        self.window.pack(fill="both", expand=True)

        self.create_header()
        self.create_tabs()

        self.load_foods()
        self.load_orders()

        

    def create_header(self):

        header = tk.Frame(
            self.window,
            bg="#e85d04",
            height=75
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Button(
            header,
            text="← Back to Menu",
            command=self.on_back,
            bg="white",
            fg="#e85d04",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=15)

        tk.Label(
            header,
            text="ADMIN DASHBOARD",
            font=("Arial", 23, "bold"),
            bg="#e85d04",
            fg="white"
        ).pack(pady=18)

    def create_tabs(self):

        style = ttk.Style()
        style.configure(
            "TNotebook.Tab",
            font=("Arial", 11, "bold"),
            padding=(15, 10)
        )

        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.food_tab = tk.Frame(
            self.notebook,
            bg="white"
        )

        self.order_tab = tk.Frame(
            self.notebook,
            bg="white"
        )

        self.notebook.add(
            self.food_tab,
            text="Food Management"
        )

        self.notebook.add(
            self.order_tab,
            text="Order Management"
        )

        self.create_food_tab()
        self.create_order_tab()

    def create_food_tab(self):

        tk.Label(
            self.food_tab,
            text="Restaurant Food Menu",
            font=("Arial", 18, "bold"),
            bg="white"
        ).pack(pady=15)

        columns = (
            "id",
            "name",
            "price",
            "preparation_time",
            "category"
        )

        self.food_tree = ttk.Treeview(
            self.food_tab,
            columns=columns,
            show="headings",
            height=16
        )

        headings = {
            "id": "Food ID",
            "name": "Food Name",
            "price": "Price (₹)",
            "preparation_time": "Prep Time",
            "category": "Category"
        }

        for column, heading in headings.items():

            self.food_tree.heading(
                column,
                text=heading
            )

            self.food_tree.column(
                column,
                width=150,
                anchor="center"
            )

        self.food_tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        buttons = tk.Frame(
            self.food_tab,
            bg="white"
        )
        buttons.pack(pady=15)

        tk.Button(
            buttons,
            text="Add Food",
            bg="#198754",
            fg="white",
            width=15,
            command=self.add_food_window
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Edit Food",
            bg="#0d6efd",
            fg="white",
            width=15,
            command=self.edit_food_window
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Update Price",
            bg="#0d6efd",
            fg="white",
            width=15,
            command=self.update_price
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Remove Food",
            bg="#dc3545",
            fg="white",
            width=15,
            command=self.remove_food
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Refresh",
            width=12,
            command=self.load_foods
        ).pack(side="left", padx=8)

    def load_foods(self):

        for row in self.food_tree.get_children():
            self.food_tree.delete(row)

        foods = get_all_foods()

        for food in foods:

            self.food_tree.insert(
                "",
                tk.END,
                values=(
                    food["id"],
                    food["name"],
                    food["price"],
                    food["preparation_time"],
                    food["category"]
                )
            )

    def get_selected_food(self):

        selected = self.food_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Food",
                "Please select a food item first.",
                parent=self.window
            )
            return None

        values = self.food_tree.item(
            selected[0],
            "values"
        )

        return values

    def add_food_window(self):

        form = tk.Toplevel(self.window)
        form.title("Add New Food")
        form.geometry("400x600")
        form.configure(bg="white")
        form.resizable(False, False)

        tk.Label(
            form,
            text="Add New Food Item",
            font=("Arial", 18, "bold"),
            bg="white"
        ).pack(pady=15)

        fields = {}

        selected_image = tk.StringVar() 

        labels = [
            ("Food Name", "name"),
            ("Price", "price"),
            ("Preparation Time (minutes)", "time"),
            ("Category", "category"),
            ("Description", "description")
        ]

        for label_text, key in labels:

            tk.Label(
                form,
                text=label_text,
                bg="white"
            ).pack()

            entry = tk.Entry(
                form,
                font=("Arial", 11),
                width=30
            )

            entry.pack(pady=6)

            fields[key] = entry

        def browse_image():

            image_path = filedialog.askopenfilename(
                title="Select Food Image",
                filetypes=[
                    ("Image Files", "*.png *.jpg *.jpeg *.webp")
                ],
                parent=form
            )

            if image_path:
                selected_image.set(image_path)

        tk.Button(
            form,
            text="Browse Food Image",
            command=browse_image,
            bg="#0d6efd",
            fg="white"
        ).pack(pady=10)

        def save_food():

            try:

                name = fields["name"].get().strip()
                price = float(fields["price"].get())
                preparation_time = int(fields["time"].get())
                category = fields["category"].get().strip()

                description = fields["description"].get().strip()

                image_path = None
                
                if selected_image.get():
                    source_path = Path(selected_image.get())

                    extension = source_path.suffix.lower()
                    image_name = f"{uuid.uuid4().hex}{extension}"

                    image_folder = Path(__file__).resolve().parent.parent / "assets" / "images"
                    image_folder.mkdir(parents=True, exist_ok=True)

                    destination = image_folder / image_name

                    shutil.copy2(source_path, destination)

                    image_path = f"assets/images/{image_name}"
            

                if not name or not category:
                    raise ValueError(
                        "Please fill in all fields."
                    )

                add_food(
                    name,
                    price,
                    preparation_time,
                    category,
                    description,
                    image_path
                )

                self.load_foods()
                form.destroy()

                messagebox.showinfo(
                    "Success",
                    "Food item added successfully!",
                    parent=self.window
                )

            except ValueError as error:

                messagebox.showerror(
                    "Invalid Input",
                    str(error),
                    parent=form
                )

            except Exception as error:

                messagebox.showerror(
                    "Error",
                    str(error),
                    parent=form
                )

        tk.Button(
            form,
            text="Save Food",
            bg="#198754",
            fg="white",
            font=("Arial", 11, "bold"),
            command=save_food
        ).pack(pady=18)

    def update_price(self):

        food = self.get_selected_food()

        if food is None:
            return

        food_id = int(food[0])

        new_price = simpledialog.askfloat(
            "Update Price",
            f"Enter new price for {food[1]}:",
            minvalue=0.01,
            parent=self.window
        )

        if new_price is None:
            return

        try:

            update_food_price(
                food_id,
                new_price
            )

            self.load_foods()

            messagebox.showinfo(
                "Success",
                "Food price updated successfully!",
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )


    
    def edit_food_window(self):

        selected = self.food_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Food",
                "Please select a food item to edit.",
                parent=self.window
            )
            return

        values = self.food_tree.item(selected[0], "values")
        food_id = int(values[0])

        food = get_food_by_id(food_id)

        if food is None:
            messagebox.showerror(
                "Error",
                "Food item not found.",
                parent=self.window
            )
            return

        form = tk.Toplevel(self.window)
        form.title("Edit Food")
        form.geometry("400x650")
        form.configure(bg="white")
        form.resizable(False, False)

        tk.Label(
            form,
            text="Edit Food Item",
            font=("Arial", 18, "bold"),
            bg="white"
        ).pack(pady=15)

        fields = {}
        selected_image = tk.StringVar()

        labels = [
            ("Food Name", "name"),
            ("Price", "price"),
            ("Preparation Time (minutes)", "time"),
            ("Category", "category"),
            ("Description", "description")
        ]

        existing_values = {
            "name": food["name"],
            "price": food["price"],
            "time": food["preparation_time"],
            "category": food["category"],
            "description": food["description"] or ""
        }

        for label_text, key in labels:

            tk.Label(
                form,
                text=label_text,
                bg="white"
            ).pack()

            entry = tk.Entry(
                form,
                font=("Arial", 11),
                width=30
            )

            entry.pack(pady=6)

            entry.insert(0, str(existing_values[key]))
            fields[key] = entry

        def browse_image():

            image_path = filedialog.askopenfilename(
                title="Select New Food Image",
                filetypes=[
                    ("Image Files", "*.png *.jpg *.jpeg *.webp")
                ],
                parent=form
            )

            if image_path:
                selected_image.set(image_path)

        tk.Button(
            form,
            text="Browse New Image",
            command=browse_image,
            bg="#0d6efd",
            fg="white"
        ).pack(pady=10)

        def save_changes():

            try:

                name = fields["name"].get().strip()
                price = float(fields["price"].get())
                preparation_time = int(fields["time"].get())
                category = fields["category"].get().strip()
                description = fields["description"].get().strip()

                # Keep the existing image unless a new one is selected
                image_path = food["image_path"]

                if selected_image.get():

                    source_path = Path(selected_image.get())
                    extension = source_path.suffix.lower()
                    image_name = f"{uuid.uuid4().hex}{extension}"

                    image_folder = (
                        Path(__file__).resolve().parent.parent
                        / "assets"
                        / "images"
                    )

                    image_folder.mkdir(
                        parents=True,
                        exist_ok=True
                    )

                    destination = image_folder / image_name
                    shutil.copy2(source_path, destination)

                    image_path = f"assets/images/{image_name}"

                if not name or not category:
                    raise ValueError(
                        "Please fill in the food name and category."
                    )

                update_food(
                    food_id,
                    name,
                    price,
                    preparation_time,
                    category,
                    description,
                    image_path
                )

                self.load_foods()
                form.destroy()

                messagebox.showinfo(
                    "Success",
                    "Food item updated successfully!",
                    parent=self.window
                )

            except ValueError as error:

                messagebox.showerror(
                    "Invalid Input",
                    str(error),
                    parent=form
                )

            except Exception as error:

                messagebox.showerror(
                    "Error",
                    str(error),
                    parent=form
                )

        tk.Button(
            form,
            text="Save Changes",
            bg="#198754",
            fg="white",
            font=("Arial", 11, "bold"),
            command=save_changes
        ).pack(pady=18)


    def remove_food(self):

        food = self.get_selected_food()

        if food is None:
            return

        food_id = int(food[0])

        confirm = messagebox.askyesno(
            "Remove Food",
            f"Remove {food[1]} from the menu?",
            parent=self.window
        )

        if not confirm:
            return

        try:

            delete_food(food_id)
            self.load_foods()

            messagebox.showinfo(
                "Success",
                "Food item removed from the menu.",
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )

    def create_order_tab(self):

        tk.Label(
            self.order_tab,
            text="Customer Orders",
            font=("Arial", 18, "bold"),
            bg="white"
        ).pack(pady=15)

        columns = (
            "id",
            "name",
            "phone",
            "total",
            "status",
            "date"
        )

        self.order_tree = ttk.Treeview(
            self.order_tab,
            columns=columns,
            show="headings",
            height=17
        )

        headings = {
            "id": "Order ID",
            "name": "Customer",
            "phone": "Phone",
            "total": "Total (₹)",
            "status": "Status",
            "date": "Order Date"
        }

        for column, heading in headings.items():

            self.order_tree.heading(
                column,
                text=heading
            )

            self.order_tree.column(
                column,
                width=145,
                anchor="center"
            )

        self.order_tree.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        controls = tk.Frame(
            self.order_tab,
            bg="white"
        )
        controls.pack(pady=15)

        tk.Label(
            controls,
            text="New Status:",
            bg="white",
            font=("Arial", 11, "bold")
        ).pack(side="left", padx=8)

        self.status_box = ttk.Combobox(
            controls,
            values=[
                "Pending",
                "Preparing",
                "Ready",
                "Completed",
                "Cancelled"
            ],
            state="readonly",
            width=15
        )

        self.status_box.set("Preparing")
        self.status_box.pack(side="left", padx=8)

        tk.Button(
            controls,
            text="Update Order Status",
            bg="#198754",
            fg="white",
            command=self.change_order_status
        ).pack(side="left", padx=8)

        tk.Button(
            controls,
            text="Refresh Orders",
            command=self.load_orders
        ).pack(side="left", padx=8)

    def load_orders(self):

        for row in self.order_tree.get_children():
            self.order_tree.delete(row)

        orders = get_order_history()

        for order in orders:

            self.order_tree.insert(
                "",
                tk.END,
                values=(
                    order["id"],
                    order["name"],
                    order["phone"],
                    f"{order['total_amount']:.2f}",
                    order["order_status"],
                    order["created_at"]
                )
            )

    def change_order_status(self):

        selected = self.order_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Order",
                "Please select an order first.",
                parent=self.window
            )
            return

        values = self.order_tree.item(
            selected[0],
            "values"
        )

        order_id = int(values[0])
        new_status = self.status_box.get()

        try:

            update_order_status(
                order_id,
                new_status
            )

            self.load_orders()

            messagebox.showinfo(
                "Success",
                f"Order #{order_id} updated to {new_status}.",
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )


def open_admin_dashboard(parent):
    AdminDashboard(parent)
