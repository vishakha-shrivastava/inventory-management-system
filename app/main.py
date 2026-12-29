
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.database import engine, get_db, Base
from app.models import Category, Product, StockMovement
from app.schemas import (
    CategoryCreate,
    ProductCreate,
    ProductUpdate,
    StockChange
)


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Inventory Management System")


# -------- CATEGORY APIs --------

@app.post("/categories")
def add_category(data: CategoryCreate, db: Session = Depends(get_db)):
    """Add a new category."""

    category = Category(name=data.name)
    db.add(category)

    try:
        db.commit()
        db.refresh(category)
    except Exception:
        db.rollback()
        raise HTTPException(400, "Category already exists")

    return category


@app.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    """Show all categories."""

    return db.query(Category).all()


@app.put("/categories/{category_id}")
def update_category(
    category_id: int,
    data: CategoryCreate,
    db: Session = Depends(get_db)
):
    """Update category name."""

    category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(404, "Category not found")

    category.name = data.name

    try:
        db.commit()
        db.refresh(category)
    except Exception:
        db.rollback()
        raise HTTPException(400, "Category already exists")

    return category


@app.delete("/categories/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    """Delete a category without products."""

    category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(404, "Category not found")

    products = db.query(Product).filter(
        Product.category_id == category_id
    ).first()

    if products:
        raise HTTPException(400, "Category has products")

    db.delete(category)
    db.commit()

    return {"message": "Category deleted successfully"}


# -------- PRODUCT APIs --------

@app.post("/products")
def add_product(data: ProductCreate, db: Session = Depends(get_db)):
    """Add a new product."""

    category = db.query(Category).filter(
        Category.id == data.category_id
    ).first()

    if not category:
        raise HTTPException(404, "Category not found")

    product = Product(**data.model_dump())
    db.add(product)

    try:
        db.flush()

        if product.quantity > 0:
            movement = StockMovement(
                product_id=product.id,
                movement_type="OPENING",
                quantity=product.quantity,
                before_quantity=0,
                after_quantity=product.quantity,
                note="Initial stock"
            )
            db.add(movement)

        db.commit()
        db.refresh(product)

    except Exception:
        db.rollback()
        raise HTTPException(400, "Product could not be added")

    return product


@app.get("/products")
def get_products(
    search: str = None,
    category_id: int = None,
    min_price: float = Query(default=None, ge=0),
    max_price: float = Query(default=None, ge=0),
    low_stock_only: bool = False,
    sort_by: str = "id",
    sort_order: str = "asc",
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search, filter, sort and paginate products."""

    query = db.query(Product)

    # Search by name and Stock keeping Unit(sku)
    if search:
        query = query.filter(
            or_(
                Product.name.ilike("%" + search + "%"),
                Product.sku.ilike("%" + search + "%")
            )
        )

    # Filter by category
    if category_id is not None:
        query = query.filter(
            Product.category_id == category_id
        )

    # Filter by price
    if min_price is not None:
        query = query.filter(
            Product.unit_price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Product.unit_price <= max_price
        )

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(400, "Minimum price cannot exceed maximum price")

    # Filter low stock products
    if low_stock_only:
        query = query.filter(
            Product.quantity <= Product.min_stock_level
        )

    # Sorting
    if sort_by == "name":
        column = Product.name
    elif sort_by == "quantity":
        column = Product.quantity
    elif sort_by == "unit_price":
        column = Product.unit_price
    elif sort_by == "id":
        column = Product.id
    else:
        raise HTTPException(400, "Invalid sorting field")

    if sort_order == "asc":
        query = query.order_by(column.asc())
    elif sort_order == "desc":
        query = query.order_by(column.desc())
    else:
        raise HTTPException(400, "Sort order must be asc or desc")

    # Pagination
    return query.offset(skip).limit(limit).all()


@app.get("/products/low-stock")
def low_stock(db: Session = Depends(get_db)):
    """Show products at or below minimum stock level."""

    return db.query(Product).filter(
        Product.quantity <= Product.min_stock_level
    ).all()


@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get details of one product."""

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(404, "Product not found")

    return product


@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db)
):
    """Update product details."""

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(404, "Product not found")

    update_data = data.model_dump(exclude_unset=True)

    if "category_id" in update_data:
        category = db.query(Category).filter(
            Category.id == update_data["category_id"]
        ).first()

        if not category:
            raise HTTPException(404, "Category not found")

    for key, value in update_data.items():
        setattr(product, key, value)

    try:
        db.commit()
        db.refresh(product)
    except Exception:
        db.rollback()
        raise HTTPException(400, "Product update failed")

    return product


@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """Delete a product without movement history."""

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(404, "Product not found")

    history = db.query(StockMovement).filter(
        StockMovement.product_id == product_id
    ).first()

    if history:
        raise HTTPException(400, "Product has movement history")

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}


# -------- STOCK IN --------

@app.post("/stock/in")
def stock_in(data: StockChange, db: Session = Depends(get_db)):
    """Record stock received."""

    product = db.query(Product).filter(
        Product.id == data.product_id
    ).with_for_update().first()

    if not product:
        raise HTTPException(404, "Product not found")

    old_quantity = product.quantity
    product.quantity += data.quantity

    movement = StockMovement(
        product_id=product.id,
        movement_type="IN",
        quantity=data.quantity,
        before_quantity=old_quantity,
        after_quantity=product.quantity,
        note=data.note
    )

    db.add(movement)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(400, "Stock operation failed")

    return {
        "message": "Stock received successfully",
        "available_quantity": product.quantity
    }


# -------- STOCK OUT --------

@app.post("/stock/out")
def stock_out(data: StockChange, db: Session = Depends(get_db)):
    """Record stock issued."""

    product = db.query(Product).filter(
        Product.id == data.product_id
    ).with_for_update().first()

    if not product:
        raise HTTPException(404, "Product not found")

    if product.quantity < data.quantity:
        raise HTTPException(400, "Insufficient stock")

    old_quantity = product.quantity
    product.quantity -= data.quantity

    movement = StockMovement(
        product_id=product.id,
        movement_type="OUT",
        quantity=data.quantity,
        before_quantity=old_quantity,
        after_quantity=product.quantity,
        note=data.note
    )

    db.add(movement)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(400, "Stock operation failed")

    return {
        "message": "Stock issued successfully",
        "available_quantity": product.quantity
    }


# -------- MOVEMENT HISTORY --------

@app.get("/products/{product_id}/movements")
def movement_history(
    product_id: int,
    db: Session = Depends(get_db)
):
    """Show all stock movements of a product."""

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(404, "Product not found")

    return db.query(StockMovement).filter(
        StockMovement.product_id == product_id
    ).order_by(StockMovement.id.desc()).all()


# -------- INVENTORY REPORTS --------

@app.get("/reports/summary")
def inventory_summary(db: Session = Depends(get_db)):

    total_products = db.query(Product).count()

    products = db.query(Product).all()

    total_quantity = 0
    total_value = 0

    for product in products:
        total_quantity += product.quantity
        total_value += product.quantity * product.unit_price

    return {
        "total_products": total_products,
        "total_quantity": total_quantity,
        "total_inventory_value": total_value
    }


@app.get("/reports/by-category")
def category_report(db: Session = Depends(get_db)):
    """Show inventory details category-wise."""

    categories = db.query(Category).all()
    report = []

    for category in categories:
        products = db.query(Product).filter(
            Product.category_id == category.id
        ).all()

        quantity = 0
        value = 0

        for product in products:
            quantity += product.quantity
            value += product.quantity * product.unit_price

        report.append({
            "category": category.name,
            "total_products": len(products),
            "total_quantity": quantity,
            "inventory_value": value
        })

    return report


@app.get("/reports/by-product")
def product_report(db: Session = Depends(get_db)):
    """Show inventory details product-wise."""

    products = db.query(Product).all()
    report = []

    for product in products:
        report.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": product.quantity,
            "unit_price": product.unit_price,
            "total_value": product.quantity * product.unit_price
        })

    return report