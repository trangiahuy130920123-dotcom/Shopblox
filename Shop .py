import streamlit as st
import sqlite3
import hashlib
import secrets
from datetime import datetime
from contextlib import contextmanager

# =========================================================
# BLOX FRUITS BOOST SHOP - single-file Streamlit application
# Run: streamlit run app.py
# =========================================================

st.set_page_config(
    page_title="Blox Fruits Boost Shop",
    page_icon="🍈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DB_PATH = "blox_shop.db"
ADMIN_USER = "admin"
# Change this password before publishing the app.
ADMIN_PASSWORD = "Admin@12345"

DEFAULT_SERVICES = [
    # --- Dịch vụ cơ bản ---
    ("Cày thuê Blox Fruits", "Lên level, farm, làm nhiệm vụ theo yêu cầu.", 49000, 99000, "⚔️", "CÀY THUÊ BLOX FRUITS"),
    ("Gamepass / Trái vĩnh viễn", "Tư vấn và hỗ trợ dịch vụ Gamepass theo yêu cầu.", 99000, 149000, "🎟️", "GAMEPASS & TRÁI VĨNH VIỄN"),
    ("Trái ác quỷ thường", "Hỗ trợ dịch vụ trái ác quỷ thường.", 29000, 49000, "🍇", "TRÁI ÁC QUỶ THƯỜNG"),
    ("Trái ác quỷ vĩnh viễn", "Hỗ trợ dịch vụ trái ác quỷ vĩnh viễn.", 149000, 249000, "🔥", "TRÁI ÁC QUỶ VĨNH VIỄN"),
    ("Farm Level", "Cày level theo mốc khách hàng lựa chọn.", 49000, 99000, "📈", "FARM LEVEL"),
    ("Farm Beli & Fragments", "Farm Beli và Fragments theo số lượng yêu cầu.", 39000, 79000, "💰", "FARM BELI & FRAGMENTS"),
    ("Farm Mastery", "Hỗ trợ farm mastery theo yêu cầu.", 39000, 69000, "✨", "FARM MASTERY"),
    ("Cày Race / Quest", "Hỗ trợ nhiệm vụ và tiến trình Race theo yêu cầu.", 59000, 99000, "🌀", "RACE & QUEST"),

    # --- Cày kiếm / vũ khí ---
    ("True Triple Katana (Thiếu 3 Sword)", "Yêu cầu khách đã có sẵn 8M Beli. Cày thuê lấy True Triple Katana khi thiếu 3 sword.", 149000, 199000, "⚔️", "TRUE TRIPLE KATANA (THIẾU 3 SWORD)"),
    ("Cursed Dual Katana (Song Kiếm Oden)", "Cày thuê Cursed Dual Katana (Song Kiếm Oden).", 69000, 99000, "🗡️", "CURSED DUAL KATANA"),
    ("Fox Lamp (Cày thuê)", "Cày thuê lấy Fox Lamp.", 129000, 169000, "🏮", "LẤY KIẾM FOX LAMP"),
    ("Mở Neo Shark Anchor (Cày thuê)", "Cày thuê mở Neo Shark Anchor.", 99000, 139000, "⚓", "SHARK ANCHOR"),
    ("Skull Guitar (Soul Guitar)", "Cày thuê lấy Skull Guitar (Soul Guitar).", 79000, 109000, "🎸", "SOUL GUITAR"),
    ("Random Sword Zoro (Cày thuê)", "Cày thuê Random Sword Zoro.", 49000, 69000, "🗡️", "RANDOM SWORD ZORO"),
    ("Sword Zoro Tự chọn", "Ghi tên kiếm muốn lấy vào phần yêu cầu chi tiết.", 59000, 79000, "⚔️", "SWORD ZORO (TỰ CHỌN)"),
    ("True Triple Katana (Đủ 3 Sword)", "Cày thuê True Triple Katana khi đã đủ 3 sword.", 69000, 99000, "⚔️", "TRUE TRIPLE KATANA (ĐỦ 3 SWORD)"),

    # --- Up Tộc / Race ---
    ("Up Tộc V1 → V2", "Điều kiện: Có sẵn 500K Beli. Cày thuê up tộc V1 lên V2.", 19000, 29000, "🧬", "UP TỘC V1 - V2"),
    ("Up Tộc V2 → V3", "Điều kiện: Có sẵn 2M Beli. Cày thuê up tộc V2 lên V3.", 49000, 69000, "🧬", "UP TỘC V2 - V3"),
    ("Up Yoru V1 → V2", "Cày thuê Up Yoru từ V1 lên V2.", 39000, 59000, "🗡️", "UP YORU V1 - V2"),
    ("Up Yoru V2 → V3", "Cần full tộc V3. Cày thuê Up Yoru từ V2 lên V3.", 59000, 79000, "🗡️", "UP YORU V2 - V3"),
    ("Up Tộc V4 1 Gear", "Yêu cầu khách đã gạt cần. Cày thuê Up Tộc V4 1 Gear.", 49000, 69000, "⚡", "UP TỘC V4 1 GEAR"),
    ("Up Tộc V4 2 Gear", "Yêu cầu khách đã gạt cần. Cày thuê Up Tộc V4 2 Gear.", 69000, 99000, "⚡", "UP TỘC V4 2 GEAR"),
    ("Up Tộc V4 Full 5 Gear", "Yêu cầu khách đã gạt cần. Cày thuê Up Tộc V4 Full 5 Gear.", 149000, 199000, "⚡", "UP TỘC V4 FULL 5 GEAR"),
    ("Combo Up Tộc V4 Full 5 Gear + Gạt Cần", "Combo Up Tộc V4 Full 5 Gear + Gạt cần cho khách.", 199000, 249000, "🔥", "COMBO V4 FULL + GẠT CẦN"),

    # --- Level / Nhiệm vụ / Gạt cần ---
    ("Làm Full 39 Nhiệm vụ Ẩn Sea 1", "Cày thuê làm full 39 nhiệm vụ ẩn ở Sea 1.", 79000, 99000, "📜", "FULL 39 NHIỆM VỤ ẨN SEA 1"),
    ("Cày thêm 1000 Level", "Cày thuê thêm 1000 level theo yêu cầu.", 79000, 99000, "📈", "CÀY THÊM 1000 LEVEL"),
    ("Cày thêm 500 Level", "Cày thuê thêm 500 level theo yêu cầu.", 49000, 69000, "📈", "CÀY THÊM 500 LEVEL"),
    ("Gạt Cần cho khách", "Gạt cần + tặng thêm cày mảnh gương (theo điều kiện).", 59000, 79000, "🎣", "GẠT CẦN CHO KHÁCH"),
]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800;900&display=swap');
:root { --navy:#111a37; --card:#1b274d; --blue:#2454e8; --cyan:#10c5e8; }
html, body, [class*="css"] { font-family:'Be Vietnam Pro',sans-serif; }
.stApp { background:linear-gradient(180deg,#101832 0%,#111a37 48%,#0b132b 100%); color:#f7f9ff; }
.block-container { max-width:1200px; padding-top:1rem; padding-bottom:6rem; }
header, footer, #MainMenu {visibility:hidden;}
h1,h2,h3,p,label,span,div { color:inherit; }
.shop-header {display:flex;align-items:center;justify-content:space-between;gap:12px;
 background:#090d18;border:1px solid #1e315e;border-radius:18px;padding:15px 18px;margin-bottom:18px;}
.brand {font-size:clamp(20px,4vw,30px);font-weight:900;letter-spacing:1px;
 background:linear-gradient(90deg,#12d7ff,#ffffff,#ffcc45);-webkit-background-clip:text;color:transparent;}
.brand small {display:block;font-size:10px;letter-spacing:2px;color:#62dfff;}
.hero {border-radius:20px;padding:28px 22px;margin:14px 0 22px;min-height:170px;
 background:radial-gradient(circle at 80% 20%,#1b8dff 0%,transparent 35%),
 linear-gradient(120deg,#08285c,#0757b9 48%,#101a45);border:1px solid #248eff;
 box-shadow:0 12px 35px #00143c88;overflow:hidden;}
.hero h1 {font-size:clamp(28px,5vw,48px);font-weight:900;line-height:1.08;margin:0 0 8px;color:white;}
.hero p {font-size:15px;color:#d7efff;margin:0 0 16px;}
.hero .tag {display:inline-block;background:#071c42aa;border:1px solid #4adfff;border-radius:99px;padding:7px 13px;font-weight:700;color:#baf6ff;}
.section-title {font-size:22px;font-weight:900;margin:18px 0 12px;}
.service-card {height:100%;background:linear-gradient(155deg,#202e59,#172344);
 border:1px solid #2b447b;border-radius:16px;overflow:hidden;box-shadow:0 8px 18px #0003;margin-bottom:12px;}
.service-art {height:116px;display:flex;align-items:center;justify-content:center;text-align:center;
 padding:12px;background:radial-gradient(circle at 20% 20%,#28dfff88,transparent 30%),
 linear-gradient(130deg,#0878d9,#123c91 52%,#20105d);font-size:22px;font-weight:900;color:white;
 text-shadow:0 3px 8px #00123c;letter-spacing:.5px;}
.service-body {padding:14px;}
.service-name {font-size:16px;font-weight:800;min-height:44px;line-height:1.35;}
.service-desc {font-size:12px;color:#c1cbe2;min-height:34px;margin:5px 0 10px;}
.price-now {font-size:21px;font-weight:900;color:#19d8f5;}
.price-old {font-size:12px;color:#9ba8c3;text-decoration:line-through;margin-left:8px;}
.stock {display:inline-block;background:#254ee8;color:white;padding:6px 13px;border-radius:99px;font-size:12px;font-weight:700;margin:7px 0;}
div.stButton > button {background:linear-gradient(100deg,#1766f5,#08b9df);color:white;border:0;border-radius:12px;
 font-weight:800;min-height:42px;width:100%;box-shadow:0 5px 15px #006cff44;}
div.stButton > button:hover {background:linear-gradient(100deg,#078de9,#20d5e9);color:white;border:0;}
div[data-testid="stTextInput"] input, div[data-testid="stNumberInput"] input, div[data-testid="stTextArea"] textarea,
div[data-testid="stSelectbox"] div[data-baseweb="select"] {background:#172448;color:white;border:1px solid #38518a;border-radius:10px;}
div[data-testid="stRadio"] label, div[data-testid="stCheckbox"] label {color:#eaf2ff;}
div[data-testid="stAlert"] {border-radius:12px;}
div[data-testid="stTabs"] button {color:#dce8ff;}
div[data-testid="stMetric"] {background:#1a274c;padding:12px;border-radius:12px;border:1px solid #2d467c;}
.bottom-note {text-align:center;color:#91a5ca;font-size:12px;margin-top:28px;padding:18px;border-top:1px solid #26365f;}
div[data-testid="stFileUploader"] {background:#172448;border:1px dashed #49639b;border-radius:12px;padding:10px;}
@media(max-width:640px) {
 .block-container {padding-left:.65rem;padding-right:.65rem;padding-top:.5rem;}
 .hero {padding:22px 16px;min-height:150px;}
 .service-art {height:92px;font-size:17px;}
 .service-body {padding:10px;}
 .service-name {font-size:14px;min-height:40px;}
 .price-now {font-size:18px;}
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000).hex()
    return salt, digest


def verify_password(password, salt, digest):
    return hash_password(password, salt)[1] == digest


def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS services(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, description TEXT,
            price INTEGER NOT NULL, old_price INTEGER NOT NULL DEFAULT 0,
            icon TEXT DEFAULT '🍈', banner TEXT DEFAULT '', active INTEGER DEFAULT 1)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_code TEXT UNIQUE NOT NULL,
            user_id INTEGER, customer_name TEXT NOT NULL, roblox_username TEXT NOT NULL,
            service_id INTEGER, service_name TEXT NOT NULL, details TEXT,
            amount INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'Chờ xác nhận',
            created_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS deposits(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            amount INTEGER NOT NULL, note TEXT, status TEXT NOT NULL DEFAULT 'Chờ xác nhận',
            created_at TEXT NOT NULL)""")
        # Tự động thêm các dịch vụ mới nếu chưa có trong database
        existing = {row["name"] for row in conn.execute("SELECT name FROM services").fetchall()}
        for n, d, p, o, i, b in DEFAULT_SERVICES:
            if n not in existing:
                conn.execute(
                    "INSERT INTO services(name,description,price,old_price,icon,banner) VALUES(?,?,?,?,?,?)",
                    (n, d, p, o, i, b)
                )


init_db()

# Upgrade older databases safely: add wallet balance to existing users.
with db() as conn:
    user_columns = [row["name"] for row in conn.execute("PRAGMA table_info(users)").fetchall()]
    if "balance" not in user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN balance INTEGER NOT NULL DEFAULT 0")


def money(value):
    return f"{int(value):,}".replace(",", ".") + " đ"


def get_services(active_only=True):
    with db() as conn:
        q = "SELECT * FROM services" + (" WHERE active=1" if active_only else "") + " ORDER BY id DESC"
        return conn.execute(q).fetchall()


def get_user(username):
    with db() as conn:
        return conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()


def create_order(customer, roblox, service, details):
    code = "BF" + datetime.now().strftime("%y%m%d") + secrets.token_hex(2).upper()
    with db() as conn:
        conn.execute("""INSERT INTO orders(order_code,user_id,customer_name,roblox_username,
            service_id,service_name,details,amount,status,created_at)
            VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (code, st.session_state.get("user_id"), customer, roblox, service["id"],
             service["name"], details, service["price"], "Chờ xác nhận",
             datetime.now().strftime("%d/%m/%Y %H:%M")))
    return code


def money_input(label, key, default=0):
    return st.number_input(label, min_value=0, value=int(default), step=1000, key=key)


# Session state
for key, value in {"user": None, "user_id": None, "page": "Trang chủ", "selected_service": None}.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Header
h1, h2 = st.columns([1.25, 1])
with h1:
    st.markdown('<div class="shop-header"><div class="brand">🍈 BLOX FRUITS <small>SHOP CÀY THUÊ UY TÍN</small></div></div>', unsafe_allow_html=True)
with h2:
    if st.session_state.user:
        st.markdown(f"<div style='text-align:right;padding:18px 4px;font-weight:800'>Xin chào, {st.session_state.user}</div>", unsafe_allow_html=True)
    else:
        if st.button("🚀 ĐĂNG KÝ / ĐĂNG NHẬP", key="top_auth"):
            st.session_state.page = "Tài khoản"
            st.rerun()

# Navigation
pages = ["Trang chủ", "Tìm kiếm", "Nạp tiền", "Tài khoản"]
nav_cols = st.columns(4)
for col, page, icon in zip(nav_cols, pages, ["⌂", "⌕", "▣", "♙"]):
    with col:
        if st.button(f"{icon}  {page}", key="nav_" + page):
            st.session_state.page = page
            st.rerun()

page = st.session_state.page

if page == "Trang chủ":
    st.markdown("""
    <div class="hero">
      <div class="tag">⚡ NHANH CHÓNG • AN TOÀN • GIÁ TỐT</div>
      <h1>BLOX FRUITS<br>SHOP CÀY THUÊ</h1>
      <p>Đặt dịch vụ cày thuê theo yêu cầu — theo dõi đơn hàng ngay trên shop.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="section-title">🔥 DANH MỤC DỊCH VỤ</div>', unsafe_allow_html=True)
    services = get_services()
    if not services:
        st.info("Shop hiện chưa có dịch vụ.")
    for start in range(0, len(services), 2):
        cols = st.columns(2)
        for col, service in zip(cols, services[start:start+2]):
            with col:
                art = service["banner"] or f'{service["icon"]}  {service["name"].upper()}'
                st.markdown(f"""
                <div class="service-card">
                  <div class="service-art">{art}</div>
                  <div class="service-body">
                    <div class="service-name">{service["name"]}</div>
                    <div class="service-desc">{service["description"] or ""}</div>
                    <div class="stock">● ĐANG NHẬN ĐƠN</div>
                    <div><span class="price-now">{money(service["price"])}</span>
                    <span class="price-old">{money(service["old_price"]) if service["old_price"] else ""}</span></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("⚡ ĐẶT DỊCH VỤ", key=f"order_{service['id']}", use_container_width=True):
                    st.session_state.selected_service = service["id"]
                    st.session_state.page = "Đặt đơn"
                    st.rerun()

elif page == "Tìm kiếm":
    st.markdown('<div class="section-title">⌕ TÌM KIẾM DỊCH VỤ</div>', unsafe_allow_html=True)
    query = st.text_input("Nhập tên dịch vụ", placeholder="Ví dụ: Farm Level, Beli...")
    services = get_services()
    filtered = [s for s in services if query.lower() in s["name"].lower()]
    if not filtered:
        st.info("Không tìm thấy dịch vụ phù hợp.")
    for s in filtered:
        with st.container(border=True):
            st.subheader(f'{s["icon"]} {s["name"]}')
            st.write(s["description"])
            st.markdown(f"**Giá: {money(s['price'])}**")
            if st.button("Đặt dịch vụ", key=f"search_order_{s['id']}"):
                st.session_state.selected_service = s["id"]
                st.session_state.page = "Đặt đơn"
                st.rerun()

elif page == "Đặt đơn":
    st.markdown('<div class="section-title">🛒 ĐẶT ĐƠN CÀY THUÊ</div>', unsafe_allow_html=True)
    services = get_services()
    if not services:
        st.warning("Chưa có dịch vụ đang mở.")
    else:
        # Dùng id + label để tránh TypeError (sqlite3.Row không pickle được)
        service_map = {s["id"]: s for s in services}
        options = [s["id"] for s in services]
        labels = {s["id"]: f'{s["name"]} — {money(s["price"])}' for s in services}

        selected_id = st.session_state.selected_service
        if selected_id not in options:
            selected_id = options[0]

        chosen_id = st.selectbox(
            "Chọn dịch vụ",
            options,
            index=options.index(selected_id),
            format_func=lambda x: labels.get(x, str(x))
        )
        selected = service_map[chosen_id]

        st.info(f"**{selected['name']}** · {selected['description']} · Giá: **{money(selected['price'])}**")
        with st.form("order_form"):
            customer = st.text_input("Tên liên hệ", value=st.session_state.user or "", placeholder="Tên của bạn")
            roblox = st.text_input("Tên người dùng Roblox", placeholder="Nhập username Roblox")
            details = st.text_area("Yêu cầu chi tiết", placeholder="Ví dụ: level hiện tại, level muốn đạt, Sea, thời gian mong muốn...")
            st.caption("Không nhập mật khẩu Roblox, mã xác minh hoặc cookie tài khoản vào biểu mẫu.")
            submitted = st.form_submit_button("XÁC NHẬN ĐẶT ĐƠN")
            if submitted:
                if not customer.strip() or not roblox.strip():
                    st.error("Vui lòng nhập tên liên hệ và username Roblox.")
                else:
                    code = create_order(customer.strip(), roblox.strip(), selected, details.strip())
                    st.success(f"Đã tạo đơn {code}. Hãy lưu mã này để tra cứu với Admin.")
                    st.session_state.last_order = code

elif page == "Nạp tiền":
    st.markdown('<div class="section-title">💳 NẠP TIỀN</div>', unsafe_allow_html=True)
    st.info("Đây là mẫu nạp tiền thủ công. Admin cần xác nhận giao dịch trước khi cộng số dư.")
    st.markdown("**Thông tin chuyển khoản**  \nNgân hàng: `ĐIỀN TÊN NGÂN HÀNG`  \nChủ tài khoản: `ĐIỀN TÊN CHỦ TK`  \nSố tài khoản: `ĐIỀN SỐ TÀI KHOẢN`  \nNội dung: `USERNAME + NAPTIEN`")
    if not st.session_state.user:
        st.warning("Đăng nhập để gửi yêu cầu nạp tiền.")
    else:
        with db() as conn:
            wallet = conn.execute("SELECT balance FROM users WHERE id=?", (st.session_state.user_id,)).fetchone()
        st.metric("SỐ DƯ VÍ", money(wallet["balance"] if wallet else 0))
        with st.form("deposit_form"):
            amount = st.number_input("Số tiền muốn nạp (VNĐ)", min_value=10000, step=10000, value=50000)
            note = st.text_input("Mã giao dịch / ghi chú")
            ok = st.form_submit_button("GỬI YÊU CẦU NẠP")
            if ok:
                with db() as conn:
                    conn.execute("INSERT INTO deposits(user_id,amount,note,status,created_at) VALUES(?,?,?,?,?)",
                                 (st.session_state.user_id, amount, note, "Chờ xác nhận", datetime.now().strftime("%d/%m/%Y %H:%M")))
                st.success("Đã gửi yêu cầu. Vui lòng chờ Admin xác nhận.")

elif page == "Tài khoản":
    st.markdown('<div class="section-title">👤 TÀI KHOẢN</div>', unsafe_allow_html=True)
    if st.session_state.user:
        st.success(f"Đang đăng nhập: {st.session_state.user}")
        with db() as conn:
            wallet = conn.execute("SELECT balance FROM users WHERE id=?", (st.session_state.user_id,)).fetchone()
        st.metric("SỐ DƯ TÀI KHOẢN", money(wallet["balance"] if wallet else 0))
        c1, c2 = st.columns(2)
        with c1:
            if st.button("ĐĂNG XUẤT"):
                st.session_state.user = None
                st.session_state.user_id = None
                st.rerun()
        with c2:
            if st.button("XEM ĐƠN HÀNG"):
                st.session_state.page = "Đơn hàng"
                st.rerun()
        with db() as conn:
            orders = conn.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (st.session_state.user_id,)).fetchall()
        st.markdown("### Lịch sử đơn hàng")
        if orders:
            for o in orders:
                with st.container(border=True):
                    st.write(f"**{o['order_code']}** · {o['service_name']}")
                    st.write(f"{money(o['amount'])} · {o['status']} · {o['created_at']}")
        else:
            st.caption("Bạn chưa có đơn hàng gắn với tài khoản này.")
        with db() as conn:
            deposit_history = conn.execute("SELECT * FROM deposits WHERE user_id=? ORDER BY id DESC", (st.session_state.user_id,)).fetchall()
        st.markdown("### Lịch sử nạp tiền")
        if deposit_history:
            for d in deposit_history:
                st.write(f"{money(d['amount'])} · {d['status']} · {d['created_at']}")
        else:
            st.caption("Chưa có giao dịch nạp tiền.")
    else:
        tab1, tab2 = st.tabs(["Đăng nhập", "Đăng ký"])
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Tên đăng nhập", key="login_user")
                password = st.text_input("Mật khẩu", type="password", key="login_pass")
                go = st.form_submit_button("ĐĂNG NHẬP")
                if go:
                    user = get_user(username.strip())
                    if user and verify_password(password, user["salt"], user["password_hash"]):
                        st.session_state.user = user["username"]
                        st.session_state.user_id = user["id"]
                        st.success("Đăng nhập thành công.")
                        st.rerun()
                    else:
                        st.error("Tên đăng nhập hoặc mật khẩu không đúng.")
        with tab2:
            with st.form("register_form"):
                new_user = st.text_input("Tên đăng nhập", key="reg_user")
                p1 = st.text_input("Mật khẩu", type="password", key="reg_pass")
                p2 = st.text_input("Nhập lại mật khẩu", type="password", key="reg_pass2")
                go = st.form_submit_button("TẠO TÀI KHOẢN")
                if go:
                    if len(new_user.strip()) < 3 or len(p1) < 6:
                        st.error("Tên đăng nhập cần ít nhất 3 ký tự, mật khẩu ít nhất 6 ký tự.")
                    elif p1 != p2:
                        st.error("Mật khẩu nhập lại không khớp.")
                    else:
                        salt, digest = hash_password(p1)
                        try:
                            with db() as conn:
                                conn.execute("INSERT INTO users(username,salt,password_hash,created_at) VALUES(?,?,?,?)",
                                             (new_user.strip(), salt, digest, datetime.now().strftime("%d/%m/%Y %H:%M")))
                            st.success("Tạo tài khoản thành công. Hãy đăng nhập.")
                        except sqlite3.IntegrityError:
                            st.error("Tên đăng nhập đã tồn tại.")

elif page == "Đơn hàng":
    st.markdown('<div class="section-title">📦 TRA CỨU ĐƠN HÀNG</div>', unsafe_allow_html=True)
    code = st.text_input("Nhập mã đơn", value=st.session_state.get("last_order", ""))
    if st.button("TRA CỨU"):
        with db() as conn:
            order = conn.execute("SELECT * FROM orders WHERE order_code=?", (code.strip().upper(),)).fetchone()
        if order:
            st.success(f"{order['order_code']} — {order['status']}")
            st.write(f"Dịch vụ: {order['service_name']}")
            st.write(f"Username Roblox: {order['roblox_username']}")
            st.write(f"Giá: {money(order['amount'])}")
            st.write(f"Ngày tạo: {order['created_at']}")
        else:
            st.error("Không tìm thấy mã đơn.")

elif page == "Admin":
    st.markdown('<div class="section-title">🛠️ QUẢN TRỊ SHOP</div>', unsafe_allow_html=True)
    if not st.session_state.get("is_admin"):
        with st.form("admin_login"):
            au = st.text_input("Admin username")
            ap = st.text_input("Admin password", type="password")
            ok = st.form_submit_button("ĐĂNG NHẬP ADMIN")
            if ok:
                if au == ADMIN_USER and ap == ADMIN_PASSWORD:
                    st.session_state.is_admin = True
                    st.rerun()
                else:
                    st.error("Thông tin admin không đúng.")
    else:
        if st.button("ĐĂNG XUẤT ADMIN"):
            st.session_state.is_admin = False
            st.rerun()
        tab_orders, tab_services, tab_deposits = st.tabs(["Đơn hàng", "Dịch vụ", "Nạp tiền"])
        with tab_orders:
            with db() as conn:
                orders = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
            if not orders:
                st.info("Chưa có đơn hàng.")
            for o in orders:
                with st.container(border=True):
                    st.write(f"**{o['order_code']}** · {o['service_name']} · {money(o['amount'])}")
                    st.write(f"Khách: {o['customer_name']} · Roblox: {o['roblox_username']}")
                    st.write(f"Yêu cầu: {o['details'] or 'Không có'} · {o['created_at']}")
                    status = st.selectbox("Trạng thái", ["Chờ xác nhận", "Đã xác nhận", "Đang thực hiện", "Hoàn thành", "Đã hủy"],
                                          index=["Chờ xác nhận", "Đã xác nhận", "Đang thực hiện", "Hoàn thành", "Đã hủy"].index(o["status"]) if o["status"] in ["Chờ xác nhận", "Đã xác nhận", "Đang thực hiện", "Hoàn thành", "Đã hủy"] else 0,
                                          key=f"status_{o['id']}")
                    if st.button("CẬP NHẬT", key=f"update_{o['id']}"):
                        with db() as conn:
                            conn.execute("UPDATE orders SET status=? WHERE id=?", (status, o["id"]))
                        st.success("Đã cập nhật.")
                        st.rerun()
        with tab_services:
            st.markdown("#### Thêm dịch vụ")
            with st.form("add_service"):
                name = st.text_input("Tên dịch vụ")
                desc = st.text_input("Mô tả")
                price = st.number_input("Giá bán (VNĐ)", min_value=0, step=1000)
                old = st.number_input("Giá gốc (VNĐ)", min_value=0, step=1000)
                icon = st.text_input("Biểu tượng", value="🍈")
                banner = st.text_input("Chữ trên banner", value="DỊCH VỤ BLOX FRUITS")
                add = st.form_submit_button("THÊM DỊCH VỤ")
                if add:
                    if name.strip():
                        with db() as conn:
                            conn.execute("INSERT INTO services(name,description,price,old_price,icon,banner) VALUES(?,?,?,?,?,?)",
                                         (name.strip(), desc.strip(), int(price), int(old), icon, banner))
                        st.success("Đã thêm dịch vụ.")
                        st.rerun()
                    else:
                        st.error("Nhập tên dịch vụ.")
            st.markdown("#### Danh sách dịch vụ")
            for s in get_services(active_only=False):
                with st.container(border=True):
                    st.write(f"**{s['name']}** · {money(s['price'])}")
                    e1, e2, e3 = st.columns([2, 1, 1])
                    with e1:
                        new_price = st.number_input("Giá mới", min_value=0, value=int(s["price"]), step=1000, key=f"price_{s['id']}")
                    with e2:
                        if st.button("LƯU GIÁ", key=f"save_price_{s['id']}"):
                            with db() as conn:
                                conn.execute("UPDATE services SET price=? WHERE id=?", (int(new_price), s["id"]))
                            st.success("Đã lưu giá.")
                            st.rerun()
                    with e3:
                        if st.button("XÓA", key=f"del_service_{s['id']}"):
                            with db() as conn:
                                conn.execute("DELETE FROM services WHERE id=?", (s["id"],))
                            st.rerun()
        with tab_deposits:
            with db() as conn:
                totals = conn.execute("SELECT COALESCE(SUM(amount),0) AS total, COUNT(*) AS count FROM deposits WHERE status='Đã xác nhận'").fetchone()
                deposits = conn.execute("SELECT deposits.*, users.username FROM deposits JOIN users ON users.id=deposits.user_id ORDER BY deposits.id DESC").fetchall()
            st.metric("TỔNG TIỀN NẠP ĐÃ XÁC NHẬN", money(totals["total"]))
            st.caption(f"Số giao dịch đã xác nhận: {totals['count']}")
            if not deposits:
                st.info("Chưa có yêu cầu nạp tiền.")
            for d in deposits:
                with st.container(border=True):
                    st.write(f"**{d['username']}** · {money(d['amount'])} · {d['status']}")
                    st.caption(f"{d['note'] or ''} · {d['created_at']}")
                    if d["status"] == "Chờ xác nhận":
                        if st.button("XÁC NHẬN ĐÃ NHẬN TIỀN + CỘNG VÍ", key=f"dep_{d['id']}"):
                            with db() as conn:
                                current = conn.execute("SELECT status, user_id, amount FROM deposits WHERE id=?", (d["id"],)).fetchone()
                                if current and current["status"] == "Chờ xác nhận":
                                    conn.execute("UPDATE deposits SET status='Đã xác nhận' WHERE id=?", (d["id"],))
                                    conn.execute("UPDATE users SET balance=balance+? WHERE id=?", (current["amount"], current["user_id"]))
                            st.success("Đã xác nhận và cộng tiền vào ví khách hàng.")
                            st.rerun()
                    else:
                        st.caption("Giao dịch đã được xử lý; không thể cộng tiền lần nữa.")

# Footer / quick links
st.markdown('<div class="bottom-note">🍈 BLOX FRUITS BOOST SHOP · Hỗ trợ khách hàng · Giao dịch minh bạch</div>', unsafe_allow_html=True)
with st.expander("🔐 Khu vực quản trị"):
    if st.button("Mở trang Admin"):
        st.session_state.page = "Admin"
        st.rerun()
    st.caption("Tài khoản mẫu: admin · Mật khẩu mặc định: Admin@12345 — hãy đổi trong mã nguồn trước khi triển khai công khai.")

st.caption("Lưu ý: Đây là bản mẫu quản lý đơn dịch vụ. Không thu thập mật khẩu Roblox, cookie hoặc mã xác minh của khách.")
