import sqlite3, time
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
    timestamp: int
    cust_id: int
    notes: str 
    items: list[int]


connection = sqlite3.connect("db.sqlite")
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
        raise HTTPException(status_code=404, detail=f"Customer {cust_id} not found")

    connection.commit()

    return {"message": f"Customer {cust_id} deleted successfully"}


@app.put("/customers/{cust_id}")
async def update_customer(cust_id: int, customer: Customer):
    if cust_id != customer.cust_id:
        raise HTTPException(status_code=400, detail=f"Customer IDs do not match")
    cursor.execute('UPDATE customers SET id=?, name=?, phone=? WHERE id=?;', 
            (customer.cust_id, customer.name, customer.phone, cust_id))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail=f"Customer {cust_id} not found")
    connection.commit()
    
    return customer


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


@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    cursor.execute('DELETE FROM items WHERE id=?;', (item_id,))

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")

    connection.commit()

    return {"message": f"Item {item_id} deleted successfully"}


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id != item.item_id:
        raise HTTPException(status_code=400, detail=f"Item IDs do not match")
    cursor.execute('UPDATE items SET id=?, name=?, price=? WHERE id=?;', 
            (item.item_id, item.name, item.price, item_id))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    connection.commit()
    
    return item


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    cursor.execute('SELECT id, timestamp, cust_id, notes FROM orders WHERE id=?;', (order_id,))
    order = cursor.fetchone()

    if order == None:
        raise HTTPException(status_code=404, detail="Order ID not found")

    
    order = Order(
        order_id=order[0],
        timestamp=order[1],
        cust_id=order[2],
        notes=order[3],
        items=[]
        )

    cursor.execute('SELECT item_id FROM item_list WHERE order_id=?', (order_id,))
    rows = cursor.fetchall()
    print(rows)
    for row in rows:
        order.items.append(row[0])

    return order


@app.post("/orders")
async def post_order(order: Order):

    for item_id in order.items:
        cursor.execute('SELECT id FROM items WHERE id=?;', (item_id,))
        if cursor.fetchone() == None:
            raise HTTPException(status_code=404, detail="Item ID not found")

    order.timestamp = int(time.time())

    cursor.execute('SELECT id FROM customers WHERE id=?;', (order.cust_id,))
    if cursor.fetchone() == None:
        raise HTTPException(status_code=404, detail="Customer ID not found")

    if order.items == []:
        raise HTTPException(status_code=400, detail="Order needs to have at least one item")

    cursor.execute('INSERT INTO orders (timestamp, cust_id, notes) VALUES (?, ?, ?);',
                   (order.timestamp, order.cust_id, order.notes))

    order.order_id = cursor.lastrowid

    for item_id in order.items:
        cursor.execute('INSERT INTO item_list (order_id, item_id) VALUES (?, ?);',
                       (order.order_id, item_id))

    connection.commit()

    return order


@app.delete("/orders/{order_id}")
async def delete_order(order_id: int):
    cursor.execute('DELETE FROM item_list WHERE order_id=?;', (order_id,))
    cursor.execute('DELETE FROM orders WHERE id=?;', (order_id,))

    if cursor.rowcount == 0:
        connection.rollback()
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

    connection.commit()

    return {"message": f"Order {order_id} deleted successfully"}


@app.put("/orders/{order_id}")
async def update_order(order_id: int, order: Order):
    if order_id != order.order_id:
        raise HTTPException(status_code=400, detail="Order IDs do not match")

    cursor.execute('SELECT timestamp FROM orders WHERE id=?;', (order_id,))
    row = cursor.fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")

    order.timestamp = row[0]

    for item_id in order.items:
        cursor.execute('SELECT id FROM items WHERE id=?;', (item_id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Item ID not found")

    cursor.execute('SELECT id FROM customers WHERE id=?;', (order.cust_id,))
    if cursor.fetchone() is None:
        raise HTTPException(status_code=404, detail="Customer ID not found")

    if order.items == []:
        raise HTTPException(status_code=400, detail="Order needs to have at least one item")

    cursor.execute('UPDATE orders SET cust_id=?, notes=? WHERE id=?;',
                   (order.cust_id, order.notes, order_id))

    cursor.execute('DELETE FROM item_list WHERE order_id=?;', (order_id,))

    for item_id in order.items:
        cursor.execute('INSERT INTO item_list (order_id, item_id) VALUES (?, ?);',
                       (order_id, item_id))

    connection.commit()

    return order