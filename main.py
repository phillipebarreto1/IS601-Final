import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


class Customer(BaseModel):
    cust_id: int
    name: str
    phone: str


class Item(BaseModel):
    item_id: int
    name: str
    price: float


class Order(BaseModel):
    order_id: int
    timestamp: str
    cust_id: int
    notes: str | None
    items: list[Item]


connection = sqlite3.connect("dosa.db")
cursor = connection.cursor()

app = FastAPI()


@app.get("/customers/{cust_id}")
async def get_customer(cust_id: int):
    cursor.execute('SELECT id, name, phone FROM customers WHERE id=?;', (cust_id,))
    customer = cursor.fetchone()

    if customer is not None:
        return Customer(cust_id=customer[0], name=customer[1], phone=customer[2])

    raise HTTPException(status_code=404, detail="Customer ID not found")


@app.post("/customers")
async def post_customer(customer: Customer):
    cursor.execute('INSERT INTO customers (name, phone) VALUES (?, ?);',
                   (customer.name, customer.phone))

    customer.cust_id = cursor.lastrowid
    connection.commit()

    return customer


@app.delete("/customers/{cust_id}")
async def delete_customer(cust_id: int):
    cursor.execute('DELETE FROM customers WHERE id=?;', (cust_id,))

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Customer ID not found")

    connection.commit()

    return {"message": "Customer deleted successfully"}


@app.get("/items/{item_id}")
async def get_item(item_id: int):
    cursor.execute('SELECT id, name, price FROM items WHERE id=?;', (item_id,))
    item = cursor.fetchone()

    if item is not None:
        return Item(item_id=item[0], name=item[1], price=item[2])

    raise HTTPException(status_code=404, detail="Item ID not found")


@app.post("/items")
async def post_item(item: Item):
    cursor.execute('INSERT INTO items (name, price) VALUES (?, ?);',
                   (item.name, item.price))

    item.item_id = cursor.lastrowid
    connection.commit()

    return item


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    cursor.execute('SELECT id, timestamp, cust_id, notes FROM orders WHERE id=?;', (order_id,))
    order = cursor.fetchone()

    if order is not None:
        cursor.execute('''
            SELECT items.id, items.name, items.price
            FROM items
            JOIN item_list ON items.id = item_list.item_id
            WHERE item_list.order_id=?;
        ''', (order_id,))

        items = []

        for item in cursor.fetchall():
            items.append(Item(item_id=item[0], name=item[1], price=item[2]))

        return Order(
            order_id=order[0],
            timestamp=order[1],
            cust_id=order[2],
            notes=order[3],
            items=items
        )

    raise HTTPException(status_code=404, detail="Order ID not found")


@app.post("/orders")
async def post_order(order: Order):
    cursor.execute('INSERT INTO orders (timestamp, cust_id, notes) VALUES (?, ?, ?);',
                   (order.timestamp, order.cust_id, order.notes))

    order.order_id = cursor.lastrowid

    for item in order.items:
        cursor.execute('INSERT INTO item_list (order_id, item_id) VALUES (?, ?);',
                       (order.order_id, item.item_id))

    connection.commit()

    return order