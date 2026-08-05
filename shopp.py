import streamlit as st
from datetime import datetime
import uuid

st.set_page_config(page_title="Mummy Ada Food Ban", page_icon="🛒", layout="centered")

# Moving text
st.markdown("""
<style>
.marquee { width: 100%; background: #ff6f00; color: white; padding: 10px 0; font-weight: bold; font-size: 18px; white-space: nowrap; overflow: hidden; border-radius: 8px; }
.marquee span { display: inline-block; padding-left: 100%; animation: marquee 15s linear infinite; }
@keyframes marquee { 0% { transform: translate(0, 0); } 100% { transform: translate(-100%, 0); } }
</style>
<div class="marquee"><span>Welcome to Mummy Ada Food Ban - Fresh, Affordable, Delicious! Welcome to Mummy Ada Food Ban 🍲</span></div>
""", unsafe_allow_html=True)

# --- SESSION STATE - FIXED NAME ---
if "cart" not in st.session_state:
    st.session_state.cart = [str(uuid.uuid4())]
if "show_chat" not in st.session_state:
    st.session_state.show_chat = False
if "show_payment" not in st.session_state:
    st.session_state.show_payment = False
if "order_placed" not in st.session_state:
    st.session_state.order_placed = False

st.title("🛒 Mummy Ada Order")

# Exit popup
@st.dialog("How was your experience?")
def satisfaction_popup():
    st.write("Before you leave, quick feedback?")
    rating = st.slider("Rate this page", 1, 5, 3)
    feedback = st.text_area("What can we improve?")
    if st.button("Submit Feedback"):
        with open("feedback.txt", "a") as f:
            f.write(f"{datetime.now()} | Rating: {rating} | {feedback}\n")
        st.success(f"Thanks! You rated us {rating}/5")
        st.session_state.show_payment = False
        st.session_state.order_placed = False

c1, c2 = st.columns([4,1])
with c2:
    if st.button("Exit"):
        satisfaction_popup()

# --- CUSTOMER ---
customer_name = st.text_input("Your Name", key="cust_name", placeholder="e.g. Shakespeare Nwodo")
address = st.text_area("Delivery Address", key="cust_address", placeholder="e.g. 12 Allen Avenue, Ikeja, Lagos")

st.divider()
st.subheader("Items Needed")

# --- ITEMS LOOP - FIXED ---
# We loop over a COPY of the list so removing doesn't break it
for idx, item_id in enumerate(list(st.session_state.cart)):
    with st.container(border=True):
        t, r = st.columns([4,1])
        t.write(f"**Item {idx+1}**")
        if r.button("❌", key=f"rem_{item_id}"):
            if len(st.session_state.cart) > 1:
                st.session_state.cart.remove(item_id)
                # also clean its widget keys
                for k in list(st.session_state.keys()):
                    if k.endswith(f"_{item_id}"):
                        del st.session_state[k]
                st.rerun()

        # No more value= - only key=, so it NEVER dismisses on Enter
        st.text_input("Item Name", key=f"name_{item_id}", placeholder="e.g. Jollof Rice")

        t1, t2 = st.columns(2)
        t1.toggle("Enable Quantity", value=True, key=f"has_qty_{item_id}")
        t2.toggle("Enable Category", value=True, key=f"has_cat_{item_id}")

        if st.session_state[f"has_qty_{item_id}"]:
            q1, q2, q3 = st.columns(3)
            q1.number_input("Qty", min_value=1, value=1, key=f"qty_{item_id}")
            q2.number_input("Extra", min_value=0, value=0, key=f"ex_{item_id}")
            q3.number_input("Price ₦", min_value=0.0, value=0.0, step=100.0, key=f"price_{item_id}")
        else:
            st.number_input(f"Price (not quantified) ₦", min_value=0.0, value=0.0, step=100.0, key=f"price_{item_id}")

        if st.session_state[f"has_cat_{item_id}"]:
            st.selectbox("Category", ["Food", "Drinks", "Groceries", "Swallow", "Soup", "Other"], key=f"cat_{item_id}")

# --- ADD MORE ITEMS - FIXED ---
if st.button("➕ Add More Items"):
    new_id = str(uuid.uuid4())
    st.session_state.cart.append(new_id)
    st.rerun()

st.divider()

# --- PLACE ORDER ---
if st.button("Place Order", type="primary", use_container_width=True):
    # Get names from widget keys
    names = [st.session_state.get(f"name_{i}", "").strip() for i in st.session_state.cart]
    if not st.session_state.get("cust_name", "").strip():
        st.error("Please enter your name")
    elif not st.session_state.get("cust_address", "").strip():
        st.error("Please enter address")
    elif not any(names):
        st.error("Add at least one item name")
    else:
        st.session_state.order_placed = True
        st.session_state.show_payment = False

if st.session_state.order_placed:
    total = sum(st.session_state.get(f"price_{i}", 0) for i in st.session_state.cart)
    st.success(f"Thanks {st.session_state.cust_name}, order received!")
    st.write(f"**Address:** {st.session_state.cust_address}")
    for i in st.session_state.cart:
        n = st.session_state.get(f"name_{i}", "")
        if n:
            qty = st.session_state.get(f"qty_{i}",0) + st.session_state.get(f"ex_{i}",0) if st.session_state.get(f"has_qty_{i}") else "Custom"
            cat = st.session_state.get(f"cat_{i}", "") if st.session_state.get(f"has_cat_{i}") else "No category"
            price = st.session_state.get(f"price_{i}",0)
            st.write(f"- **{n}** | {qty} | {cat} | ₦{price:,.0f}")
    st.markdown(f"### Total: ₦{total:,.2f}")

    if st.button("💳 Pay Now", use_container_width=True):
        st.session_state.show_payment = True

if st.session_state.show_payment:
    st.subheader("Payment Details")
    p1, p2 = st.columns(2)
    with p1:
        st.text_input("Cardholder Name", key="card_name")
        st.text_input("Card Number", placeholder="1234 5678 9012 3456", key="card_num")
    with p2:
        st.text_input("Expiry (MM/YY)", placeholder="08/28", key="exp")
        st.text_input("CVV", type="password", key="cvv")
    pay_method = st.selectbox("Pay With", ["Card", "Transfer", "Pay on Delivery"], key="pay_method")

    if st.button("Confirm Payment 💰", type="primary", use_container_width=True):
        st.balloons()
        st.success(f"Payment of ₦{sum(st.session_state.get(f'price_{i}',0) for i in st.session_state.cart):,.2f} via {pay_method} successful!")
        with open("orders.txt", "a") as f:
            f.write(f"{datetime.now()} | {st.session_state.cust_name} | {st.session_state.cart}\n")
        # Reset
        st.session_state.cart = [str(uuid.uuid4())]
        st.session_state.order_placed = False
        st.session_state.show_payment = False
        st.rerun()

st.divider()

# --- CHAT WITH REP ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if st.button("💬 Chat with Rep"):
    st.session_state.show_chat = not st.session_state.show_chat

if st.session_state.show_chat:
    with st.container(border=True):
        st.markdown("#### 👩‍🍳 Chat with Mummy Ada Rep")
        for chat in st.session_state.chat_history:
            st.write(f"**You:** {chat['user']}")
            st.write(f"**Rep:** {chat['rep']}")
        msg = st.text_input("Type your message", key="chat_msg")
        if st.button("Send"):
            if msg.strip():
                reply = f"Got it! We will confirm your order of {[st.session_state.get(f'name_{i}','') for i in st.session_state.cart]} shortly."
                st.session_state.chat_history.append({"user": msg, "rep": reply})
                st.rerun()