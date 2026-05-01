import streamlit as st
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

# ---------------- TABS ----------------
tabs = st.tabs(["🛒 Place Order", "📦 Orders (Admin & Delivery)"])

# ---------------- PLACE ORDER ----------------
with tabs[0]:
    st.header("🛒 Place Your Order")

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
            st.success("Order submitted successfully! Admin will deliver soon.")
        else:
            st.error("Please fill all fields")

# ---------------- ORDERS DASHBOARD ----------------
with tabs[1]:
    st.header("📦 All Orders (Admin Dashboard)")

    df = load_orders()

    if not df.empty:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Orders", len(df))
        col2.metric("Total Revenue", f"GHS {df['Total'].sum()}")
        col3.metric("Total Quantity", df['Quantity'].sum())

        st.subheader("Order List")
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download Orders", csv, "orders.csv", "text/csv")

        st.info("Tip: Use this dashboard to track deliveries and contact customers.")
    else:
        st.info("No orders yet")

st.markdown("---")
st.caption("Save Yourself Enterprise © 2026 | Delivery Management System")
