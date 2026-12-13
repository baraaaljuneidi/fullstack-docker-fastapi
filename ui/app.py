import os
import requests
import pandas as pd
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")   # in Docker this changes
st.set_page_config(page_title="Olist Explorer", layout="wide")

def get(path, **params):
    r = requests.get(f"{API}{path}", params={k: v for k, v in params.items() if v})
    r.raise_for_status()
    return r.json()

st.title("🛒 Olist Data Explorer")

# ---- KPI cards (small analysis) ----
s = get("/stats/summary")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Orders",    f"{s['total_orders']:,}")
c2.metric("Customers", f"{s['total_customers']:,}")
c3.metric("Sellers",   f"{s['total_sellers']:,}")
c4.metric("Revenue",   f"R$ {s['total_revenue']:,.0f}")
c5.metric("Avg review", f"{s['avg_review']:.2f} ⭐")

page = st.sidebar.radio("Page", ["Orders", "Customers", "Products", "Sellers", "Raw tables"])
pg   = st.sidebar.number_input("Page #", min_value=1, value=1)
size = st.sidebar.selectbox("Rows per page", [25, 50, 100, 200], index=1)

# ---- ORDERS ----
if page == "Orders":
    st.subheader("Orders")
    statuses = [r["order_status"] for r in get("/stats/orders-by-status")]
    col1, col2 = st.columns(2)
    status = col1.selectbox("Status", [""] + statuses)
    state  = col2.text_input("Customer state (e.g. SP)").upper()
    st.dataframe(pd.DataFrame(get("/orders", status=status, state=state, page=pg, size=size)),
                 use_container_width=True)

    st.subheader("Order details")
    oid = st.text_input("Paste an order_id")
    if oid:
        d = get(f"/orders/{oid}")
        st.json(d["order"])
        st.write("**Items**");    st.dataframe(pd.DataFrame(d["items"]))
        st.write("**Payments**"); st.dataframe(pd.DataFrame(d["payments"]))
        st.write("**Review**");   st.dataframe(pd.DataFrame(d["review"]))

    st.subheader("Orders by status")
    st.bar_chart(pd.DataFrame(get("/stats/orders-by-status")).set_index("order_status"))

# ---- CUSTOMERS ----
elif page == "Customers":
    st.subheader("Customers")
    col1, col2 = st.columns(2)
    city  = col1.text_input("City contains")
    state = col2.text_input("State (e.g. RJ)").upper()
    st.dataframe(pd.DataFrame(get("/customers", city=city, state=state, page=pg, size=size)),
                 use_container_width=True)
    cid = st.text_input("Paste a customer_id to see their orders")
    if cid:
        st.dataframe(pd.DataFrame(get(f"/customers/{cid}/orders")))

# ---- PRODUCTS ----
elif page == "Products":
    st.subheader("Products")
    cat = st.selectbox("Category", [""] + get("/categories"))
    st.dataframe(pd.DataFrame(get("/products", category=cat, page=pg, size=size)),
                 use_container_width=True)

# ---- SELLERS ----
elif page == "Sellers":
    st.subheader("Sellers")
    state = st.text_input("State").upper()
    st.dataframe(pd.DataFrame(get("/sellers", state=state, page=pg, size=size)),
                 use_container_width=True)
    sid = st.text_input("Paste a seller_id")
    if sid:
        d = get(f"/sellers/{sid}")
        st.json(d["seller"])
        a, b, c = st.columns(3)
        a.metric("Orders", d["stats"]["orders"])
        b.metric("Revenue", f"R$ {d['stats']['revenue'] or 0:,.0f}")
        c.metric("Avg review", f"{d['stats']['avg_review'] or 0:.2f} ⭐")

# ---- RAW TABLES (generic: works for any table) ----
else:
    st.subheader("Raw tables")
    t = st.selectbox("Table", get("/tables"))
    d = get(f"/tables/{t}", page=pg, size=size)
    st.caption(f"{d['total']:,} rows total, page {pg}")
    st.dataframe(pd.DataFrame(d["rows"]), use_container_width=True)