from datetime import date, time as dtime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from urllib.parse import parse_qs, urlparse

import streamlit as st

from auth import authenticate_user, register_user
from data import (
    CITIES,
    DB_CONFIG,
    DEFAULT_CITY,
    add_custom_stop,
    get_affordable_stops,
    get_city_presets,
    get_city_stops,
    is_db_available,
    load_custom_stops,
    reset_custom_stops,
)
from models import FreeStop, Friend, Stop
from pdf_export import generate_trip_pdf
from planner import (
    TRIP_VIBES,
    TripConflictError,
    build_whatsapp_invite,
    generate_best_plans,
    pick_surprise_plan,
)
from saved_trips import (
    delete_user_trip,
    format_trips_for_frontend,
    get_user_trips,
    rebuild_trip_for_pdf,
    save_trip_payload_from_api,
    save_user_trip,
)


# --- Embedded JSON API Server for BudgetSafar_front (No extra PHP files!) ---
class _BudgetSafarAPIHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # Keep Streamlit console clean

    def _send_json(self, payload: dict, status: int = 200):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(raw)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def do_OPTIONS(self):
        self._send_json({}, 204)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path == "/api/status":
            online = is_db_available()
            self._send_json({"ok": online, "dbOnline": online, "database": DB_CONFIG["database"]})
            return
        if parsed.path == "/api/trips":
            username = (qs.get("username", [""])[0]).strip().lower()
            if not username:
                self._send_json({"ok": False, "message": "Missing username."}, 400)
                return
            trips = format_trips_for_frontend(get_user_trips(username))
            self._send_json({"ok": True, "trips": trips})
            return
        if parsed.path == "/api/stops":
            city = (qs.get("city", [DEFAULT_CITY])[0]).strip()
            base_count = len(get_city_stops(city))
            stops = [
                {
                    "id": s.stop_id,
                    "name": s.name,
                    "cost": int(s.cost),
                    "durationHrs": float(s.duration_hrs),
                    "slot": s.time_slot,
                    "category": s.category,
                    "emoji": s.emoji,
                    "rating": float(s.rating),
                    "vibe": s.vibe,
                    "isCustom": True,
                }
                for s in load_custom_stops(city, base_count)
            ]
            self._send_json({"ok": True, "stops": stops})
            return
        self._send_json({"ok": False, "message": "Not found."}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        body = self._read_body()
        if parsed.path == "/api/auth/login":
            ok, user_data, msg = authenticate_user(body.get("username", ""), body.get("password", ""))
            if not ok:
                self._send_json({"ok": False, "message": msg}, 401)
                return
            self._send_json({
                "ok": True,
                "message": msg,
                "user": {
                    "id": user_data.get("id"),
                    "username": user_data["username"],
                    "fullName": user_data["full_name"],
                },
            })
            return
        if parsed.path == "/api/auth/register":
            ok, msg = register_user(
                body.get("fullName", ""),
                body.get("username", ""),
                body.get("password", ""),
                body.get("confirmPassword", ""),
            )
            self._send_json({"ok": ok, "message": msg}, 201 if ok else 400)
            return
        if parsed.path == "/api/trips":
            username = str(body.get("username", "")).strip().lower()
            plan = body.get("plan")
            meta = body.get("meta")
            if not username or not isinstance(plan, dict) or not isinstance(meta, dict):
                self._send_json({"ok": False, "message": "Invalid trip payload."}, 400)
                return
            entry = save_trip_payload_from_api(username, str(body.get("label", "")), plan, meta)
            self._send_json({"ok": True, "id": entry["id"], "label": entry["label"]}, 201)
            return
        if parsed.path == "/api/stops":
            city = str(body.get("city", DEFAULT_CITY)).strip()
            username = str(body.get("username", "")).strip().lower()
            name = str(body.get("name", "")).strip()
            cost = max(0, int(body.get("cost", 0) or 0))
            dur = max(0.5, float(body.get("durationHrs", 1.5) or 1.5))
            slot = str(body.get("slot", "Afternoon"))
            category = str(body.get("category", "Fun"))
            emoji = str(body.get("emoji", "📍"))
            vibe = str(body.get("vibe", "Custom squad pick"))
            if not name:
                self._send_json({"ok": False, "message": "Spot name is required."}, 400)
                return
            next_id = len(get_city_stops(city)) + len(load_custom_stops(city))
            spot = (
                FreeStop(next_id, name, dur, slot, category=category, emoji=emoji, vibe=vibe)
                if cost == 0
                else Stop(next_id, name, cost, dur, slot, category=category, emoji=emoji, rating=4.5, vibe=vibe)
            )
            saved, msg = add_custom_stop(city, username, spot)
            self._send_json({"ok": saved, "message": msg}, 201 if saved else 409)
            return
        self._send_json({"ok": False, "message": "Not found."}, 404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path == "/api/trips":
            username = (qs.get("username", [""])[0]).strip().lower()
            trip_id = (qs.get("id", [""])[0]).strip()
            deleted = delete_user_trip(username, trip_id) if (username and trip_id) else False
            self._send_json({"ok": True, "deleted": deleted})
            return
        if parsed.path == "/api/stops":
            city = (qs.get("city", [""])[0]).strip()
            ok = reset_custom_stops(city) if city else False
            self._send_json({"ok": ok})
            return
        self._send_json({"ok": False, "message": "Not found."}, 404)


@st.cache_resource
def _start_frontend_api_server(port: int = 8502) -> bool:
    """Starts the local JSON API server once so BudgetSafar_front shares XAMPP MySQL."""
    is_db_available()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), _BudgetSafarAPIHandler)
    except OSError:
        return False  # Already running on this port
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return True


_start_frontend_api_server()

# --- Page Setup ---
st.set_page_config(page_title="BudgetSafar — Group Trip Planner", page_icon="✈️", layout="wide")

# --- MakeMyTrip-Inspired Theme CSS (syllabus-clean Streamlit styling) ---
st.markdown(
    """
    <style>
    /* Signature MakeMyTrip Navy Hero Header */
    .mmt-hero {
        background: linear-gradient(135deg, #051322 0%, #0B2545 55%, #15457B 100%);
        padding: 1.35rem 2rem 1.45rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        margin-bottom: 1rem;
        box-shadow: 0 10px 28px rgba(5, 19, 34, 0.28);
    }
    .mmt-top {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.8rem;
        margin-bottom: 0.65rem;
    }
    .mmt-logo {
        font-size: 1.65rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .mmt-my {
        display: inline-block;
        background: #EB2026;
        color: #FFFFFF;
        font-style: italic;
        font-weight: 800;
        padding: 0.02rem 0.42rem 0.08rem 0.36rem;
        border-radius: 6px;
        margin: 0 0.14rem;
        font-size: 1.45rem;
    }
    .mmt-nav-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
    }
    .mmt-nav-pill {
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #E2E8F0;
        padding: 0.26rem 0.72rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .mmt-nav-pill-active {
        background: #008CFF;
        border-color: #53B2FE;
        color: #FFFFFF;
    }
    .mmt-headline {
        font-size: 1.38rem;
        font-weight: 700;
        margin: 0 0 0.2rem 0;
        color: #FFFFFF;
    }
    .mmt-sub {
        font-size: 0.92rem;
        color: #CBD5E1;
        margin: 0;
    }

    /* MakeMyTrip-style Search Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(93deg, #53B2FE 0%, #065AF3 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 999px !important;
        font-weight: 800 !important;
        letter-spacing: 0.04em !important;
        text-transform: uppercase !important;
        padding: 0.62rem 1.4rem !important;
        box-shadow: 0 6px 18px rgba(6, 90, 243, 0.30) !important;
    }
    div.stButton > button[kind="primary"]:hover {
        filter: brightness(1.06) !important;
    }

    /* Package Card Header & Route Strip (MMT flight/holiday card look) */
    .pkg-header {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.6rem;
        border-bottom: 1px solid rgba(148, 163, 184, 0.28);
        padding-bottom: 0.6rem;
        margin-bottom: 0.75rem;
    }
    .pkg-tag {
        display: inline-block;
        background: #0B2545;
        color: #FFFFFF;
        font-size: 0.70rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 0.22rem 0.65rem;
        border-radius: 4px;
        margin-right: 0.5rem;
    }
    .pkg-tag-blue {
        background: #065AF3;
    }
    .pkg-title {
        font-size: 1.2rem;
        font-weight: 800;
        display: inline;
        vertical-align: middle;
    }
    .pkg-price-box {
        text-align: right;
    }
    .pkg-price {
        font-size: 1.55rem;
        font-weight: 800;
        color: #008CFF;
        line-height: 1.1;
    }
    .pkg-price-sub {
        font-size: 0.76rem;
        opacity: 0.78;
    }
    .mmt-badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.42rem;
        margin: 0.35rem 0 0.7rem 0;
    }
    .mmt-badge {
        font-size: 0.76rem;
        font-weight: 700;
        padding: 0.2rem 0.62rem;
        border-radius: 999px;
        background: rgba(0, 140, 255, 0.12);
        border: 1px solid rgba(0, 140, 255, 0.34);
        color: #065AF3;
    }
    .mmt-badge-gold {
        background: rgba(245, 158, 11, 0.15);
        border-color: rgba(245, 158, 11, 0.42);
        color: #B45309;
    }

    /* Flight/Package Horizontal Route Strip */
    .route-strip {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.45rem;
        margin: 0.65rem 0 0.85rem 0;
    }
    .leg-card {
        background: #FFFFFF;
        color: #0F172A;
        border: 1px solid #DBEAFE;
        border-left: 4px solid #008CFF;
        border-radius: 10px;
        padding: 0.52rem 0.8rem;
        min-width: 158px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .leg-time {
        font-size: 0.73rem;
        font-weight: 800;
        color: #065AF3;
        margin-bottom: 0.12rem;
    }
    .leg-name {
        font-size: 0.94rem;
        font-weight: 800;
        color: #0B2545;
    }
    .leg-meta {
        font-size: 0.76rem;
        color: #475569;
    }
    .leg-connector {
        font-size: 0.75rem;
        font-weight: 700;
        color: #0B2545;
        background: #EFF6FF;
        border: 1px dashed #60A5FA;
        border-radius: 999px;
        padding: 0.18rem 0.55rem;
    }

    /* Compact Destination Spot Card */
    .spot-mini {
        background: #FFFFFF;
        color: #0F172A;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #008CFF;
        border-radius: 10px;
        padding: 0.68rem 0.82rem;
        margin-bottom: 0.62rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .spot-mini-morning { border-top-color: #F59E0B; }
    .spot-mini-afternoon { border-top-color: #0EA5E9; }
    .spot-mini-evening { border-top-color: #6366F1; }
    .spot-slot-tag {
        display: inline-block;
        padding: 0.1rem 0.44rem;
        border-radius: 999px;
        font-size: 0.66rem;
        font-weight: 800;
        margin-right: 0.25rem;
    }
    .spot-slot-tag-morning { background: #FEF3C7; color: #B45309; }
    .spot-slot-tag-afternoon { background: #E0F2FE; color: #0369A1; }
    .spot-slot-tag-evening { background: #EDE9FE; color: #5B21B6; }
    .spot-mini-name {
        font-weight: 800;
        font-size: 0.90rem;
        color: #0B2545;
    }
    .spot-mini-meta {
        font-size: 0.76rem;
        color: #334155;
        margin-top: 0.24rem;
    }
    .spot-mini-sub {
        font-size: 0.73rem;
        color: #64748B;
        margin-top: 0.16rem;
    }
    .search-label {
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #065AF3;
        margin-bottom: 0.15rem;
    }
    .summary-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 1.4rem;
        background: #0B2545;
        color: #FFFFFF;
        padding: 0.85rem 1.35rem;
        border-radius: 12px;
        margin: 0.5rem 0 1rem 0;
    }
    .sum-item {
        display: flex;
        flex-direction: column;
    }
    .sum-label {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #93C5FD;
    }
    .sum-value {
        font-size: 1.05rem;
        font-weight: 800;
        color: #FFFFFF;
    }
    .login-banner {
        background: linear-gradient(135deg, #051322 0%, #0B2545 60%, #15457B 100%);
        color: #FFFFFF;
        border-radius: 16px;
        padding: 1.65rem 1.8rem;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 10px 28px rgba(5, 19, 34, 0.25);
    }
    .login-sub {
        color: #CBD5E1;
        font-size: 0.92rem;
        margin-top: 0.35rem;
    }
    .user-chip {
        background: #0B2545;
        color: #FFFFFF;
        border-radius: 10px;
        padding: 0.55rem 0.85rem;
        margin-bottom: 0.5rem;
        font-size: 0.86rem;
    }
    .user-chip-sub {
        color: #93C5FD;
        font-size: 0.74rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session State: Auth ---
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "current_user" not in st.session_state:
    st.session_state["current_user"] = None

# --- Login / Sign Up Gate ---
if not st.session_state["logged_in"]:
    _, center_col, _ = st.columns([1, 1.35, 1])
    with center_col:
        st.markdown(
            """
            <div class="login-banner">
                <div class="mmt-logo" style="font-size:2rem;">Budget<span class="mmt-my" style="font-size:1.7rem;">Safar</span></div>
                <div class="login-sub">Sign in to plan conflict-free group outings &amp; download PDF vouchers</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            auth_mode = st.radio(
                "Account Action",
                options=["🔑 Login", "📝 Sign Up"],
                horizontal=True,
                label_visibility="collapsed",
            )

            if auth_mode == "🔑 Login":
                with st.form("login_form"):
                    login_user = st.text_input("Username", placeholder="Enter your username")
                    login_pass = st.text_input("Password", type="password", placeholder="Enter your password")
                    login_submit = st.form_submit_button("LOGIN", type="primary", use_container_width=True)

                if login_submit:
                    ok, user_data, msg = authenticate_user(login_user, login_pass)
                    if ok:
                        st.session_state["logged_in"] = True
                        st.session_state["current_user"] = user_data
                        st.session_state["name_0"] = user_data["full_name"]
                        st.rerun()
                    else:
                        st.error(f"⚠️ {msg}")

                st.info("Demo account — Username: **`demo`** | Password: **`demo123`**")
            else:
                with st.form("signup_form"):
                    reg_name = st.text_input("Full Name", placeholder="e.g. Aarav Sharma")
                    reg_user = st.text_input("Username", placeholder="e.g. aarav24 (min 3 chars, no spaces)")
                    reg_pass = st.text_input("Password", type="password", placeholder="Min 4 characters")
                    reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")
                    reg_submit = st.form_submit_button("CREATE ACCOUNT", type="primary", use_container_width=True)

                if reg_submit:
                    ok, msg = register_user(reg_name, reg_user, reg_pass, reg_confirm)
                    if ok:
                        st.success(f"✅ {msg}")
                    else:
                        st.error(f"⚠️ {msg}")

    st.stop()

# --- MakeMyTrip-Style Navy Header Bar ---
total_spots_all = sum(len(get_city_stops(c)) for c in CITIES)
st.markdown(
    f"""
    <div class="mmt-hero">
        <div class="mmt-top">
            <div class="mmt-logo">Budget<span class="mmt-my">Safar</span></div>
            <div class="mmt-nav-pills">
                <span class="mmt-nav-pill mmt-nav-pill-active">🧭 {len(CITIES)} Cities • {total_spots_all} Spots</span>
                <span class="mmt-nav-pill">🕒 Day Itineraries</span>
                <span class="mmt-nav-pill">👥 Group Plans</span>
                <span class="mmt-nav-pill">📄 PDF Voucher</span>
            </div>
        </div>
        <div class="mmt-headline">Plan Conflict-Free Group Outings — Just Like Booking a Trip</div>
        <p class="mmt-sub">Choose your city, date, squad members, free time slots, and vibe to get instant custom outing packages with equal bill split &amp; downloadable PDF vouchers.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Session State Setup ---
if "custom_stops" not in st.session_state:
    st.session_state["custom_stops"] = []
if "active_city" not in st.session_state:
    st.session_state["active_city"] = DEFAULT_CITY
if "active_preset" not in st.session_state:
    st.session_state["active_preset"] = "Custom"
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None
if "surprise_plan" not in st.session_state:
    st.session_state["surprise_plan"] = None
if "num_friends_ctrl" not in st.session_state:
    st.session_state["num_friends_ctrl"] = 3
if "city_ctrl" not in st.session_state:
    st.session_state["city_ctrl"] = DEFAULT_CITY
if "preset_ctrl" not in st.session_state:
    st.session_state["preset_ctrl"] = "Custom"

# Handle city change before building multiselect options
selected_city = st.session_state["city_ctrl"]
city_presets = get_city_presets(selected_city)
city_default_stops = get_city_stops(selected_city)
if selected_city != st.session_state["active_city"]:
    st.session_state["active_city"] = selected_city
    st.session_state["custom_stops"] = load_custom_stops(selected_city, len(city_default_stops))
    st.session_state["custom_stops_loaded_city"] = selected_city
    st.session_state["last_result"] = None
    st.session_state["surprise_plan"] = None
    valid_names = {s.name for s in city_default_stops + st.session_state["custom_stops"]}
    for i in range(9):
        k = f"must_{i}"
        if k in st.session_state:
            st.session_state[k] = [m for m in st.session_state[k] if m in valid_names]
    # Re-apply active preset for the newly chosen city
    preset_friends = city_presets.get(st.session_state["active_preset"])
    if preset_friends:
        st.session_state["num_friends_ctrl"] = len(preset_friends)
        for i, pf in enumerate(preset_friends):
            st.session_state[f"name_{i}"] = pf["name"]
            st.session_state[f"budget_{i}"] = pf["budget"]
            st.session_state[f"slots_{i}"] = pf["slots"]
            st.session_state[f"must_{i}"] = [m for m in pf["must_do"] if m in valid_names]
elif st.session_state.get("custom_stops_loaded_city") != selected_city:
    st.session_state["custom_stops"] = load_custom_stops(selected_city, len(city_default_stops))
    st.session_state["custom_stops_loaded_city"] = selected_city

ALL_STOPS = city_default_stops + st.session_state["custom_stops"]
ALL_STOP_NAMES = [s.name for s in ALL_STOPS]
ALL_SLOTS = ["Morning", "Afternoon", "Evening"]
ALL_CATEGORIES = sorted(list({s.category for s in ALL_STOPS}))

# --- Sidebar: Account + Quick Presets & Custom Spot Creator ---
curr_user = st.session_state.get("current_user") or {"username": "guest", "full_name": "Traveller"}
db_online = is_db_available()
db_badge_txt = "🟢 MySQL Connected (XAMPP)" if db_online else "🟠 Local JSON (MySQL offline)"
st.sidebar.markdown(
    f"""
    <div class="user-chip">
        <div><b>👤 {curr_user['full_name']}</b></div>
        <div class="user-chip-sub">@{curr_user['username']} • {db_badge_txt}</div>
    </div>
    """,
    unsafe_allow_html=True,
)
if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state["logged_in"] = False
    st.session_state["current_user"] = None
    st.session_state["last_result"] = None
    st.session_state["surprise_plan"] = None
    st.rerun()

# --- Sidebar: My Saved Trips (per logged-in user) ---
saved_list = get_user_trips(curr_user["username"])
with st.sidebar.expander(f"💾 My Saved Trips ({len(saved_list)})", expanded=False):
    if not saved_list:
        st.caption("No saved trips yet. Click **Save** on any package card!")
    else:
        for st_entry in saved_list:
            st.markdown(
                f"**{st_entry['label']}**  \n"
                f"<span style='font-size:0.78rem;opacity:0.8;'>"
                f"{st_entry['trip_date']} • ₹{st_entry['total_cost']}/person • {len(st_entry['friends'])} friends"
                f"</span>",
                unsafe_allow_html=True,
            )
            sc_dl, sc_del = st.columns([1.4, 1])
            with sc_dl:
                rb_plan, rb_friends, rb_time = rebuild_trip_for_pdf(st_entry)
                rb_pdf = generate_trip_pdf(
                    rb_plan,
                    rb_friends,
                    rank=1,
                    trip_date=st_entry["trip_date"],
                    start_time_obj=rb_time,
                    group_budget=st_entry.get("group_budget", 0),
                    subtitle_label=f"{st_entry['city']} • {st_entry['vibe_title']}",
                )
                st.download_button(
                    label="📄 PDF",
                    data=rb_pdf,
                    file_name=f"saved_{st_entry['id']}.pdf",
                    mime="application/pdf",
                    key=f"saved_dl_{st_entry['id']}",
                    use_container_width=True,
                )
            with sc_del:
                if st.button("🗑️ Delete", key=f"saved_del_{st_entry['id']}", use_container_width=True):
                    delete_user_trip(curr_user["username"], st_entry["id"])
                    st.rerun()
            st.markdown("---")

st.sidebar.markdown("---")
st.sidebar.header("🧳 Trip Options")

selected_preset = st.sidebar.selectbox(
    "Quick Demo Preset",
    options=list(city_presets.keys()),
    key="preset_ctrl",
)

if selected_preset != st.session_state["active_preset"]:
    st.session_state["active_preset"] = selected_preset
    preset_friends = city_presets.get(selected_preset)
    if preset_friends:
        st.session_state["num_friends_ctrl"] = len(preset_friends)
        for i, pf in enumerate(preset_friends):
            st.session_state[f"name_{i}"] = pf["name"]
            st.session_state[f"budget_{i}"] = pf["budget"]
            st.session_state[f"slots_{i}"] = pf["slots"]
            st.session_state[f"must_{i}"] = [m for m in pf["must_do"] if m in ALL_STOP_NAMES]
        st.session_state["last_result"] = None
        st.session_state["surprise_plan"] = None

selected_categories = st.sidebar.multiselect("Filter Categories", options=ALL_CATEGORIES, default=ALL_CATEGORIES)
group_discount = st.sidebar.checkbox("10% Group Discount (4+ friends)", value=True)

st.sidebar.markdown("---")
with st.sidebar.expander("➕ Add Custom Destination"):
    new_name = st.text_input("Spot Name", placeholder="e.g. Rooftop Cricket", key="new_spot_name")
    new_cost = st.number_input("Cost per Person (₹)", min_value=0, max_value=2000, value=200, step=50, key="new_spot_cost")
    new_dur = st.slider("Duration (hrs)", min_value=0.5, max_value=4.0, value=1.5, step=0.5, key="new_spot_dur")
    new_slot = st.selectbox("Time Slot", options=ALL_SLOTS, key="new_spot_slot")
    new_cat = st.selectbox("Category", options=["Food", "Outdoors", "Entertainment", "Gaming", "Culture"], key="new_spot_cat")
    if st.button("Add Destination", key="add_spot_btn"):
        clean = new_name.strip()
        if not clean:
            st.warning("Enter a spot name first.")
        elif any(s.name.lower() == clean.lower() for s in ALL_STOPS):
            st.warning("That destination already exists!")
        else:
            next_id = len(ALL_STOPS)
            emoji_map = {"Food": "🍽️", "Outdoors": "🌿", "Entertainment": "🎉", "Gaming": "🎮", "Culture": "🎨"}
            if new_cost == 0:
                spot = FreeStop(next_id, clean, new_dur, new_slot, category=new_cat, emoji=emoji_map[new_cat], vibe="Custom free spot")
            else:
                spot = Stop(next_id, clean, int(new_cost), new_dur, new_slot, category=new_cat, emoji=emoji_map[new_cat], rating=4.5, vibe="Custom squad pick")
            _, db_msg = add_custom_stop(selected_city, curr_user["username"], spot)
            st.session_state["custom_stops"].append(spot)
            st.success(f"Added {spot.emoji} {spot.name}! ({db_msg})")
            st.rerun()

if st.session_state["custom_stops"]:
    if st.sidebar.button("Reset Custom Destinations"):
        reset_custom_stops(selected_city)
        st.session_state["custom_stops"] = []
        st.rerun()

# --- MakeMyTrip-Style Booking Search Box ---
with st.container(border=True):
    st.markdown('<div class="search-label">STEP 1 • SELECT OUTING VIBE</div>', unsafe_allow_html=True)
    vibe_options = list(TRIP_VIBES.keys())
    selected_vibe = st.radio(
        "Vibe",
        options=vibe_options,
        format_func=lambda v: f"{TRIP_VIBES[v]['emoji']} {v}",
        horizontal=True,
        label_visibility="collapsed",
    )

    st.divider()

    # Horizontal booking-style fields (with City selector!)
    sc0, sc1, sc2, sc3, sc4, sc5 = st.columns([1.15, 1.05, 0.95, 0.95, 0.9, 1.05])
    with sc0:
        st.markdown('<div class="search-label">CITY</div>', unsafe_allow_html=True)
        st.selectbox("City", options=CITIES, key="city_ctrl", label_visibility="collapsed")
    with sc1:
        st.markdown('<div class="search-label">TRAVEL DATE</div>', unsafe_allow_html=True)
        today = date.today()
        trip_date = st.date_input(
            "Date",
            value=today,
            min_value=today,
            label_visibility="collapsed",
        )
    with sc2:
        st.markdown('<div class="search-label">START TIME</div>', unsafe_allow_html=True)
        start_time = st.time_input("Start Time", value=dtime(10, 0), label_visibility="collapsed")
    with sc3:
        st.markdown('<div class="search-label">TRAVELLERS</div>', unsafe_allow_html=True)
        num_friends = st.slider("Travellers", min_value=2, max_value=9, key="num_friends_ctrl", label_visibility="collapsed")
    with sc4:
        st.markdown('<div class="search-label">MAX STOPS</div>', unsafe_allow_html=True)
        max_stops = st.slider("Max Stops", min_value=1, max_value=5, value=3, label_visibility="collapsed")
    with sc5:
        st.markdown('<div class="search-label">SORT PACKAGES</div>', unsafe_allow_html=True)
        sort_by = st.selectbox(
            "Sort By",
            options=["Best Match", "Happiest Group", "Lowest Cost", "Shortest Time"],
            label_visibility="collapsed",
        )

# --- Explore Available Destinations Grid ---
with st.expander(f"🗺️ Explore Popular Outing Destinations in {selected_city} ({len(ALL_STOPS)} Spots)", expanded=False):
    cols = st.columns(5)
    for idx, s in enumerate(ALL_STOPS):
        slot_low = s.time_slot.lower()
        if s.cost == 0:
            price_html = '<span style="background:#DCFCE7;color:#15803D;padding:0.08rem 0.42rem;border-radius:999px;font-size:0.68rem;font-weight:800;">FREE</span>'
        else:
            price_html = f'<span style="background:#DBEAFE;color:#065AF3;padding:0.08rem 0.42rem;border-radius:999px;font-size:0.68rem;font-weight:800;">₹{s.cost}</span>'
        with cols[idx % 5]:
            st.markdown(
                f"""
                <div class="spot-mini spot-mini-{slot_low}">
                    <div class="spot-mini-name">{s.emoji} {s.name}</div>
                    <div class="spot-mini-meta"><span class="spot-slot-tag spot-slot-tag-{slot_low}">{s.time_slot}</span>{s.duration_hrs}h • {price_html}</div>
                    <div class="spot-mini-sub">{s.vibe or s.category}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# --- Travellers Details ---
st.subheader("👥 Traveller Details")

friends_list = []
for i in range(num_friends):
    st.session_state.setdefault(f"name_{i}", f"Traveller {i + 1}")
    st.session_state.setdefault(f"budget_{i}", 650)
    st.session_state.setdefault(f"slots_{i}", ALL_SLOTS)
    st.session_state.setdefault(f"must_{i}", [])
    with st.expander(f"Traveller {i + 1}: {st.session_state[f'name_{i}']}", expanded=(i == 0)):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name", key=f"name_{i}")
            budget = st.slider(
                "Max Budget (₹)",
                min_value=100,
                max_value=2000,
                step=50,
                key=f"budget_{i}",
            )
        with col2:
            free_slots = st.multiselect(
                "Free Time Slots",
                options=ALL_SLOTS,
                key=f"slots_{i}",
            )
            must_do = st.multiselect(
                "Preferred / Must-Do Stops",
                options=ALL_STOP_NAMES,
                key=f"must_{i}",
            )
        friends_list.append(Friend(name, budget, free_slots, must_do))

# Duplicate name check (clean UX warning so PDF bill-split stays clear)
seen_names = set()
dup_names = []
for f in friends_list:
    low = f.name.lower()
    if low in seen_names and f.name not in dup_names:
        dup_names.append(f.name)
    seen_names.add(low)
if dup_names:
    st.warning(f"⚠️ Duplicate traveller name(s) detected: **{', '.join(dup_names)}**. Please use unique names so the PDF bill split stays clear!")

# --- Signature MakeMyTrip Action Buttons ---
btn1, btn2 = st.columns([3, 1])
with btn1:
    generate_clicked = st.button("SEARCH BEST PACKAGES", type="primary", use_container_width=True)
with btn2:
    surprise_clicked = st.button("🎲 Surprise Trip", use_container_width=True)

if generate_clicked or surprise_clicked:
    try:
        res = generate_best_plans(
            friends=friends_list,
            stops=ALL_STOPS,
            max_stops=max_stops,
            top_n=3,
            sort_by=sort_by,
            selected_categories=selected_categories,
            group_discount=group_discount,
            rate_per_min=1.0,
            vibe=selected_vibe,
        )
    except TripConflictError as err:
        st.session_state["last_result"] = None
        st.session_state["surprise_plan"] = None
        st.error(f"⚠️ {err.message}")
        if err.hint:
            st.info(f"💡 {err.hint}")
    else:
        st.session_state["last_result"] = res
        st.session_state["last_friends_count"] = len(friends_list)
        st.session_state["last_friends"] = list(friends_list)
        st.session_state["last_stops"] = ALL_STOPS
        st.session_state["last_city"] = selected_city
        if surprise_clicked:
            st.session_state["surprise_plan"] = pick_surprise_plan(res["all_plans"])
        else:
            st.session_state["surprise_plan"] = None

# --- Results Packages Section ---
result = st.session_state.get("last_result")
if result:
    plans = result["plans"]
    common_slots = result["common_slots"]
    group_budget = result["group_budget"]
    group_size = st.session_state.get("last_friends_count", len(friends_list))
    last_friends = st.session_state.get("last_friends", friends_list)
    res_stops = st.session_state.get("last_stops", ALL_STOPS)
    res_city = st.session_state.get("last_city", selected_city)
    vibe_title = result.get("vibe_title", "Squad Outing")
    pdf_subtitle = f"{res_city} • {vibe_title}"
    affordable_count = len(get_affordable_stops(res_stops, group_budget))

    # Navy Trip Summary Strip
    st.markdown(
        f"""
        <div class="summary-bar">
            <div class="sum-item">
                <span class="sum-label">CITY</span>
                <span class="sum-value">{res_city}</span>
            </div>
            <div class="sum-item">
                <span class="sum-label">COMMON SLOTS</span>
                <span class="sum-value">{', '.join(common_slots)}</span>
            </div>
            <div class="sum-item">
                <span class="sum-label">PACKAGES FOUND</span>
                <span class="sum-value">{result['total_valid']} options</span>
            </div>
            <div class="sum-item">
                <span class="sum-label">AFFORDABLE SPOTS</span>
                <span class="sum-value">{affordable_count} / {len(res_stops)}</span>
            </div>
            <div class="sum-item">
                <span class="sum-label">TRAVELLERS</span>
                <span class="sum-value">{group_size} friends</span>
            </div>
            <div class="sum-item">
                <span class="sum-label">TRIP DATE</span>
                <span class="sum-value">{trip_date}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Optional Surprise Pick Card (clean neutral bordered card)
    surprise = st.session_state.get("surprise_plan")
    if surprise:
        with st.container(border=True):
            st.markdown(
                f"🎲 **Surprise Package ({res_city}):** {' → '.join(f'{s.emoji} {s.name}' for s in surprise.stops)} "
                f"| **₹{surprise.total_cost}/person** | **{surprise.total_time_hrs} hrs**"
            )
            st.download_button(
                label="📄 Download Surprise Voucher (PDF)",
                data=generate_trip_pdf(
                    surprise,
                    last_friends,
                    trip_date=str(trip_date),
                    start_time_obj=start_time,
                    group_budget=group_budget,
                    title_label="Surprise Package",
                    subtitle_label=pdf_subtitle,
                ),
                file_name="budgetsafar_surprise_voucher.pdf",
                mime="application/pdf",
                key="dl_surprise_pdf",
            )

    # MakeMyTrip-Style Holiday Package Cards
    st.subheader(f"🧳 {res_city} • {vibe_title} — Top {len(plans)} Packages")

    tag_labels = ["TOP PICK", "RECOMMENDED", "VALUE OPTION"]
    for idx, plan in enumerate(plans, start=1):
        tag_text = tag_labels[idx - 1] if idx <= 3 else f"OPTION {idx}"
        tag_cls = "pkg-tag pkg-tag-blue" if idx == 1 else "pkg-tag"
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="pkg-header">
                    <div>
                        <span class="{tag_cls}">{tag_text}</span>
                        <span class="pkg-title">Package #{idx} — {vibe_title}</span>
                    </div>
                    <div class="pkg-price-box">
                        <div class="pkg-price">₹{plan.total_cost}</div>
                        <div class="pkg-price-sub">per person • Group Total ₹{plan.total_cost * group_size}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            badges_html = f'<span class="mmt-badge">😊 {plan.happiness_pct}% Squad Match</span>'
            badges_html += f'<span class="mmt-badge">⏱️ {plan.total_time_hrs} hrs total</span>'
            if plan.discount_saved > 0:
                badges_html += f'<span class="mmt-badge mmt-badge-gold">🎉 Group Discount Saved ₹{plan.discount_saved}/person</span>'
            if plan.total_cost == 0:
                badges_html += '<span class="mmt-badge">🌿 100% Free Package</span>'
            st.markdown(f'<div class="mmt-badge-row">{badges_html}</div>', unsafe_allow_html=True)

            # Horizontal Route Strip (MMT flight/itinerary card style)
            schedule = plan.build_schedule(start_time)
            route_parts = ['<div class="route-strip">']
            for item in schedule:
                stop = item["stop"]
                price_txt = "FREE" if item["cost"] == 0 else f"₹{item['cost']}"
                route_parts.append(
                    f'<div class="leg-card">'
                    f'<div class="leg-time">{item["start"]} – {item["end"]}</div>'
                    f'<div class="leg-name">{stop.emoji} {stop.name}</div>'
                    f'<div class="leg-meta"><b>{price_txt}</b> • {stop.category} • {stop.duration_hrs} hrs</div>'
                    f'</div>'
                )
                if item["travel_next"] > 0:
                    route_parts.append(f'<span class="leg-connector">── 🚗 {item["travel_next"]}m ──</span>')
            route_parts.append("</div>")
            st.markdown("".join(route_parts), unsafe_allow_html=True)

            # Per-traveller satisfaction summary
            if any(matched or missed for _, matched, missed in plan.friend_matches):
                friend_bits = []
                for fname, matched, missed in plan.friend_matches:
                    if matched and not missed:
                        friend_bits.append(f"**{fname}**: {len(matched)}/{len(matched)} matched ({', '.join(matched)})")
                    elif matched and missed:
                        friend_bits.append(f"**{fname}**: {len(matched)}/{len(matched) + len(missed)} matched ({', '.join(matched)})")
                    elif missed:
                        friend_bits.append(f"**{fname}**: missed {', '.join(missed)}")
                st.caption("  •  ".join(friend_bits))

            # Clean Action Row: Download PDF Voucher + Save Trip + Copy WhatsApp Invite
            pdf_bytes = generate_trip_pdf(
                plan,
                last_friends,
                rank=idx,
                trip_date=str(trip_date),
                start_time_obj=start_time,
                group_budget=group_budget,
                subtitle_label=pdf_subtitle,
            )
            dl_col, sv_col, wa_col = st.columns([1.25, 0.85, 1.5])
            with dl_col:
                st.download_button(
                    label=f"📄 Download Package #{idx} (PDF)",
                    data=pdf_bytes,
                    file_name=f"budgetsafar_{res_city.lower()}_pkg_{idx}.pdf",
                    mime="application/pdf",
                    key=f"dl_pdf_{idx}",
                    use_container_width=True,
                )
            with sv_col:
                if st.button(f"⭐ Save Trip", key=f"save_pkg_{idx}", use_container_width=True):
                    save_user_trip(
                        username=curr_user["username"],
                        city=res_city,
                        vibe_title=vibe_title,
                        trip_date=str(trip_date),
                        start_time_obj=start_time,
                        plan=plan,
                        friends=last_friends,
                        group_budget=group_budget,
                        label=f"{res_city} — Pkg #{idx} ({vibe_title})",
                    )
                    st.toast(f"Saved Package #{idx} to My Saved Trips!", icon="💾")
                    st.rerun()
            with wa_col:
                with st.expander(f"💬 Copy WhatsApp Invite (#{idx})"):
                    invite_msg = build_whatsapp_invite(
                        plan,
                        last_friends,
                        trip_date=str(trip_date),
                        start_time_obj=start_time,
                        vibe_title=f"BudgetSafar • {res_city} — {vibe_title} (Package #{idx})",
                    )
                    st.code(invite_msg, language=None)
