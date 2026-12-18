import sqlite3
import json

connection = sqlite3.connect("db.sqlite")
cursor = connection.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers(
	id INTEGER PRIMARY KEY,
	name CHAR(64) NOT NULL,
	phone CHAR(10) NOT NULL
);
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS items(
	id INTEGER PRIMARY KEY,
	name CHAR(64) NOT NULL,
	price REAL NOT NULL
);
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    id INTEGER PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cust_id INT NOT NULL,
    notes TEXT,
    FOREIGN KEY(cust_id) REFERENCES customers(id)
);
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS item_list(
    order_id NOT NULL,
    item_id NOT NULL,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(item_id) REFERENCES items(id)
);
""")

with open('example_orders.json') as file_object:
    example_orders = json.load(file_object)

for order in example_orders:
    name = order['name']
    phone = order['phone']
    notes = order['notes']
    timestamp = order['timestamp']

    # make a customer if they don't exist
    cursor.execute('SELECT id FROM customers WHERE name=? AND phone=?;', (name, phone))
    cust_id = cursor.fetchone()
    if cust_id == None:
        cursor.execute('INSERT INTO customers (name, phone) VALUES (?, ?);', (name, phone))
        cust_id = cursor.lastrowid
    else:
        cust_id = cust_id[0]

    # make an order
    cursor.execute('INSERT INTO orders (timestamp, cust_id, notes) VALUES (?, ?, ?);',
                    (timestamp, cust_id, notes))
    order_id = cursor.lastrowid

    # go through all items in the order
    for item in order['items']:
        item_name = item['name']
        price = item['price']

        # make an item if it doesn't exist
        cursor.execute('SELECT id FROM items WHERE name=?;', (item_name,))
        item_id = cursor.fetchone()
        if item_id == None:
            cursor.execute('INSERT INTO items (name, price) VALUES (?, ?);', (item_name, price))
            item_id = cursor.lastrowid
        else:
            item_id = item_id[0]

        # store that item in the item_list for this order
        cursor.execute('INSERT INTO item_list (order_id, item_id) VALUES (?, ?);',
                       (order_id, item_id))

connection.commit()
connection.close()