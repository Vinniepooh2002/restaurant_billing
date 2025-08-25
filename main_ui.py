import tkinter as tk
from tkinter import messagebox, ttk
from utils.db_utils import create_tables, get_menu, insert_menu_items
from utils.calculator import calculate_subtotal, calculate_gst, calculate_discount, calculate_total
import os
import csv
import json
import sqlite3
from datetime import datetime

DB_PATH = "db/restaurant.db"

def load_menu_from_csv():
    if not os.path.exists('db/restaurant.db'):
        create_tables()
    with open('data/menu.csv', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        items = [(row['item_name'], row['category'], float(row['price']), float(row['gst'])) for row in reader]
        insert_menu_items(items)

def save_order_to_db(order_data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        INSERT INTO orders (order_type, payment_method, subtotal, gst, discount, total, order_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        order_data['order_type'],
        order_data['payment_method'],
        order_data['subtotal'],
        order_data['gst'],
        order_data['discount'],
        order_data['total'],
        order_data['order_date']
    ))

    order_id = c.lastrowid

    for item in order_data['items']:
        c.execute("""
            INSERT INTO order_items (order_id, item_name, quantity, price, gst)
            VALUES (?, ?, ?, ?, ?)
        """, (
            order_id,
            item['item_name'],
            item['quantity'],
            item['price'],
            item['gst']
        ))

    conn.commit()
    conn.close()

    return order_id

def export_bill_to_json(order_data, order_id):
    bill_path = f"data/sample_bill.json"
    with open(bill_path, "w") as f:
        json.dump(order_data, f, indent=4)
    print(f"✅ Bill saved to {bill_path}")

def start_app():
    # Setup DB
    create_tables()
    if len(get_menu()) == 0:
        load_menu_from_csv()

    menu_items = get_menu()

    root = tk.Tk()
    root.title("Restaurant Billing System")
    root.geometry("500x600")

    quantity_vars = {}

    tk.Label(root, text="Select Items", font=("Arial", 14)).pack(pady=10)

    for item in menu_items:
        frame = tk.Frame(root)
        frame.pack(anchor="w", padx=20)
        tk.Label(frame, text=f"{item[1]} (₹{item[3]})", width=30, anchor="w").pack(side="left")
        var = tk.IntVar()
        quantity_vars[item[0]] = var
        ttk.Spinbox(frame, from_=0, to=10, textvariable=var, width=5).pack(side="left")

    # Order type
    order_type = tk.StringVar(value="Dine-in")
    tk.Label(root, text="Order Type:").pack()
    ttk.Combobox(root, textvariable=order_type, values=["Dine-in", "Takeaway"]).pack()

    # Payment method
    payment_method = tk.StringVar(value="Cash")
    tk.Label(root, text="Payment Method:").pack()
    ttk.Combobox(root, textvariable=payment_method, values=["Cash", "UPI", "Card"]).pack()

    # Discount
    tk.Label(root, text="Discount (%)").pack()
    discount_var = tk.IntVar()
    ttk.Entry(root, textvariable=discount_var).pack()

    # Place order
    def place_order():
        items = []
        for item in menu_items:
            item_id, name, _, price, gst = item
            qty = quantity_vars[item_id].get()
            if qty > 0:
                items.append({
                    "item_name": name,
                    "quantity": qty,
                    "price": price,
                    "gst": gst
                })

        if not items:
            messagebox.showwarning("Empty Order", "Please select at least one item.")
            return

        subtotal = calculate_subtotal(items)
        gst_total = calculate_gst(subtotal, 5)  # simplified
        discount = calculate_discount(subtotal, discount_var.get())
        total = calculate_total(subtotal, gst_total, discount)

        order_data = {
            "items": items,
            "order_type": order_type.get(),
            "payment_method": payment_method.get(),
            "subtotal": subtotal,
            "gst": gst_total,
            "discount": discount,
            "total": total,
            "order_date": datetime.now().strftime("%Y-%m-%d")
        }

        order_id = save_order_to_db(order_data)
        export_bill_to_json(order_data, order_id)

        messagebox.showinfo("Order Placed", f"Order #{order_id} placed!\nTotal: ₹{total:.2f}")

    tk.Button(root, text="Place Order", command=place_order, bg="green", fg="white", font=("Arial", 12)).pack(pady=20)

    root.mainloop()
