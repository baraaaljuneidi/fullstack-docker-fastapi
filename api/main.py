import os
from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text

# read DB url from env (needed later for Docker), default = local
DB_URL = os.getenv("DB_URL", f"mssql+pymssql://sa:{os.getenv('MSSQL_SA_PASSWORD', '')}@localhost:1433/olist")
engine = create_engine(DB_URL)

app = FastAPI(title="Olist API")

def run(sql, params=None):
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        return [dict(r._mapping) for r in result]


@app.get("/health_cheek")
def health():
    return {"status": "ok"}

@app.get("/tables")
def list_tables():
    rows = run("SELECT name FROM sys.tables ORDER BY name")
    return [r["name"] for r in rows]

@app.get("/tables/{name}")
def read_table(name: str,
               page: int = Query(1, ge=1),
               size: int = Query(50, ge=1, le=500)):
    if name not in list_tables():
        raise HTTPException(404, f"Table '{name}' not found")
    offset = (page - 1) * size
    total = run(f"SELECT COUNT(*) AS n FROM dbo.[{name}]")[0]["n"]
    rows = run(f"""SELECT * FROM dbo.[{name}]
                   ORDER BY (SELECT NULL)
                   OFFSET :o ROWS FETCH NEXT :s ROWS ONLY""",
               {"o": offset, "s": size})
    return {"table": name, "page": page, "size": size, "total": total, "rows": rows}

@app.post("/orders/{orders_id}")
def orders_details(order_id:str):
    order = run("Select * from dbo.orders WHERE order_id = :id", {"id": order_id})
    items = run("""SELECT i.*, p.product_category_name
                   FROM dbo.order_items i
                            JOIN dbo.products p ON p.product_id = i.product_id
                   WHERE i.order_id = :id""", {"id": order_id})
    return {"order": order[0], "items": items}


def paginate(page, size):
    return {"o": (page - 1) * size, "s": size}

# ---------- ORDERS ----------
@app.get("/orders")
def list_orders(status: str | None = None, state: str | None = None,
                page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=500)):
    """Orders list with customer info + total, filter by status / customer state"""
    sql = """SELECT o.order_id, o.order_status, o.order_purchase_timestamp,
                    c.customer_city, c.customer_state,
                    (SELECT SUM(payment_value) FROM dbo.order_payments p
                     WHERE p.order_id = o.order_id) AS total_paid
             FROM dbo.orders o
                      JOIN dbo.customers c ON c.customer_id = o.customer_id
             WHERE (:status IS NULL OR o.order_status = :status)
               AND (:state  IS NULL OR c.customer_state = :state)
             ORDER BY o.order_purchase_timestamp DESC
             OFFSET :o ROWS FETCH NEXT :s ROWS ONLY"""
    return run(sql, {"status": status, "state": state, **paginate(page, size)})

# replace the old /orders/{order_id} with this fuller one
@app.get("/orders/{order_id}")
def order_details(order_id: str):
    """One order: customer + items + payments + review"""
    order = run("""SELECT o.*, c.customer_city, c.customer_state
                   FROM dbo.orders o JOIN dbo.customers c ON c.customer_id = o.customer_id
                   WHERE o.order_id = :id""", {"id": order_id})
    if not order:
        raise HTTPException(404, "Order not found")
    p = {"id": order_id}
    return {
        "order":    order[0],
        "items":    run("""SELECT i.order_item_id, i.price, i.freight_value,
                                  p.product_category_name, s.seller_city
                           FROM dbo.order_items i
                                    JOIN dbo.products p ON p.product_id = i.product_id
                                    JOIN dbo.sellers  s ON s.seller_id  = i.seller_id
                           WHERE i.order_id = :id""", p),
        "payments": run("SELECT * FROM dbo.order_payments WHERE order_id = :id", p),
        "review":   run("SELECT review_score, review_comment_message FROM dbo.order_reviews WHERE order_id = :id", p),
    }

# ---------- CUSTOMERS ----------
@app.get("/customers")
def list_customers(city: str | None = None, state: str | None = None,
                   page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=500)):
    return run("""SELECT * FROM dbo.customers
                  WHERE (:city IS NULL OR customer_city LIKE :city)
                    AND (:state IS NULL OR customer_state = :state)
                  ORDER BY customer_city
                  OFFSET :o ROWS FETCH NEXT :s ROWS ONLY""",
               {"city": f"%{city}%" if city else None, "state": state, **paginate(page, size)})

@app.get("/customers/{customer_id}/orders")
def customer_orders(customer_id: str):
    return run("""SELECT order_id, order_status, order_purchase_timestamp
                  FROM dbo.orders WHERE customer_id = :id
                  ORDER BY order_purchase_timestamp DESC""", {"id": customer_id})

# ---------- PRODUCTS ----------
@app.get("/products")
def list_products(category: str | None = None,
                  page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=500)):
    """Products with English category name, filter by category"""
    return run("""SELECT p.product_id,
                         COALESCE(t.product_category_name_english, p.product_category_name) AS category,
                         p.product_weight_g, p.product_photos_qty
                  FROM dbo.products p
                           LEFT JOIN dbo.product_category_name_translation t
                                     ON t.product_category_name = p.product_category_name
                  WHERE (:cat IS NULL OR t.product_category_name_english LIKE :cat)
                  ORDER BY category
                  OFFSET :o ROWS FETCH NEXT :s ROWS ONLY""",
               {"cat": f"%{category}%" if category else None, **paginate(page, size)})

@app.get("/categories")
def categories():
    """For a dropdown in the UI"""
    return [r["c"] for r in run("""SELECT product_category_name_english AS c
                                   FROM dbo.product_category_name_translation ORDER BY c""")]

# ---------- SELLERS ----------
@app.get("/sellers")
def list_sellers(state: str | None = None,
                 page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=500)):
    return run("""SELECT * FROM dbo.sellers
                  WHERE (:state IS NULL OR seller_state = :state)
                  ORDER BY seller_city
                  OFFSET :o ROWS FETCH NEXT :s ROWS ONLY""",
               {"state": state, **paginate(page, size)})

@app.get("/sellers/{seller_id}")
def seller_details(seller_id: str):
    """Seller info + small analysis: orders, revenue, avg review"""
    info = run("SELECT * FROM dbo.sellers WHERE seller_id = :id", {"id": seller_id})
    if not info:
        raise HTTPException(404, "Seller not found")
    stats = run("""SELECT COUNT(DISTINCT i.order_id) AS orders, SUM(i.price) AS revenue,
                          AVG(CAST(r.review_score AS FLOAT)) AS avg_review
                   FROM dbo.order_items i
                            LEFT JOIN dbo.order_reviews r ON r.order_id = i.order_id
                   WHERE i.seller_id = :id""", {"id": seller_id})[0]
    return {"seller": info[0], "stats": stats}


@app.get("/stats/summary")
def summary():
    return run("""
               SELECT
                       (SELECT COUNT(*) FROM dbo.orders) AS total_orders,
                       (SELECT COUNT(DISTINCT customer_unique_id) FROM dbo.customers) AS total_customers,
                       (SELECT COUNT(*) FROM dbo.sellers) AS total_sellers,
                       (SELECT SUM(payment_value) FROM dbo.order_payments) AS total_revenue,
                       (SELECT AVG(CAST(review_score AS FLOAT)) FROM dbo.order_reviews) AS avg_review
               """)[0]

@app.get("/stats/orders-by-status")
def orders_by_status():
    return run("""SELECT order_status, COUNT(*) AS orders
                  FROM dbo.orders GROUP BY order_status ORDER BY orders DESC""")