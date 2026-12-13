# Fullstack for Docker & FastAPI

A small full-stack data app that runs entirely in Docker. It loads the
[Olist Brazilian e-commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
(9 CSV files) into SQL Server, serves it through a FastAPI backend, and shows it in a Streamlit UI.

## Architecture

```
CSV files (data/) ──► SQL Server 2022 ──► FastAPI (:8000) ──► Streamlit UI (:8080)
                       ▲         ▲
                 db-init (DDL)   loader (pandas + SQLAlchemy)
```

| Service   | What it does |
|-----------|--------------|
| `db`      | SQL Server 2022 container with a persistent volume |
| `db-init` | Runs `db/init/*.sql` with `sqlcmd`: creates the `olist` database and 9 tables (PKs + FKs). Idempotent. |
| `loader`  | `db/load_data.py` loads the CSVs in chunks, parents before children. Skips tables that already have data. |
| `api`     | `api/main.py`, FastAPI app that queries SQL Server |
| `ui`      | `ui/app.py`, Streamlit explorer with KPIs, filters, pagination and charts |

## How to run

Requirements: Docker with Docker Compose.

1. Clone the repo. The 9 Olist CSV files are already in `data/`
   (source: [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0).
2. Create your `.env` file and set a password:
   ```bash
   cp .env.example .env
   ```
3. Start everything:
   ```bash
   docker compose up -d
   ```
4. Open the UI at http://localhost:8080 and the API docs at http://localhost:8000/docs.

The first start takes a few minutes while the loader imports the data.

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tables` | List all tables |
| GET | `/tables/{name}` | Paginated rows of any table |
| GET | `/orders` | Orders with customer info and total paid (filter: `status`, `state`) |
| GET | `/orders/{order_id}` | One order with items, payments and review |
| GET | `/customers` | Customers (filter: `city`, `state`) |
| GET | `/customers/{customer_id}/orders` | Orders of one customer |
| GET | `/products` | Products with English category (filter: `category`) |
| GET | `/categories` | Category names |
| GET | `/sellers` | Sellers (filter: `state`) |
| GET | `/sellers/{seller_id}` | Seller info with orders, revenue and average review |
| GET | `/stats/summary` | Totals: orders, customers, sellers, revenue, average review |
| GET | `/stats/orders-by-status` | Order count per status |

List endpoints accept `page` and `size` query parameters.

## Screenshot

<!-- Add a screenshot of the Streamlit UI here, e.g. ![UI](docs/screenshot.png) -->
_Screenshot coming soon._

## Tech stack

Docker Compose · SQL Server 2022 · Python · pandas · SQLAlchemy · pymssql · FastAPI · Uvicorn · Streamlit
