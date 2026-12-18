# IS601-Final
# Dosa Restaurant REST API

## Overview

This project is a REST API for a dosa restaurant using Python, FastAPI, and SQLite. It supports CRUD (Create, Read, Update, Delete) operations for customers, items, and orders.

## Project Files

- `main.py` - Contains the FastAPI application and all 12 endpoints.
- `init_db.py` - Creates and populates the SQLite database.
- `example_orders.json` - Contains the initial restaurant data.
- `db.sqlite` - Stores the restaurant data.

## Database Design

The database consists of four tables:

- `customers` - Stores customer names and phone numbers.
- `items` - Stores menu items and prices.
- `orders` - Stores customer orders, timestamps, and notes.
- `item_list` - Connects orders to their associated items.

Primary and foreign keys are used to establish relationships between the tables.

## Installation and Usage

Install FastAPI:

```bash
pip install "fastapi[standard]"
```

Initialize the database:

```bash
python init_db.py
```

Start the application:

```bash
fastapi dev main.py
```

Access the API documentation at:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Customers | Items | Orders |
|---|---|---|---|
| GET | /customers/{cust_id} | /items/{item_id} | /orders/{order_id} |
| POST | /customers | /items | /orders |
| PUT | /customers/{cust_id} | /items/{item_id} | /orders/{order_id} |
| DELETE | /customers/{cust_id} | /items/{item_id} | /orders/{order_id} |

## Testing

All 12 endpoints were successfully tested using FastAPI's interactive documentation.

IDs and order timestamps are automatically generated when creating records. The original timestamp is preserved when updating an order.

The database initialization script should only be run on an empty database to avoid duplicate orders.

## Screenshots

### API Documentation

FastAPI Swagger documentation displaying all 12 CRUD endpoints.

![API Documentation](images/fastAPIdocs.png)

### Successful GET Order Request

Example of a successful GET request displaying order information and associated items.

![GET Order Request](images/successAPI.png)

### Database Structure

SQLite database displaying the customers, items, orders, and item_list tables.

![Database Structure](images/dbStructure.png)