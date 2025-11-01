import streamlit as st
import requests
import hashlib
import hmac
import json
import time
from streamlit.components.v1 import html

# ==================== KONFIGURASI IPAYMU ====================
IPAYMU_VA = "1179005885171335"
IPAYMU_API_KEY = "95B45AC6-146C-4865-924B-72CB282DC641"
IPAYMU_URL = "https://my.ipaymu.com/api/v2/payment"

# ==================== MENU KOPI LENGKAP DENGAN HARGA ====================
MENU_KOPI = {
    "☕ Daily Basic": {
        "black": {"price": 24000, "desc": "espresso, water"},
        "white": {"price": 26000, "desc": "espresso, fresh milk"},
        "manual": {"price": 24000, "desc": "filtered coffee"},
        "magic": {"price": 26000, "desc": "ristretto, fresh milk"},
        "creamy latte": {"price": 26000, "desc": "espresso, creamy milk"}
    },
    "🎉 Flavored": {
        "flavour latte": {"price": 26000, "desc": "vanilla/caramel/butterscotch"},
        "chocolate": {"price": 26000, "desc": "chocolate, milk"},
        "matcha": {"price": 26000, "desc": "matcha, milk"}
    },
    "🍹 Fresh Drinks": {
        "zing-a-cha": {"price": 22000, "desc": "chili infused drink"},
        "peachy sawasdee": {"price": 24000, "desc": "peach, honey"},
        "lemon up!": {"price": 22000, "desc": "americano with lemon"},
        "sunny shot": {"price": 24000, "desc": "americano with peach"},
        "space jam": {"price": 24000, "desc": "americano, strawberry"}
    },
    "🌟 Signature": {
        "peak-a-boo": {"price": 30000, "desc": "cold brew with foam & lemon"},
        "oops! i'm fresh": {"price": 30000, "desc": "cold brew with strawberry"},
        "cha-cha-cha": {"price": 35000, "desc": "creamy matcha"},
        "pink problem": {"price": 35000, "desc": "strawberry foam over chocolate"}
    }
}

# ==================== FUNCTIONS ====================
def buat_qris_ipaymu(nominal, order_id, product_name, customer_name, customer_phone, customer_table=""):
    """Buat QRIS untuk pembayaran dengan data customer"""
    try:
        body = {
            "product": [product_name],
            "qty": [1],
            "price": [int(nominal)],
            "returnUrl": "https://satosewu.my.canva.site/jojo2801",
            "cancelUrl": "https://satosewu.my.canva.site/jojo2801", 
            "notifyUrl": "https://satosewu.my.canva.site/jojo2801",
            "paymentMethod": "qris",
            "referenceId": order_id,
            "buyerName": customer_name,
            "buyerPhone": customer_phone,
            "buyerEmail": f"{customer_phone}@satoSewu.com"
        }

        if customer_table:
            body["description"] = [f"Table: {customer_table}"]

        jsonBody = json.dumps(body, separators=(',', ':'))
        encryptBody = hashlib.sha256(jsonBody.encode()).hexdigest().lower()
        stringToSign = f"POST:{IPAYMU_VA}:{encryptBody}:{IPAYMU_API_KEY}"
        
        signature = hmac.new(
            IPAYMU_API_KEY.encode(), 
            stringToSign.encode(), 
            hashlib.sha256
        ).hexdigest()

        headers = {
            "Content-Type": "application/json",
            "va": IPAYMU_VA,
            "signature": signature,
            "timestamp": str(int(time.time() * 1000))
        }

        response = requests.post(IPAYMU_URL, json=body, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("Status") == 200:
                payment_url = data["Data"].get("Url")
                if payment_url:
                    return {"success": True, "payment_url": payment_url}
        
        return {"success": False, "error": f"Error: {response.text}"}
        
    except Exception as e:
        return {"success": False, "error": f"Exception: {str(e)}"}

# ==================== STREAMLIT UI - MOBILE FRIENDLY ====================
st.set_page_config(
    page_title="BAHAGIA Coffee ☕", 
    page_icon="☕", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS untuk MOBILE
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        color: #8B4513;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #D2691E;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid #8B4513;
        padding-bottom: 0.3rem;
    }
    .price-tag {
        font-size: 1rem;
        font-weight: bold;
        color: #228B22;
    }
    .order-summary {
        background: #FFF8DC;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #8B4513;
        margin-bottom: 1rem;
    }
    .temp-badge {
        display: inline-block;
        padding: 0.1rem 0.5rem;
        border-radius: 10px;
        font-size: 0.7rem;
        font-weight: bold;
    }
    .cold { background-color: #87CEEB; color: white; }
    .hot { background-color: #FF6B6B; color: white; }
    
    /* Mobile responsive */
    @media (max-width: 768px) {
        .main-header { font-size: 1.5rem; }
        .product-card { padding: 0.6rem; }
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">☕ SatoSewu Coffee</div>', unsafe_allow_html=True)
st.markdown("***Satu Secangkir, Seribu Cerita***")

# Inisialisasi session state
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'total' not in st.session_state:
    st.session_state.total = 0
if 'show_payment' not in st.session_state:
    st.session_state.show_payment = False
if 'payment_data' not in st.session_state:
    st.session_state.payment_data = None

# MOBILE LAYOUT - Gunakan columns dengan jumlah dinamis
for category, products in MENU_KOPI.items():
    st.markdown(f'<div class="sub-header">{category}</div>', unsafe_allow_html=True)
    
    # Buat grid 2 kolom untuk mobile
    items = list(products.items())
    for i in range(0, len(items), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j < len(items):
                product, details = items[i + j]
                with cols[j]:
                    with st.container():
                        st.markdown(f'<div class="product-card">', unsafe_allow_html=True)
                        
                        # Nama produk
                        st.write(f"**{product.title()}**")
                        
                        # Deskripsi
                        st.caption(details["desc"])
                        
                        # Harga
                        st.markdown(f'<div class="price-tag">Rp {details["price"]:,}</div>', unsafe_allow_html=True)
                        
                        # Toggle Cold/Hot
                        col_temp, col_btn = st.columns([1, 2])
                        with col_temp:
                            is_cold = st.toggle("❄️", value=True, key=f"temp_{product}")
                            temp_status = "Cold" if is_cold else "Hot"
                        
                        with col_btn:
                            if st.button("Add 🛒", key=f"add_{product}", use_container_width=True):
                                item_data = {
                                    "name": product,
                                    "price": details["price"],
                                    "category": category,
                                    "temperature": temp_status
                                }
                                st.session_state.cart.append(item_data)
                                st.session_state.total += details["price"]
                                st.success(f"Added {product}!")
                                st.rerun()
                        
                        st.markdown('</div>', unsafe_allow_html=True)

# ORDER SUMMARY - Letakkan di bawah menu untuk mobile
st.markdown("---")

st.subheader("🛒 Your Order")

if st.session_state.cart:
    for i, item in enumerate(st.session_state.cart):
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            temp_class = "cold" if item["temperature"] == "Cold" else "hot"
            st.write(f"• {item['name'].title()}")
            st.markdown(f'<span class="temp-badge {temp_class}">{item["temperature"]}</span>', unsafe_allow_html=True)
        with col2:
            st.write(f"Rp {item['price']:,}")
        with col3:
            if st.button("❌", key=f"remove_{i}"):
                st.session_state.total -= item["price"]
                st.session_state.cart.pop(i)
                st.rerun()
    
    st.markdown("---")
    st.markdown(f"**Total: Rp {st.session_state.total:,}**")
    
    # Customer Info
    st.subheader("👤 Customer Info")
    customer_name = st.text_input("Name", placeholder="Your name")
    customer_phone = st.text_input("Phone", placeholder="08xxxxxxxx")
    customer_table = st.text_input("Table Number", placeholder="Table 01 / Takeaway")
    
    # Payment
    if st.button("💳 PAY NOW", type="primary", use_container_width=True):
        if not customer_name or not customer_phone:
            st.error("Please fill name and phone")
        elif st.session_state.total < 1000:
            st.error("Minimum order Rp 1,000")
        else:
            with st.spinner("Processing..."):
                order_id = f"SATO-{int(time.time())}"
                product_names = [f"{item['name']} ({item['temperature']})" for item in st.session_state.cart]
                
                result = buat_qris_ipaymu(
                    st.session_state.total, 
                    order_id, 
                    ", ".join(product_names),
                    customer_name,
                    customer_phone,
                    customer_table or "Takeaway"
                )
                
                if result["success"]:
                    st.session_state.payment_data = {
                        "order_id": order_id,
                        "customer_name": customer_name,
                        "customer_phone": customer_phone,
                        "customer_table": customer_table,
                        "total": st.session_state.total,
                        "cart_items": st.session_state.cart.copy(),
                        "payment_link": result.get('payment_url'),
                        "show_payment": True
                    }
                    st.session_state.cart = []
                    st.session_state.total = 0
                    st.rerun()
                else:
                    st.error(f"Payment failed: {result['error']}")
    
    if st.button("🗑️ Clear Cart", use_container_width=True):
        st.session_state.cart = []
        st.session_state.total = 0
        st.rerun()
else:
    st.write("Cart is empty")
    st.write("Add items from menu above")

st.markdown('</div>', unsafe_allow_html=True)

# PAYMENT SECTION
if st.session_state.get('show_payment') and st.session_state.get('payment_data'):
    payment_data = st.session_state.payment_data
    
    st.success("✅ Payment Ready!")
    st.info(f"**Order:** {payment_data['order_id']}")
    st.info(f"**Customer:** {payment_data['customer_name']} - {payment_data['customer_phone']}")
    st.info(f"**Total:** Rp {payment_data['total']:,}")
    
    # Auto-open payment link
    html(f"""
    <script>
        setTimeout(function() {{
            window.open("{payment_data['payment_link']}", "_blank");
        }}, 100);
    </script>
    """)
    
    st.markdown(f'<a href="{payment_data["payment_link"]}" target="_blank"><button style="background-color:#8B4513;color:white;padding:10px 20px;border:none;border-radius:5px;cursor:pointer;width:100%">🎯 Open Payment Page</button></a>', unsafe_allow_html=True)
    
    if st.button("🆕 New Order"):
        st.session_state.show_payment = False
        st.session_state.payment_data = None
        st.rerun()

# Footer
st.markdown("---")
st.caption("☕ BAHAGIA Coffee • QRIS Payment")