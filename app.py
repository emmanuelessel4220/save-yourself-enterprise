import streamlit as st
import pandas as pd
from datetime import datetime

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Save Yourself Enterprise",
    page_icon="💊",
    layout="wide"
)

# ---------------- CUSTOM STYLING ----------------
st.markdown("""
    <style>
    .main {
        background-color: #f5f7ff;
    }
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

# ---------------- DATA -----------------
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

# ---------------- SESSION STATE ----------------
if "orders" not in st.session_state:
    st.session_state.orders = []

# ---------------- NAVIGATION ----------------
tabs = st.tabs(["🛒 Place Order", "📦 My Orders", "🔐 Admin Dashboard"])

# ---------------- PLACE ORDER ----------------
with tabs[0]:
    st.header("🛒 Place Your Order")

    col1, col2 = st.columns(2)

    with col1:
        category = st.radio("Select Category", list(products.keys()))
        product = st.selectbox("Select Product", list(products[category].keys()))

    price = products[category][product]

    with col2:
        st.info(f"Unit Price: GHS {price}")
        quantity = st.number_input("Quantity", min_value=1, value=1)

    location = st.text_input("Location (Town/Area)")
    phone = st.text_input("Active Telephone Number")

    total = price * quantity
    st.success(f"Total Amount: GHS {total}")

    if st.button("Submit Order"):
        if location and phone:
            st.session_state.orders.append({
                "Product": product,
                "Category": category,
                "Quantity": quantity,
                "Unit Price": price,
                "Total": total,
                "Location": location,
                "Phone": phone,
                "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            st.success("Order submitted successfully!")
        else:
            st.error("Please fill all fields")

# ---------------- USER ORDERS ----------------
with tabs[1]:
    st.header("📦 Your Orders")

    if st.session_state.orders:
        df = pd.DataFrame(st.session_state.orders)
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("⬇ Download Orders", csv, "orders.csv", "text/csv")
    else:
        st.info("No orders placed yet")

# ---------------- ADMIN DASHBOARD ----------------
with tabs[2]:
    st.header("🔐 Admin Dashboard")

    password = st.text_input("Enter Admin Password", type="password")

    if password == "admin123":
        st.success("Access Granted")

        if st.session_state.orders:
            df = pd.DataFrame(st.session_state.orders)

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Orders", len(df))
            col2.metric("Total Revenue", f"GHS {df['Total'].sum()}")
            col3.metric("Products Sold", df['Quantity'].sum())

            st.subheader("All Orders")
            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("⬇ Download Full Report", csv, "all_orders.csv", "text/csv")
        else:
            st.info("No orders available")

    elif password:
        st.error("Incorrect password")

st.markdown("---")
st.caption("Save Yourself Enterprise © 2026")
