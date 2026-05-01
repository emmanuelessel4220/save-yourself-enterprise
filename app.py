import streamlit as st
import pandas as pd
from datetime import datetime
import os

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Save Yourself Enterprise",
    page_icon="💊",
    layout="wide"
)

# ---------------- DATA FILE ----------------
DATA_FILE = "orders.csv"

COLUMNS = [
    "Product", "Category", "Quantity", "Unit Price",
    "Total", "Location", "Phone", "Time"
]

# ---------------- LOAD ORDERS ----------------
def load_orders():
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame(columns=COLUMNS)

    try:
        df = pd.read_csv(DATA_FILE)
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = None
        return df[COLUMNS]
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=COLUMNS)

# ---------------- SAVE ORDER ----------------
def save_order(order):
    df = pd.DataFrame([order])
    file_exists = os.path.exists(DATA_FILE)

    df.to_csv(
        DATA_FILE,
        mode="a",
        header=not file_exists,
        index=False
    )

# ---------------- STYLE ----------------
st.markdown("""
<style>
.main { background-color: #f5f7ff; }
.title {
    font-size: 40px;
    font-weight: bold;
    color: #1f3c88;
    text-align: center;
}
.subtitle {
    text-align: center;
    color: #555;
    margin-bottom: 20px;
}
.stButton>button {
    background-color: #1f3c88;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ---------------- BRANDING ----------------
st.markdown('<div class="title">💊 Save Yourself Enterprise</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Confidential Contraceptive Ordering Platform</div>', unsafe_allow_html=True)

# ---------------- PRODUCTS ----------------
products = {
    "Male": {
        "Kiss Condom": 10,
        "Fiesta Condom": 20,
        "Dragon Condom": 30,
        "Afrodezia Tiger Condom": 10,
        "Dragon Spray": 80,
        "Red Sun Condom": 10
    },
    "Female": {
        "Diaphragm (Female Condom)": 10,
        "Lydia Emergency": 20,
        "Postinor 2": 10,
        "Levon 2": 50,
        "Secure 7": 7,
        "Lydia Daily": 10
    }
}

# ---------------- SESSION ----------------
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

# ---------------- NAV ----------------
st.sidebar.title("Save Yourself Enterprise")
page = st.sidebar.radio("Menu", ["🛒 Place Order", "🔐 Admin Dashboard"])

# ---------------- ORDER PAGE ----------------
if page == "🛒 Place Order":
    st.header("🛒 Place Your Order")
    st.info("Orders are confidential and only visible to admin.")

    col1, col2 = st.columns(2)

    with col1:
        category = st.radio("Category", list(products.keys()))
        product = st.selectbox("Product", list(products[category].keys()))

    price = products[category][product]

    with col2:
        st.info(f"Unit Price: GHS {price}")
        quantity = st.number_input("Quantity", min_value=1, value=1)

    location = st.text_input("Location")
    phone = st.text_input("Active Phone Number")

    total = price * quantity
    st.success(f"Total: GHS {total}")

    if st.button("Submit Order"):
        if location and phone:
            order = {
                "Product": product,
                "Category": category,
                "Quantity": quantity,
                "Unit Price": price,
                "Total": total,
                "Location": location,
                "Phone": phone,
                "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            save_order(order)
            st.success("Order submitted. Only admin can view this order.")
        else:
            st.error("Please fill all fields")

# ---------------- ADMIN ----------------
elif page == "🔐 Admin Dashboard":
    st.header("🔐 Admin Access Only")

    if not st.session_state.is_admin:
        password = st.text_input("Enter Admin Password", type="password")

        if st.button("Login"):
            if password == "admin123":
                st.session_state.is_admin = True
                st.success("Access granted")
            else:
                st.error("Incorrect password")

    if st.session_state.is_admin:
        st.subheader("📦 Confidential Orders Dashboard")

        df = load_orders()

        if not df.empty:
            df["Total"] = pd.to_numeric(df["Total"], errors="coerce").fillna(0)
            df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Orders", len(df))
            col2.metric("Total Revenue", f"GHS {df['Total'].sum():.2f}")
            col3.metric("Total Quantity", int(df['Quantity'].sum()))

            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("Download Report", csv, "orders.csv", "text/csv")

            if st.button("Logout"):
                st.session_state.is_admin = False
                st.rerun()
        else:
            st.info("No orders yet")
    else:
        st.warning("Admin login required")

st.markdown("---")
st.caption("Save Yourself Enterprise © 2026")

