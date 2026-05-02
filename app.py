import streamlit as st
import pandas as pd
from datetime import datetime
import os
import requests

st.set_page_config(page_title="Save Yourself Enterprise", page_icon="💊", layout="wide")

DATA_FILE = "orders.csv"
HISTORY_FILE = "history.csv"

COLUMNS = [
    "Product","Category","Quantity","Unit Price","Total",
    "Location","Phone","MoMo Name","Payment Confirmed",
    "Payment Status","Delivery Status","Delivery Date",
    "Delivery Time","Time"
]

# ---------- STYLE (ADVANCED SIDEBAR) ----------
st.markdown("""
<style>
section[data-testid="stSidebar"] {
    background-color: #f4f6f9;
    padding-top: 20px;
}

.sidebar-title {
    font-weight: bold;
    font-size: 18px;
    margin-bottom: 10px;
    color: #000000;
}

/* Make ALL sidebar text black */
section[data-testid="stSidebar"] * {
    color: #000000 !important;
}

/* Improve hover feel */
.sidebar-item {
    padding: 12px;
    margin: 4px 0;
    border-radius: 8px;
    font-size: 15px;
}
.sidebar-item:hover {
    background-color: #e0e6ed;
    cursor: pointer;
}
</style>
""", unsafe_allow_html=True)

# ---------- LOAD ----------
def load_csv(file):
    if not os.path.exists(file):
        return pd.DataFrame(columns=COLUMNS)
    try:
        return pd.read_csv(file)
    except:
        return pd.DataFrame(columns=COLUMNS)

# ---------- SAVE ----------
def save_csv(df, file):
    df.to_csv(file, index=False)

# ---------- MOVE TO HISTORY ----------
def deliver_order(index):
    df = load_csv(DATA_FILE)
    history = load_csv(HISTORY_FILE)

    if index in df.index:
        order = df.loc[[index]]
        history = pd.concat([history, order], ignore_index=True)
        df = df.drop(index)

        save_csv(df, DATA_FILE)
        save_csv(history, HISTORY_FILE)

# ---------- GEO ----------
def geocode(loc):
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={loc}&format=json"
        res = requests.get(url, headers={"User-Agent":"app"}).json()
        if res:
            return float(res[0]['lat']), float(res[0]['lon'])
    except:
        return None

# ---------- HEADER ----------
st.markdown("""
<style>
.title{font-size:40px;font-weight:bold;color:#1f3c88;text-align:center;}
.subtitle{text-align:center;color:#555;margin-bottom:20px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">💊 Save Yourself Enterprise</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Smart Contraceptive Ordering System</div>', unsafe_allow_html=True)

# ---------- PRODUCTS ----------
products = {
    "Male":{
        "Kiss Condom":10,"Fiesta Condom":20,"Dragon Condom":30,
        "Afrodezia Tiger":10,"Dragon Spray":80,"Red Sun":10
    },
    "Female":{
        "Diaphragm":10,"Lydia Emergency":20,"Postinor 2":10,
        "Levon 2":50,"Secure Daily":7,"Lydia Daily":10
    }
}

# ---------- SESSION ----------
if "admin" not in st.session_state:
    st.session_state.admin = False

# ---------- CUSTOM SIDEBAR ----------
st.sidebar.markdown('<div class="sidebar-title">Navigation</div>', unsafe_allow_html=True)

menu = {
    "🛒 Place Order": "order",
    "🔐 Admin Dashboard": "admin"
}

choice = st.sidebar.radio("", list(menu.keys()))
page = menu[choice]

# ---------- ORDER PAGE ----------
if page == "order":
    st.info("💳 Pay to: 0592813295 (Emmanuel Essel)")

    cat = st.radio("Category", list(products.keys()))
    prod = st.selectbox("Product", list(products[cat].keys()))
    price = products[cat][prod]

    qty = st.number_input("Quantity", 1)
    loc = st.text_input("Location")
    phone = st.text_input("Phone")
    momo = st.text_input("MoMo Name")
    paid = st.checkbox("I have paid")

    ddate = st.date_input("Delivery Date")
    dtime = st.time_input("Delivery Time")

    total = price * qty
    st.success(f"Total: GHS {total}")

    if st.button("Submit Order"):
        df = load_csv(DATA_FILE)
        new = {
            "Product": prod, "Category": cat, "Quantity": qty,
            "Unit Price": price, "Total": total,
            "Location": loc, "Phone": phone,
            "MoMo Name": momo,
            "Payment Confirmed": "Yes" if paid else "No",
            "Payment Status": "Paid" if paid else "Pending",
            "Delivery Status": "Pending",
            "Delivery Date": str(ddate),
            "Delivery Time": str(dtime),
            "Time": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
        save_csv(df, DATA_FILE)
        st.success("Order submitted")

# ---------- ADMIN ----------
elif page == "admin":
    if not st.session_state.admin:
        pwd = st.text_input("Password", type="password")
        if st.button("Login") and pwd == "admin123":
            st.session_state.admin = True
            st.rerun()

    if st.session_state.admin:
        df = load_csv(DATA_FILE)
        active = df[df["Delivery Status"] != "Delivered"]

        st.subheader("📦 Active Orders")

        if not active.empty:
            for i, row in active.iterrows():
                st.markdown(f"### {row['Product']} ({row['Quantity']}) - GHS {row['Total']}")
                st.write(f"📍 {row['Location']} | 📞 {row['Phone']}")
                st.write(f"💰 {row['Payment Status']} | 🚚 {row['Delivery Status']}")

                c1, c2 = st.columns(2)
                if c1.button(f"Paid {i}"):
                    df.at[i, "Payment Status"] = "Paid"
                    save_csv(df, DATA_FILE)
                    st.rerun()

                if c2.button(f"Deliver {i}"):
                    deliver_order(i)
                    st.rerun()

        else:
            st.info("No active orders")

        # MAP
        st.subheader("📍 Map")
        coords = []
        for l in active["Location"]:
            if "," in str(l):
                try:
                    lat, lon = map(float, l.split(","))
                    coords.append({"lat": lat, "lon": lon})
                except:
                    pass
            else:
                g = geocode(l)
                if g:
                    coords.append({"lat": g[0], "lon": g[1]})

        if coords:
            st.map(pd.DataFrame(coords))

        # HISTORY
        st.subheader("📦 Delivery History")
        hist = load_csv(HISTORY_FILE)
        if not hist.empty:
            st.dataframe(hist, use_container_width=True)
        else:
            st.info("No delivery history yet")

        if st.button("Logout"):
            st.session_state.admin = False
            st.rerun()

st.caption("Save Yourself Enterprise © 2026")

