Inventory and Stock Management System

About the project

The Inventory & Stock Management System is a backend project developed using Python and FastAPI. It is designed to make inventory management easier for small businesses.

The application helps manage products and categories, maintain stock records, track stock received and issued, and generate inventory reports. It uses PostgreSQL to store the data.

Technologies Used

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Uvicorn
- python-dotenv

Project Features

1. Category Management
- Add new categories.
- View all available categories.
- Update category names.
- Delete categories if no products are assigned to them.

2. Product Management
- Add new products with their details.
- View all products.
- View details of a particular product.
- Update product information.
- Delete products if they have no stock movement history.

3. Product Search and Filtering
- Search products by name or SKU(Stock keeping Unit)
- Filter products by category.
- Filter products by price range.
- Find products with low stock.
- Sort products by name, quantity, price, or ID.
- Use pagination to display products in smaller groups.

4. Stock Management
- Add received stock using Stock IN.
- Record issued stock using Stock OUT.
- Automatically update product quantities.
- Prevent stock quantity from becoming negative.
- Maintain an opening stock record when a product is added with an initial quantity.

5. Stock Movement History
- Maintain records of stock IN and stock OUT.
- Store the quantity before and after each movement.
- Save movement type, quantity, note, and date.
- View the movement history of a particular product.

6. Low Stock Management

The application identifies products whose available quantity has reached or fallen below their minimum stock level.

7. Inventory Reports
- View the total number of products.
- Calculate the total available stock quantity.
- Calculate the total inventory value.
- View inventory details category-wise.
- View inventory details product-wise.
```

Database Design

The project uses PostgreSQL for storing inventory information. SQLAlchemy is used to connect the application with the database.

The database contains three main tables:

1. Categories
This table stores category information.

- id
- name

2. Products
This table stores product details and stock information.

- id
- name
- sku(Stock Keeping Unit)
- description
- category_id
- quantity
- min_stock_level
- unit_price

3. Stock Movements
This table stores the history of stock transactions.

- id
- product_id
- movement_type
- quantity
- before_quantity
- after_quantity
- note
- created_at

Relationships

- One category can have multiple products.
- One product can have multiple stock movement records.
- Each product is linked to a category.
- Each stock movement is linked to a product.

 API Endpoints

1. Category APIs

| Method | Endpoint | Purpose |
| POST | /categories | Add category |
| GET | /categories | View categories |
| PUT | /categories/{category_id} | Update category |
| DELETE | /categories/{category_id} | Delete category |

2. Product APIs

| Method | Endpoint | Purpose |
| POST | /products` | Add product |
| GET | /products | View, search and filter products |
| GET | /products/{product_id} | View one product |
| PUT | /products/{product_id} | Update product |
| DELETE | /products/{product_id} | Delete product |
| GET | /products/low-stock | View low-stock products |

3. Stock APIs

| Method | Endpoint | Purpose |
| POST | /stock/in | Add stock |
| POST | /stock/out | Issue stock |
| GET | /products/{product_id}/movements | View stock history |

3. Report APIs

| Method | Endpoint | Purpose |
| GET | /reports/summary | Overall inventory summary |
| GET | /reports/by-category | Category-wise report |
| GET | /reports/by-product | Product-wise report |

Business Logic:

1. Stock In
When a new product is received, the available stock increases.
Formula:
New stock = Current stock + received quantity
Example:
Current stock = 15

Issued quantity = 3
New stock = 12

The application checks available stock before processing a stock-out operation to prevent negative inventory.

Low Stock Calculation
A product is considered low in stock when:
Available Quantity <= Minimum Stock Level

Example:
Available quantity = 5
Minimum stock level = 10
The product is identified as a low-stock product.

Stock OUT (Issue Stock)

Stock OUT is used when products are issued, sold, or removed from the available inventory.
When a stock-out operation is performed, the system reduces the available quantity of the selected product.

Example:
Current stock = 10

Issued quantity = 4

Remaining stock = 6
Formula:

New Stock = Current Stock - Issued Quantity

Validation and Business Rules

Pydantic is used to validate the data received through API requests.

Some important rules followed in the application are:

- Category names must contain at least 2 characters.
- Product names must contain at least 2 characters.
- SKU must be unique.
- Product quantity cannot be negative.
- Minimum stock level cannot be negative.
- Unit price cannot be negative.
- Stock movement quantity must be greater than zero.
- A product must belong to an existing category.
- Stock OUT cannot be greater than the available quantity.
- A category cannot be deleted if it contains products.
- A product cannot be deleted if it has movement history.

Database rollback is used when stock operations fail so that product quantity and movement records remain consistent.

Installation and Setup

1. Create a Virtual Environment

python -m venv venv


2. Activate the Virtual Environment

.\venv\Scripts\Activate


3.  Create the Database

Create a PostgreSQL database named `inventory_db`.

CREATE DATABASE inventory_db;

 4. Configure Database Connection

Create a `.env` file in the project root directory and add:

DATABASE_URL=postgresql://username:password@localhost:5432/inventory_db

Replace the username and password with your PostgreSQL credentials.

5. Run the Application

uvicorn app.main:app --reload

The application will run at:

http://127.0.0.1:8000

API Testing

The application provides Swagger UI for testing the APIs.

Open the following URL in your browser:

http://127.0.0.1:8000/docs

Swagger UI allows users to test different API endpoints, send request data, and check the responses.


