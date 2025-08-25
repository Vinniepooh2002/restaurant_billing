import csv
from utils.db_utils import create_connection, create_tables

def load_menu_from_csv(conn, csv_file):
    cursor = conn.cursor()
    with open(csv_file, 'r') as f:
        dr = csv.DictReader(f)
        for row in dr:
            cursor.execute(
                "INSERT INTO menu (item_name, category, price, gst) VALUES (?, ?, ?, ?)",
                (row['item_name'], row['category'], float(row['price']), float(row['gst']))
            )
    conn.commit()

if __name__ == "__main__":
    conn = create_connection("db/restaurant.db")
    create_tables(conn)  # corrected function name here

    # RUN THIS ONLY ONCE to populate menu
    # Then comment it to avoid duplicate entries
    load_menu_from_csv(conn, "data/menu.csv")

    print("✅ Database setup and menu imported.")
