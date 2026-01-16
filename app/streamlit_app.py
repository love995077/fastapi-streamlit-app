import streamlit as st
import requests
import pandas as pd
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Product Management", layout="wide")
st.title("🛒 FastAPI Products Dashboard")

menu = st.sidebar.selectbox(
    "Choose an action",
    ["View Products", "Add Products", "Update Product", "Delete Product"]
)

# -------------------- VIEW PRODUCTS --------------------
if menu == "View Products":
    st.header("📦 View Products")

    name = st.text_input("Search by product name")
    sort_by_price = st.checkbox("Sort by price")
    order = st.selectbox("Order", ["asc", "desc"])
    limit = st.slider("Limit", 1, 100, 10)

    if st.button("Fetch Products"):
        params = {
            "name": name if name else None,
            "sort_by_price": sort_by_price,
            "order": order,
            "limit": limit
        }
        response = requests.get(f"{BASE_URL}/products", params=params)

        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data["items"])
            st.success(f"Total Products: {data['total']}")
            st.dataframe(df, use_container_width=True)
        else:
            st.error(response.json()["detail"])


# -------------------- ADD PRODUCTS --------------------
elif menu == "Add Products":
    st.header("➕ Add New Product")

    name = st.text_input("Product Name")
    sku = st.text_input("SKU")
    price = st.number_input("Price", min_value=0.0)
    quantity = st.number_input("Quantity", min_value=0, step=1)

    if st.button("Add Product"):
        product = {
            "id": str(uuid4()),
            "name": name,
            "sku": sku,
            "price": price,
            "quantity": quantity
        }

        response = requests.post(f"{BASE_URL}/products", json=[product])

        if response.status_code == 201:
            st.success("Product added successfully!")
            st.json(response.json())
        else:
            st.error(response.json()["detail"])


# -------------------- UPDATE PRODUCT --------------------
elif menu == "Update Product":
    st.header("✏️ Update Product")

    product_id = st.text_input("Product ID")

    name = st.text_input("New Name (optional)")
    price = st.text_input("New Price (optional)")
    quantity = st.text_input("New Quantity (optional)")

    if st.button("Update"):
        update_data = {}
        if name:
            update_data["name"] = name
        if price:
            update_data["price"] = float(price)
        if quantity:
            update_data["quantity"] = int(quantity)

        response = requests.put(
            f"{BASE_URL}/products/{product_id}",
            json=update_data
        )

        if response.status_code == 200:
            st.success("Product updated successfully!")
            st.json(response.json())
        else:
            st.error(response.json()["detail"])


# -------------------- DELETE PRODUCT --------------------
elif menu == "Delete Product":
    st.header("🗑️ Delete Product")

    product_id = st.text_input("Product ID to delete")

    if st.button("Delete"):
        response = requests.delete(f"{BASE_URL}/products/{product_id}")

        if response.status_code == 200:
            st.success(response.json()["message"])
        else:
            st.error(response.json()["detail"])
