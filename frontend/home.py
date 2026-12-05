from PIL import Image, ImageTk
from pathlib import Path
# from frontend.admin import open_admin_dashboard
from frontend.admin import AdminDashboard
from backend.billing import generate_receipt
import tkinter as tk
from tkinter import messagebox

from backend.food_service import (
    get_all_foods,
    search_foods,
    get_foods_by_category
)
from backend.order_service import create_order
from backend.order_service import get_order_history, get_order_details

class RestaurantApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Taste of India")
        self.root.geometry("1150x750")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f5f5f5")

        self.cart = {}

        # Store the currently selected category
        self.selected_category = "All"
        self.food_images = []

        #  Main container for all application screens
        self.page_container = tk.Frame(
            self.root,
            bg="#f5f5f5"
        )
        self.page_container.pack(fill="both", expand=True)

        self.create_header()
        self.create_main_area()
        self.load_foods()

    def create_header(self):
        # header = tk.Frame(self.root, bg="#e85d04", height=85)
        header = tk.Frame(self.page_container, bg="#e85d04", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="TASTE OF INDIA",
            font=("Arial", 25, "bold"),
            bg="#e85d04",
            fg="white"
        ).pack(pady=22)

    def create_main_area(self):
        # main = tk.Frame(self.root, bg="#f5f5f5")
        # main = tk.Frame(self.page_container, bg="#f5f5f5")
        # main.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.home_frame = tk.Frame(
            self.page_container,
            bg="#f5f5f5"
        )
        self.home_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        # self.menu_frame = tk.Frame(main, bg="white")
        self.menu_frame = tk.Frame(self.home_frame, bg="white")
        self.menu_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 12)
        )

        # self.cart_frame = tk.Frame(main, bg="white", width=380)
        self.cart_frame = tk.Frame(self.home_frame, bg="white", width=380)
        self.cart_frame.pack(side="right", fill="y")
        self.cart_frame.pack_propagate(False)

        tk.Label(
            self.menu_frame,
            text="Our Food Menu",
            font=("Arial", 20, "bold"),
            bg="white"
        ).pack(pady=15)

        tk.Label(
            self.cart_frame,
            text="Your Cart",
            font=("Arial", 20, "bold"),
            bg="white"
        ).pack(pady=15)

        # Scrollable cart area
        self.cart_canvas = tk.Canvas(
            self.cart_frame,
            bg="white",
            highlightthickness=0
        )

        self.cart_scrollbar = tk.Scrollbar(
            self.cart_frame,
            orient="vertical",
            command=self.cart_canvas.yview
        )

        self.cart_items_frame = tk.Frame(
            self.cart_canvas,
            bg="white"
        )

        self.cart_window = self.cart_canvas.create_window(
            (0, 0),
            window=self.cart_items_frame,
            anchor="nw"
        )

        self.cart_items_frame.bind(
            "<Configure>",
            lambda event: self.cart_canvas.configure(
                scrollregion=self.cart_canvas.bbox("all")
            )
        )

        self.cart_canvas.bind(
            "<Configure>",
            lambda event: self.cart_canvas.itemconfig(
                self.cart_window,
                width=event.width
            )
        )

        self.cart_canvas.configure(
            yscrollcommand=self.cart_scrollbar.set
        )

        self.cart_scrollbar.pack(side="right", fill="y")
        self.cart_canvas.pack(
            fill="both",
            expand=True,
            padx=8
        )

        # Cart total
        self.total_label = tk.Label(
            self.cart_frame,
            text="Total: ₹0",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#e85d04"
        )
        self.total_label.pack(pady=12)

        # Clear cart button
        tk.Button(
            self.cart_frame,
            text="Clear Cart",
            font=("Arial", 11, "bold"),
            bg="#777777",
            fg="white",
            command=self.clear_cart
        ).pack(fill="x", padx=15, pady=5)

        # Checkout button
        tk.Button(
            self.cart_frame,
            text="Checkout",
            font=("Arial", 13, "bold"),
            bg="#198754",
            fg="white",
            command=self.checkout
        ).pack(fill="x", padx=15, pady=(5, 15))


        tk.Button(
            self.cart_frame,
            text="View Order History",
            font=("Arial", 11, "bold"),
            bg="#343a40",
            fg="white",
            command=self.view_order_history 
        ).pack(fill="x", padx=15, pady=5)

        tk.Button(
            self.cart_frame,
            text="Admin Dashboard",
            font=("Arial", 11, "bold"),
            bg="#343a40",
            fg="white",
            # command=lambda: open_admin_dashboard(self.root)
            command=self.show_admin_dashboard
        ).pack(fill="x", padx=15, pady=5)


        # Food search bar
        self.search_entry = tk.Entry(
            self.menu_frame,
            font=("Arial", 13),
            width=35
        )
        self.search_entry.pack(pady=10)

        self.search_entry.bind("<KeyRelease>", self.search_menu)

        # Category filter buttons
        self.category_frame = tk.Frame(
            self.menu_frame,
            bg="white"
        )
        self.category_frame.pack(pady=5)

        categories = [
            "All",
            "Main Course",
            "Bread",
            "Biryani",
            "South Indian"
        ]

        for category in categories:
            tk.Button(
                self.category_frame,
                text=category,
                command=lambda c=category: self.filter_category(c)
            ).pack(side="left", padx=3)


      
        # Scrollable food menu
        
        # Create Canvas
        self.food_canvas = tk.Canvas(
            self.menu_frame,
            bg="white",
            highlightthickness=0
        )

        # Create vertical scrollbar
        self.food_scrollbar = tk.Scrollbar(
            self.menu_frame,
            orient="vertical",
            command=self.food_canvas.yview
        )

        # Create frame inside Canvas
        self.food_list_frame = tk.Frame(
            self.food_canvas,
            bg="white"
        )
        
        # Place food frame inside Canvas
        self.food_window = self.food_canvas.create_window(
            (0, 0),
            window=self.food_list_frame,
            anchor="nw"
        )

        # Update scroll area when food cards change
        self.food_list_frame.bind(
            "<Configure>",
            lambda event: self.food_canvas.configure(
                scrollregion=self.food_canvas.bbox("all")
           )
        )

        # Make inner frame width match Canvas width
        self.food_canvas.bind(
            "<Configure>",
            lambda event: self.food_canvas.itemconfig(
                self.food_window,
                width=event.width
            )
        )

        # Connect scrollbar to canvas
        self.food_canvas.configure(
            yscrollcommand=self.food_scrollbar.set
        )

        # Display scrollbar and Canvas
        self.food_scrollbar.pack(side="right", fill="y")
        self.food_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        #  Enable mouse-wheel scrolling on food menu
        self.food_canvas.bind_all(
            "<MouseWheel>",
            lambda event: self.food_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )
        )

    def show_admin_dashboard(self):

        self.home_frame.pack_forget()

        self.admin_dashboard = AdminDashboard(
            self.page_container,
            self.show_home
        )

    def show_home(self):

        if hasattr(self, "admin_dashboard"):
            self.admin_dashboard.window.destroy()

        self.home_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )    




    
    def load_foods(self):
        foods = get_all_foods()
        self.display_foods(foods)


    
    def search_menu(self, event=None):
        search_text = self.search_entry.get().strip()

        if self.selected_category == "All":
            foods = get_all_foods()
        else:
            foods = get_foods_by_category(self.selected_category)

        if search_text:
            foods = [
                food for food in foods
               if search_text.lower() in food["name"].lower()
            ]

        self.display_foods(foods)


    def filter_category(self, category):
        self.selected_category = category

        self.search_menu()


    def display_foods(self, foods):

        # Clear previous food cards
        for widget in self.food_list_frame.winfo_children():
            widget.destroy()

        #  Clear preivous image references
        self.food_images.clear()

        if not foods:
            tk.Label(
                self.food_list_frame,
                text="No food items found.",
                font=("Arial", 13),
                bg="white",
                fg="red"
            ).pack(pady=20)

            return

        for food in foods:
            food_id = food["id"]
            name = food["name"]
            price = food["price"]
            category = food["category"]
            preparation_time = food["preparation_time"]

            description = food["description"] or "Delicious food prepared fresh for you."

            card = tk.Frame(
                self.food_list_frame,
                bg="#ffffff",
                padx=18,
                pady=15,
                highlightbackground="#e5e5e5",
                highlightthickness=1
            )
            card.pack(fill="x", padx=15, pady=8)

            # Food descriptions
            # food_descriptions = {
            #     "Paneer Butter Masala": "Creamy tomato gravy with soft paneer.",
            #     "Garlic Naan": "Soft Indian bread topped with garlic and butter.",
            #     "Chicken Biryani": "Aromatic basmati rice cooked with spiced chicken.",
            #     "Masala Dosa": "Crispy dosa filled with delicious potato masala."
            # }

            # # Food image filenames
            # image_files = {
            #     "Paneer Butter Masala": "paneer.jpg",
            #     "Garlic Naan": "garlic_naan.jpg",
            #     "Chicken Biryani": "chicken_biryani.jpg",
            #     "Masala Dosa": "masala_dosa.jpg"
            # }

            # # Find the image for this food
            # image_filename = image_files.get(name)

            # if image_filename:
            #     image_path = (
            #         Path(__file__).resolve().parent.parent
            #         / "assets"
            #         / "images"
            #         / image_filename
            #     )

            #     if image_path.exists():
            #         food_image = Image.open(image_path)
            #         food_image = food_image.resize((120, 100))

            #         photo = ImageTk.PhotoImage(food_image)
            #         self.food_images.append(photo)

            #         tk.Label(
            #             card,
            #             image=photo,
            #             bg="#fff3e0"
            #         ).pack(side="left", padx=(0, 12))


            # Get image path from database
            saved_image_path = food["image_path"]

            # Project folder
            base_dir = Path(__file__).resolve().parent.parent

            # Use uploaded image if available
            if saved_image_path:
                image_path = base_dir / saved_image_path

            else:
                # Fallback for older food items
                image_files = {
                    "Paneer Butter Masala": "paneer.jpg",
                    "Garlic Naan": "garlic_naan.jpg",
                    "Chicken Biryani": "chicken_biryani.jpg",
                    "Masala Dosa": "masala_dosa.jpg"
                }

                image_filename = image_files.get(name)

                if image_filename:
                    image_path = base_dir / "assets" / "images" / image_filename
                else:
                    image_path = None

            # Display image if it exists
            if image_path and image_path.exists():

                food_image = Image.open(image_path).convert("RGB")
                food_image = food_image.resize((120, 100))

                photo = ImageTk.PhotoImage(food_image)
                self.food_images.append(photo)

                tk.Label(
                    card,
                    image=photo,
                    bg="#fff3e0"
                ).pack(side="left", padx=(0, 12))

            # Frame for food details
            details_frame = tk.Frame(
                card,
                bg="#fff3e0"
            )
            details_frame.pack(side="left", fill="x", expand=True)

            #  Frame for action buttons
            action_frame = tk.Frame(
                card,
                bg="#fff3e0"
            )
            action_frame.pack(side="right")
            

            # Food name
            tk.Label(
                details_frame,
                text=name,
                font=("Arial", 13, "bold"),
                bg="#fff3e0"
            ).pack(anchor="w", pady=3)

            # # Food Description
            # description = food_descriptions.get(
            #     name,
            #     "Delicious food prepared fresh for you."
            # )

            tk.Label(
                details_frame,
                text=description,
                font=("Arial", 9),
                bg="#ffffff",
                fg="#666666",
                wraplength=250,
                justify="left"

            ).pack(anchor="w", pady=3)
            

            # Food category
            tk.Label(
                details_frame,
                text=f"Category: {category}",
                font=("Arial", 10),
                bg="#fff3e0",
                fg="gray"
            ).pack(anchor="w", pady=3)

            # Preparation time
            tk.Label(
                details_frame,
                text=f"{preparation_time} min",
                font=("Arial", 10),
                bg="#fff3e0"
            ).pack(anchor="w", pady=3)

            # Food price
            tk.Label(
                details_frame,
                text=f"₹{price:.0f}",
                font=("Arial", 16, "bold"),
                bg="#ffffff",
                fg="#e85d04"
            ).pack(anchor="w", pady=5)

            # Create Add to Cart button
            add_button = tk.Button(
                action_frame,
                text="Add to Cart",
                bg="#66cd00",
                fg="white",
                activebackground="#e85d04",
                activeforeground="white",
                font=("Arial", 11, "bold"),
                relief="flat",
                cursor="hand2",
                padx=16,
                pady=10,
                command=lambda fid=food_id: self.add_to_cart(fid)
            )

            # Change colour when mouse enters
            add_button.bind(
                "<Enter>",
                lambda event, btn=add_button: btn.config(bg="#458b00")
            )

            # Restore colour when mouse leaves
            add_button.bind(
                "<Leave>",
                lambda event, btn=add_button: btn.config(bg="#66cd00")
            )

            add_button.pack()


    def add_to_cart(self, food_id):
        foods = get_all_foods()

        for food in foods:
            if food["id"] == food_id:

                if food_id in self.cart:
                    self.cart[food_id]["quantity"] += 1
                else:
                    self.cart[food_id] = {
                        "name": food["name"],
                        "price": food["price"],
                        "quantity": 1
                    }

                break

        self.update_cart()

    def increase_quantity(self, food_id):
        if food_id in self.cart:
            self.cart[food_id]["quantity"] += 1
            self.update_cart()

    def decrease_quantity(self, food_id):
        if food_id in self.cart:
            self.cart[food_id]["quantity"] -= 1

            if self.cart[food_id]["quantity"] <= 0:
                del self.cart[food_id]

            self.update_cart()

    def remove_item(self, food_id):
        if food_id in self.cart:
            del self.cart[food_id]
            self.update_cart()

    def clear_cart(self):
        if not self.cart:
            messagebox.showinfo("Cart", "Your cart is already empty.")
            return

        confirm = messagebox.askyesno(
            "Clear Cart",
            "Are you sure you want to remove all items?"
        )

        if confirm:
            self.cart.clear()
            self.update_cart()

    def update_cart(self):
        # Remove previous cart rows
        for widget in self.cart_items_frame.winfo_children():
            widget.destroy()

        total = 0

        if not self.cart:
            tk.Label(
                self.cart_items_frame,
                text="Your cart is empty.",
                font=("Arial", 12),
                bg="white",
                fg="gray"
            ).pack(pady=20)

        for food_id, item in self.cart.items():

            subtotal = item["price"] * item["quantity"]
            total += subtotal

            row = tk.Frame(
                self.cart_items_frame,
                bg="#fff3e0",
                padx=8,
                pady=10
            )
            row.pack(fill="x", padx=5, pady=5)

            tk.Label(
                row,
                text=item["name"],
                font=("Arial", 10, "bold"),
                bg="#fff3e0",
                wraplength=125,
                justify="left"
            ).pack(anchor="w", pady=3)

            controls = tk.Frame(row, bg="#fff3e0")
            controls.pack(side="right")

            tk.Button(
                controls,
                text="-",
                width=2,
                command=lambda fid=food_id: self.decrease_quantity(fid)
            ).pack(side="left", padx=2)

            tk.Label(
                controls,
                text=str(item["quantity"]),
                font=("Arial", 11, "bold"),
                bg="#fff3e0"
            ).pack(side="left", padx=3)

            tk.Button(
                controls,
                text="+",
                width=2,
                command=lambda fid=food_id: self.increase_quantity(fid)
            ).pack(side="left", padx=2)

            tk.Label(
                controls,
                text=f"₹{subtotal:.0f}",
                font=("Arial", 10, "bold"),
                bg="#fff3e0"
            ).pack(anchor="w", pady=3)

            tk.Button(
                controls,
                text="X",
                fg="white",
                bg="#dc3545",
                command=lambda fid=food_id: self.remove_item(fid)
            ).pack(side="left", padx=2)

        self.total_label.config(text=f"Total: ₹{total:.0f}")


    def checkout(self):

        if not self.cart:
            messagebox.showwarning(
                "Empty Cart",
                "Please add food items before checkout."
            )
            return

        # Open customer details window
        checkout_window = tk.Toplevel(self.root)
        checkout_window.title("Customer Details")
        checkout_window.geometry("400x300")
        checkout_window.configure(bg="white")
        checkout_window.resizable(False, False)

        tk.Label(
            checkout_window,
            text="Complete Your Order",
            font=("Arial", 18, "bold"),
            bg="white"
        ).pack(pady=20)

        tk.Label(
            checkout_window,
            text="Customer Name",
            bg="white",
            font=("Arial", 11)
        ).pack()

        name_entry = tk.Entry(
            checkout_window,
            font=("Arial", 12),
            width=30
        )
        name_entry.pack(pady=8)

        tk.Label(
            checkout_window,
            text="Phone Number (10 digits)",
            bg="white",
            font=("Arial", 11)
        ).pack()

        phone_entry = tk.Entry(
            checkout_window,
            font=("Arial", 12),
            width=30
        )
        phone_entry.pack(pady=8)

        def place_order():

            customer_name = name_entry.get()
            phone = phone_entry.get()

            try:
                order_id, total = create_order(
                    customer_name,
                    phone,
                    self.cart
                )

                receipt_path = generate_receipt(
                    order_id,
                    customer_name,
                    phone,
                    self.cart,
                    total
                )

                receipt_message = (
                    f"Order ID: #{order_id}\n\n"
                    f"Customer: {customer_name}\n"
                    f"Phone: {phone}\n\n"
                    f"Total Amount: ₹{total:.2f}\n\n"
                    f"PDF Receipt: {receipt_path}\n\n"
                    "Your order has been saved successfully!"
                )

                self.cart.clear()
                self.update_cart()

                checkout_window.destroy()

                messagebox.showinfo(
                    "Order Confirmed",
                    receipt_message
                )

            except ValueError as error:
                messagebox.showerror(
                    "Invalid Order",
                    str(error)
                )

            except Exception as error:
                messagebox.showerror(
                    "Order Error",
                    f"Could not save order:\n{error}"
                )

        tk.Button(
            checkout_window,
            text="Place Order",
            font=("Arial", 12, "bold"),
            bg="#198754",
            fg="white",
            command=place_order
        ).pack(pady=20)


    def view_order_history(self):
        
        history_window = tk.Toplevel(self.root)
        history_window.title("Order History")
        history_window.geometry("750x600")
        history_window.configure(bg="white")

        tk.Label(
            history_window,
            text="CUSTOMER ORDER HISTORY",
            font=("Arial", 20, "bold"),
            bg="white"
        ).pack(pady=15)

        text_area = tk.Text(
            history_window,
            font=("Consolas", 11),
            wrap="word",
            padx=15,
            pady=10
        )

        scrollbar = tk.Scrollbar(
            history_window,
            command=text_area.yview
        )

        
        text_area.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )
        
        orders = get_order_history()

        if not orders:
            text_area.insert(
                tk.END,
                "No previous orders found."
            )

        for order in orders:

            order_id = order["id"]

            text_area.insert(
                tk.END,
                f"\nORDER # {order_id}\n"
            )

            text_area.insert(
                tk.END,
                "-" * 45 + "\n"
            )

            text_area.insert(
                tk.END,
                f"Customer: {order['name']}\n"
            )

            text_area.insert(
                tk.END,
                f"Phone: {order['phone']}\n"
            )

            text_area.insert(
                tk.END,
                f"Total: ₹{order['total_amount']:.2f}\n"
            )

            text_area.insert(
                tk.END,
                f"Status: {order['order_status']}\n"
            )

            text_area.insert(
                tk.END,
                f"Date: {order['created_at']}\n\n"
            )

            text_area.insert(
                tk.END,
                "ORDER ITEMS:\n"
            )

            items = get_order_details(order_id)

            for item in items:

                text_area.insert(
                    tk.END,
                    f" {item['name']} x {item['quantity']}"
                    f" = ₹{item['subtotal']:.2f}\n"
                )

            text_area.insert(tk.END, "\n" + "=" * 45 + "\n")

        text_area.config(state="disabled")




def start_app():
    root = tk.Tk()
    app = RestaurantApp(root)
    root.mainloop()


if __name__ == "__main__":
    start_app()


