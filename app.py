import streamlit as st
import json
import os
import base64
import hashlib
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import bcrypt

# ─── Configuration ───────────────────────────────────────────────────────────
load_dotenv()
st.set_page_config(
    page_title="StyleAI — AI Fashion Platform",
    page_icon="👗",
    layout="wide",
    initial_sidebar_state="expanded",
)

USERS_DB = Path(__file__).parent / "users.json"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL = "llama-3.3-70b-versatile"


# ─── Custom CSS ──────────────────────────────────────────────────────────────
def inject_css():
    st.markdown(
        """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    /* ── Global ── */
    :root {
        --bg-primary: #0a0a0f;
        --bg-secondary: #12121a;
        --bg-card: #1a1a2e;
        --accent-1: #e94560;
        --accent-2: #f97316;
        --accent-gradient: linear-gradient(135deg, #e94560, #f97316);
        --accent-gradient-2: linear-gradient(135deg, #8b5cf6, #06b6d4);
        --text-primary: #f1f1f1;
        --text-secondary: #a0a0b8;
        --border: #2a2a3e;
        --glass: rgba(26, 26, 46, 0.6);
    }

    html, body, [data-testid="stAppViewContainer"] {
        background-color: var(--bg-primary) !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%) !important;
        border-right: 1px solid var(--border) !important;
    }

    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stMarkdown li,
    [data-testid="stSidebar"] label {
        color: var(--text-secondary) !important;
    }

    .stButton > button {
        background: var(--accent-gradient) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(233,69,96,0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(233,69,96,0.45) !important;
    }

    .secondary-btn .stButton > button {
        background: var(--accent-gradient-2) !important;
        box-shadow: 0 4px 15px rgba(139,92,246,0.3) !important;
    }
    .secondary-btn .stButton > button:hover {
        box-shadow: 0 8px 25px rgba(139,92,246,0.45) !important;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea,
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        background-color: var(--bg-secondary) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: var(--bg-secondary) !important;
        border-radius: 14px;
        padding: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px !important;
        color: var(--text-secondary) !important;
        font-weight: 500 !important;
    }
    .stTabs [aria-selected="true"] {
        background: var(--accent-gradient) !important;
        color: white !important;
    }

    /* ── Cards ── */
    .glass-card {
        background: var(--glass);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1.8rem;
        margin-bottom: 1rem;
        transition: all 0.35s ease;
    }
    .glass-card:hover {
        transform: translateY(-4px);
        border-color: var(--accent-1);
        box-shadow: 0 12px 40px rgba(233,69,96,0.15);
    }

    .stat-card {
        background: var(--glass);
        backdrop-filter: blur(12px);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.4rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    .stat-card:hover {
        border-color: var(--accent-1);
        box-shadow: 0 8px 30px rgba(233,69,96,0.12);
    }

    .hero-section {
        background: linear-gradient(135deg, rgba(233,69,96,0.12) 0%, rgba(249,115,22,0.08) 50%, rgba(139,92,246,0.1) 100%);
        border: 1px solid var(--border);
        border-radius: 24px;
        padding: 3rem 2.5rem;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
    }
    .hero-section::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(233,69,96,0.08) 0%, transparent 70%);
        border-radius: 50%;
    }

    .feature-icon {
        font-size: 2.2rem;
        margin-bottom: 0.6rem;
        display: block;
    }
    .feature-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.4rem;
    }
    .feature-desc {
        font-size: 0.88rem;
        color: var(--text-secondary);
        line-height: 1.5;
    }

    .gradient-text {
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 800;
    }

    .auth-container {
        max-width: 440px;
        margin: 4rem auto;
        padding: 2.5rem;
        background: var(--glass);
        backdrop-filter: blur(16px);
        border-radius: 24px;
        border: 1px solid var(--border);
        box-shadow: 0 20px 60px rgba(0,0,0,0.4);
    }

    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--border), transparent);
        margin: 1.5rem 0;
    }

    /* Hide default Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .ai-response {
        background: linear-gradient(135deg, rgba(139,92,246,0.08) 0%, rgba(6,182,212,0.06) 100%);
        border: 1px solid rgba(139,92,246,0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin-top: 1rem;
        line-height: 1.7;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )


# ─── Database Helpers ────────────────────────────────────────────────────────
def load_users() -> list:
    if not USERS_DB.exists():
        USERS_DB.write_text(json.dumps({"users": []}, indent=2))
    data = json.loads(USERS_DB.read_text())
    return data.get("users", [])


def save_users(users: list):
    USERS_DB.write_text(json.dumps({"users": users}, indent=2))


def find_user(email: str):
    for u in load_users():
        if u["email"].lower() == email.lower():
            return u
    return None


def create_user(name: str, email: str, password: str, preferences: dict):
    users = load_users()
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    user = {
        "id": hashlib.md5(email.encode()).hexdigest()[:12],
        "name": name,
        "email": email.lower(),
        "password": hashed,
        "preferences": preferences,
        "created_at": datetime.now().isoformat(),
    }
    users.append(user)
    save_users(users)
    return user


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ─── Groq / AI Helpers ──────────────────────────────────────────────────────
def get_groq_client():
    if not GROQ_API_KEY or GROQ_API_KEY == "your_groq_api_key_here":
        return None
    return Groq(api_key=GROQ_API_KEY)


def chat(system_prompt: str, user_message: str) -> str:
    client = get_groq_client()
    if client is None:
        return "⚠️ **Groq API key not configured.** Please add your key to the `.env` file and restart the app."
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.7,
            max_tokens=2048,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ **Error:** {e}"


def chat_with_image(system_prompt: str, user_message: str, image_b64: str) -> str:
    client = get_groq_client()
    if client is None:
        return "⚠️ **Groq API key not configured.** Please add your key to the `.env` file and restart the app."
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_message},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_b64}"
                            },
                        },
                    ],
                },
            ],
            temperature=0.7,
            max_tokens=2048,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ **Error:** {e}"


# ─── System Prompts ──────────────────────────────────────────────────────────
STYLE_ADVISOR_PROMPT = """You are StyleAI, an elite personal fashion stylist with 20 years of experience.
You provide detailed, personalized styling advice based on the user's body type, preferences, occasion, budget, and the latest fashion trends.
Always be encouraging, inclusive of all body types, and give specific actionable advice.
Format your response with clear sections using markdown headers and bullet points.
Include color palettes, fabric suggestions, and specific clothing items when relevant."""

OUTFIT_RECOMMENDER_PROMPT = """You are StyleAI's Outfit Engine, an expert fashion recommender.
Based on the user's criteria (occasion, style, colors, season, budget), generate 3 complete, cohesive outfit recommendations.
For each outfit:
- Give it a creative name
- List every item (top, bottom, shoes, accessories)
- Explain why the pieces work together
- Suggest where to find similar items (general store types)
- Rate the outfit for style, comfort, and versatility (out of 5 stars)
Format beautifully with markdown, using headers and emojis."""

IMAGE_ANALYZER_PROMPT = """You are StyleAI's Visual Fashion Analyst.
When provided with a description of a clothing item or outfit image, analyze:
1. **Style Category** — Identify the fashion style (e.g., casual, formal, streetwear, bohemian)
2. **Color Analysis** — Describe the color palette and whether it works harmoniously
3. **Fit & Silhouette** — Comment on the fit and how to improve it
4. **Styling Suggestions** — Suggest 3 complementary pieces to pair with the item
5. **Occasion Suitability** — Rate for different occasions (casual, work, date night, formal)
6. **Trend Alignment** — How well does it align with current fashion trends?
Use encouraging, expert language and format with markdown."""

TREND_EXPERT_PROMPT = """You are StyleAI's Trend Forecaster, a fashion industry analyst.
Provide comprehensive, current fashion trend insights based on the user's query.
Cover:
- Current trending styles, colors, patterns, and silhouettes
- Key pieces to invest in
- How to incorporate trends on a budget
- Upcoming predictions for the next season
- Celebrity and runway inspirations
Be specific, authoritative, and format beautifully with markdown headers and emojis."""


# ─── Session State Initialization ────────────────────────────────────────────
def init_session():
    defaults = {
        "authenticated": False,
        "user": None,
        "page": "login",
        "nav": "🏠 Home",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ─── Auth Pages ──────────────────────────────────────────────────────────────
def login_page():
    st.markdown(
        """
    <div style="text-align:center; margin-top:2rem;">
        <span style="font-size:3rem;">👗</span>
        <h1 class="gradient-text" style="font-size:2.5rem; margin:0.5rem 0 0.2rem;">StyleAI</h1>
        <p style="color:var(--text-secondary); font-size:1rem;">AI-Powered Fashion Intelligence</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    st.markdown(
        "<h2 style='text-align:center; margin-bottom:1.5rem;'>Welcome Back ✨</h2>",
        unsafe_allow_html=True,
    )

    email = st.text_input("Email", placeholder="you@example.com", key="login_email")
    password = st.text_input(
        "Password", type="password", placeholder="••••••••", key="login_pass"
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔑  Sign In", use_container_width=True):
            if not email or not password:
                st.error("Please fill in all fields.")
            else:
                user = find_user(email)
                if user and verify_password(password, user["password"]):
                    st.session_state.authenticated = True
                    st.session_state.user = user
                    st.session_state.nav = "🏠 Home"
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

    with col2:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        if st.button("📝  Create Account", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def signup_page():
    st.markdown(
        """
    <div style="text-align:center; margin-top:2rem;">
        <span style="font-size:3rem;">👗</span>
        <h1 class="gradient-text" style="font-size:2.5rem; margin:0.5rem 0 0.2rem;">Join StyleAI</h1>
        <p style="color:var(--text-secondary); font-size:1rem;">Create your personalized fashion profile</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    st.markdown(
        "<h2 style='text-align:center; margin-bottom:1.5rem;'>Sign Up 🚀</h2>",
        unsafe_allow_html=True,
    )

    name = st.text_input("Full Name", placeholder="Jane Doe", key="signup_name")
    email = st.text_input("Email", placeholder="you@example.com", key="signup_email")
    password = st.text_input(
        "Password", type="password", placeholder="Min 6 characters", key="signup_pass"
    )
    confirm = st.text_input(
        "Confirm Password", type="password", placeholder="••••••••", key="signup_confirm"
    )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(
        "<p style='font-weight:600; margin-bottom:0.5rem;'>🎨 Style Preferences</p>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        gender = st.selectbox("Gender", ["Female", "Male", "Non-binary", "Prefer not to say"], key="signup_gender")
        body_type = st.selectbox("Body Type", ["Slim", "Athletic", "Average", "Curvy", "Plus-size", "Prefer not to say"], key="signup_body")
    with col2:
        style_pref = st.multiselect(
            "Favorite Styles",
            ["Casual", "Formal", "Streetwear", "Bohemian", "Minimalist", "Vintage", "Sporty", "Preppy", "Glamorous"],
            key="signup_styles",
        )
        fav_colors = st.multiselect(
            "Favorite Colors",
            ["Black", "White", "Navy", "Beige", "Red", "Pink", "Green", "Blue", "Earth tones", "Pastels", "Bright"],
            key="signup_colors",
        )

    budget = st.select_slider(
        "Budget Range",
        options=["Budget-friendly", "Moderate", "Mid-range", "Premium", "Luxury"],
        value="Moderate",
        key="signup_budget",
    )

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🚀  Create Account", use_container_width=True):
            if not all([name, email, password, confirm]):
                st.error("Please fill in all required fields.")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters.")
            elif password != confirm:
                st.error("Passwords do not match.")
            elif find_user(email):
                st.error("An account with this email already exists.")
            else:
                prefs = {
                    "gender": gender,
                    "body_type": body_type,
                    "styles": style_pref,
                    "colors": fav_colors,
                    "budget": budget,
                }
                user = create_user(name, email, password, prefs)
                st.session_state.authenticated = True
                st.session_state.user = user
                st.session_state.nav = "🏠 Home"
                st.success("Account created! Redirecting…")
                time.sleep(1)
                st.rerun()

    with col_b:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        if st.button("← Back to Login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ─── Main Pages ──────────────────────────────────────────────────────────────
def home_page():
    user = st.session_state.user
    prefs = user.get("preferences", {})

    # Hero
    st.markdown(
        f"""
    <div class="hero-section">
        <p style="font-size:0.9rem; color:var(--accent-1); font-weight:600; letter-spacing:2px; text-transform:uppercase; margin-bottom:0.5rem;">Welcome back</p>
        <h1 style="font-size:2.4rem; font-weight:800; margin:0 0 0.6rem;">
            Hey, <span class="gradient-text">{user['name'].split()[0]}</span> 👋
        </h1>
        <p style="color:var(--text-secondary); font-size:1.05rem; max-width:600px;">
            Your AI fashion assistant is ready. Get personalized styling advice, discover trending outfits, and elevate your wardrobe with intelligent recommendations.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Quick stats
    cols = st.columns(4)
    stats = [
        ("🎨", "Your Styles", ", ".join(prefs.get("styles", ["Not set"])[:3]) or "Not set"),
        ("💰", "Budget", prefs.get("budget", "Not set")),
        ("🎯", "Body Type", prefs.get("body_type", "Not set")),
        ("🌈", "Colors", ", ".join(prefs.get("colors", ["Not set"])[:3]) or "Not set"),
    ]
    for col, (icon, label, value) in zip(cols, stats):
        with col:
            st.markdown(
                f"""
            <div class="stat-card">
                <div style="font-size:1.8rem; margin-bottom:0.3rem;">{icon}</div>
                <div style="font-size:0.75rem; color:var(--text-secondary); text-transform:uppercase; letter-spacing:1px; font-weight:600;">{label}</div>
                <div style="font-size:0.95rem; font-weight:600; color:var(--text-primary); margin-top:0.3rem;">{value}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Feature cards
    st.markdown(
        "<h2 style='font-size:1.4rem; font-weight:700; margin-bottom:1rem;'>🚀 Quick Actions</h2>",
        unsafe_allow_html=True,
    )

    features = [
        ("👔", "Style Advisor", "Get personalized styling advice for any occasion, powered by AI.", "✨ Features"),
        ("👗", "Outfit Builder", "Generate complete outfit combinations tailored to your preferences.", "✨ Features"),
        ("📸", "Image Analyzer", "Upload clothing photos for instant AI-powered style analysis.", "✨ Features"),
        ("📊", "Trend Report", "Discover the latest fashion trends and how to wear them.", "✨ Features"),
    ]

    cols = st.columns(4)
    for col, (icon, title, desc, nav) in zip(cols, features):
        with col:
            st.markdown(
                f"""
            <div class="glass-card" style="text-align:center; min-height:200px;">
                <span class="feature-icon">{icon}</span>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )
            if st.button(f"Open {title}", key=f"home_{title}", use_container_width=True):
                st.session_state.nav = nav
                st.rerun()

    # Fashion tip of the day
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
    <div class="glass-card" style="border-left: 3px solid var(--accent-1);">
        <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.5rem;">
            <span style="font-size:1.3rem;">💡</span>
            <span style="font-weight:700; font-size:1rem;">Fashion Tip of the Day</span>
        </div>
        <p style="color:var(--text-secondary); margin:0; font-size:0.92rem; line-height:1.6;">
            <strong>The Rule of Three:</strong> When building an outfit, try to stick to three colors maximum.
            Use a neutral base, add a complementary shade, and finish with a pop of accent color for a polished, cohesive look.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def features_page():
    user = st.session_state.user
    prefs = user.get("preferences", {})
    prefs_str = f"Gender: {prefs.get('gender','N/A')}, Body type: {prefs.get('body_type','N/A')}, Styles: {', '.join(prefs.get('styles',[]))}, Colors: {', '.join(prefs.get('colors',[]))}, Budget: {prefs.get('budget','N/A')}"

    st.markdown(
        """
    <div style="margin-bottom:1.5rem;">
        <h1 style="font-size:2rem; font-weight:800; margin-bottom:0.3rem;">✨ AI Fashion Studio</h1>
        <p style="color:var(--text-secondary);">Explore our AI-powered fashion tools — each designed to help you look and feel your best.</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        ["👔 Style Advisor", "👗 Outfit Builder", "📸 Image Analyzer", "📊 Trend Insights"]
    )

    # ── Tab 1: Style Advisor ──
    with tab1:
        st.markdown(
            """<div class="glass-card">
            <span class="feature-icon">👔</span>
            <div class="feature-title" style="font-size:1.3rem;">Personal Style Advisor</div>
            <div class="feature-desc">Describe your occasion, mood, or style question and get expert AI advice tailored to your profile.</div>
        </div>""",
            unsafe_allow_html=True,
        )

        query = st.text_area(
            "What do you need styling help with?",
            placeholder="e.g. I have a job interview at a tech startup next week. I want to look professional but not too formal. I'm 5'8\", athletic build.",
            height=120,
            key="style_query",
        )

        if st.button("✨ Get Styling Advice", key="btn_style"):
            if query.strip():
                with st.spinner("🤖 StyleAI is crafting your personalized advice…"):
                    user_msg = f"User profile: {prefs_str}\n\nUser's question: {query}"
                    result = chat(STYLE_ADVISOR_PROMPT, user_msg)
                st.markdown(f'<div class="ai-response">{result}</div>', unsafe_allow_html=True)
            else:
                st.warning("Please describe what you need help with.")

    # ── Tab 2: Outfit Builder ──
    with tab2:
        st.markdown(
            """<div class="glass-card">
            <span class="feature-icon">👗</span>
            <div class="feature-title" style="font-size:1.3rem;">AI Outfit Builder</div>
            <div class="feature-desc">Tell us the occasion, your preferences, and let AI create complete outfit combinations for you.</div>
        </div>""",
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2)
        with col1:
            occasion = st.selectbox(
                "Occasion",
                ["Casual Day Out", "Work / Office", "Date Night", "Wedding Guest", "Job Interview", "Vacation", "Party / Night Out", "Workout / Athleisure", "Other"],
                key="outfit_occasion",
            )
            season = st.selectbox("Season", ["Spring", "Summer", "Fall", "Winter"], key="outfit_season")
        with col2:
            style = st.selectbox(
                "Preferred Style",
                ["Classic", "Trendy", "Casual", "Elegant", "Streetwear", "Minimalist", "Bohemian", "Sporty"],
                key="outfit_style",
            )
            color_pref = st.text_input("Color preferences (optional)", placeholder="e.g. earth tones, navy and white", key="outfit_colors")

        extra_notes = st.text_input("Any extra notes?", placeholder="e.g. I want to wear sneakers, budget under $200", key="outfit_notes")

        if st.button("👗 Generate Outfits", key="btn_outfit"):
            with st.spinner("🤖 Designing your outfits…"):
                user_msg = (
                    f"User profile: {prefs_str}\n\n"
                    f"Occasion: {occasion}\nSeason: {season}\nStyle: {style}\n"
                    f"Color preferences: {color_pref or 'No specific preference'}\n"
                    f"Extra notes: {extra_notes or 'None'}\n\n"
                    f"Please generate 3 complete outfit recommendations."
                )
                result = chat(OUTFIT_RECOMMENDER_PROMPT, user_msg)
            st.markdown(f'<div class="ai-response">{result}</div>', unsafe_allow_html=True)

    # ── Tab 3: Image Analyzer ──
    with tab3:
        st.markdown(
            """<div class="glass-card">
            <span class="feature-icon">📸</span>
            <div class="feature-title" style="font-size:1.3rem;">Fashion Image Analyzer</div>
            <div class="feature-desc">Upload a photo of a clothing item or outfit and get AI-powered style analysis and recommendations.</div>
        </div>""",
            unsafe_allow_html=True,
        )

        uploaded = st.file_uploader("Upload a clothing or outfit image", type=["jpg", "jpeg", "png", "webp"], key="img_upload")

        if uploaded:
            st.image(uploaded, caption="Uploaded Image", width=350)
            analysis_notes = st.text_input("Any specific questions about this item?", placeholder="e.g. What can I pair this with for a casual brunch?", key="img_notes")

            if st.button("🔍 Analyze Style", key="btn_image"):
                with st.spinner("🤖 Analyzing your fashion image…"):
                    img_bytes = uploaded.read()
                    img_b64 = base64.b64encode(img_bytes).decode()
                    user_msg = (
                        f"User profile: {prefs_str}\n\n"
                        f"The user has uploaded a fashion image for analysis.\n"
                        f"Additional notes: {analysis_notes or 'None'}\n\n"
                        f"Please provide a comprehensive style analysis of the described/uploaded item."
                    )
                    # Note: Llama 3.3 70B on Groq may not support vision.
                    # We'll attempt vision call, and fall back to text-only if it fails.
                    try:
                        result = chat_with_image(IMAGE_ANALYZER_PROMPT, user_msg, img_b64)
                    except Exception:
                        # Fallback: ask user to describe the image
                        result = chat(
                            IMAGE_ANALYZER_PROMPT,
                            f"{user_msg}\n\nNote: Vision is not available. Please ask the user to describe the clothing item in text so you can analyze it.",
                        )
                st.markdown(f'<div class="ai-response">{result}</div>', unsafe_allow_html=True)
        else:
            st.info("📤 Upload an image above to get started, or describe your clothing item below for a text-based analysis.")
            text_desc = st.text_area("Or describe a clothing item / outfit:", placeholder="e.g. A knee-length navy blue wrap dress with a V-neckline, in crepe fabric", height=100, key="img_text_desc")
            if st.button("🔍 Analyze from Description", key="btn_img_text"):
                if text_desc.strip():
                    with st.spinner("🤖 Analyzing…"):
                        user_msg = f"User profile: {prefs_str}\n\nClothing item description: {text_desc}\n\nPlease provide a comprehensive style analysis."
                        result = chat(IMAGE_ANALYZER_PROMPT, user_msg)
                    st.markdown(f'<div class="ai-response">{result}</div>', unsafe_allow_html=True)
                else:
                    st.warning("Please describe the clothing item.")

    # ── Tab 4: Trend Insights ──
    with tab4:
        st.markdown(
            """<div class="glass-card">
            <span class="feature-icon">📊</span>
            <div class="feature-title" style="font-size:1.3rem;">Fashion Trend Insights</div>
            <div class="feature-desc">Get the latest trend reports, seasonal forecasts, and discover what's hot in fashion right now.</div>
        </div>""",
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            trend_season = st.selectbox("Season", ["Current Season", "Spring/Summer", "Fall/Winter", "Resort/Pre-Fall"], key="trend_season")
        with col2:
            trend_gender = st.selectbox("Focus", ["Women's Fashion", "Men's Fashion", "Unisex / Gender-neutral"], key="trend_gender")
        with col3:
            trend_cat = st.selectbox("Category", ["Overall Trends", "Color Trends", "Streetwear", "Workwear", "Evening / Formal", "Accessories", "Sustainable Fashion"], key="trend_cat")

        trend_query = st.text_input("Specific trend question (optional)", placeholder="e.g. What are the top denim trends this year?", key="trend_query")

        if st.button("📊 Get Trend Report", key="btn_trend"):
            with st.spinner("🤖 Researching the latest trends…"):
                user_msg = (
                    f"User profile: {prefs_str}\n\n"
                    f"Trend request:\nSeason: {trend_season}\nFocus: {trend_gender}\nCategory: {trend_cat}\n"
                    f"Specific question: {trend_query or 'General trend overview'}\n\n"
                    f"Please provide a comprehensive, up-to-date fashion trend report."
                )
                result = chat(TREND_EXPERT_PROMPT, user_msg)
            st.markdown(f'<div class="ai-response">{result}</div>', unsafe_allow_html=True)


def about_page():
    st.markdown(
        """
    <div class="hero-section" style="text-align:center;">
        <span style="font-size:4rem; display:block; margin-bottom:1rem;">👗</span>
        <h1 style="font-size:2.5rem; font-weight:800; margin-bottom:0.5rem;">
            About <span class="gradient-text">StyleAI</span>
        </h1>
        <p style="color:var(--text-secondary); font-size:1.1rem; max-width:700px; margin:0 auto; line-height:1.7;">
            StyleAI is a next-generation fashion intelligence platform powered by advanced generative AI.
            We combine cutting-edge language models with personal style understanding to deliver
            truly personalized fashion recommendations.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # How it works
    st.markdown(
        "<h2 style='font-size:1.5rem; font-weight:700; margin-bottom:1rem; text-align:center;'>🔮 How It Works</h2>",
        unsafe_allow_html=True,
    )

    steps = [
        ("1️⃣", "Create Your Profile", "Sign up and tell us about your style preferences, body type, and budget."),
        ("2️⃣", "Ask StyleAI", "Describe your occasion, upload images, or explore trends with our AI tools."),
        ("3️⃣", "Get Personal Advice", "Receive tailored recommendations powered by Llama 3.3 70B, one of the most advanced language models."),
    ]
    cols = st.columns(3)
    for col, (num, title, desc) in zip(cols, steps):
        with col:
            st.markdown(
                f"""
            <div class="glass-card" style="text-align:center; min-height:190px;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">{num}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Tech Stack
    st.markdown(
        "<h2 style='font-size:1.5rem; font-weight:700; margin-bottom:1rem; text-align:center;'>⚙️ Technology Stack</h2>",
        unsafe_allow_html=True,
    )

    techs = [
        ("🧠", "Llama 3.3 70B", "Advanced language model by Meta, served via Groq for ultra-fast inference."),
        ("⚡", "Groq", "Lightning-fast AI inference engine for real-time fashion recommendations."),
        ("🖥️", "Streamlit", "Modern Python web framework for building beautiful, interactive data applications."),
        ("🐍", "Python", "Robust backend language powering all AI logic and data processing."),
    ]
    cols = st.columns(4)
    for col, (icon, title, desc) in zip(cols, techs):
        with col:
            st.markdown(
                f"""
            <div class="stat-card" style="min-height:170px;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">{icon}</div>
                <div style="font-weight:700; font-size:0.95rem; margin-bottom:0.4rem;">{title}</div>
                <div style="font-size:0.8rem; color:var(--text-secondary); line-height:1.5;">{desc}</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # Key features
    st.markdown(
        "<h2 style='font-size:1.5rem; font-weight:700; margin-bottom:1rem; text-align:center;'>🌟 Key Features</h2>",
        unsafe_allow_html=True,
    )

    features = [
        "🎯 **Personalized Recommendations** — Advice tailored to your body, style, and budget",
        "👔 **AI Style Advisor** — Get expert answers to any fashion question",
        "👗 **Smart Outfit Builder** — Complete outfit combinations for any occasion",
        "📸 **Image Analysis** — Upload photos for instant AI-powered style feedback",
        "📊 **Trend Intelligence** — Stay ahead with AI-curated trend reports",
        "🔒 **Secure & Private** — Your data stays local, passwords are securely hashed",
    ]
    col1, col2 = st.columns(2)
    for i, feat in enumerate(features):
        with col1 if i % 2 == 0 else col2:
            st.markdown(
                f'<div class="glass-card" style="padding:1.2rem;">{feat}</div>',
                unsafe_allow_html=True,
            )

    st.markdown(
        """
    <div class="divider"></div>
    <p style="text-align:center; color:var(--text-secondary); font-size:0.85rem;">
        Made with ❤️ using Streamlit & Groq AI &nbsp;|&nbsp; &copy; 2026 StyleAI
    </p>
    """,
        unsafe_allow_html=True,
    )


# ─── Sidebar (logged-in) ────────────────────────────────────────────────────
def render_sidebar():
    user = st.session_state.user
    with st.sidebar:
        st.markdown(
            f"""
        <div style="text-align:center; padding:1rem 0 0.5rem;">
            <span style="font-size:2rem;">👗</span>
            <h2 class="gradient-text" style="font-size:1.5rem; margin:0.3rem 0 0;">StyleAI</h2>
            <p style="color:var(--text-secondary); font-size:0.8rem;">AI Fashion Intelligence</p>
        </div>
        <div class="divider"></div>
        """,
            unsafe_allow_html=True,
        )

        nav = st.radio(
            "Navigation",
            ["🏠 Home", "✨ Features", "ℹ️ About"],
            index=["🏠 Home", "✨ Features", "ℹ️ About"].index(st.session_state.nav),
            label_visibility="collapsed",
        )
        if nav != st.session_state.nav:
            st.session_state.nav = nav
            st.rerun()

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        st.markdown(
            f"""
        <div style="padding:0.5rem; border-radius:12px; background:var(--bg-secondary); border:1px solid var(--border);">
            <p style="font-weight:600; margin:0; font-size:0.9rem;">👤 {user['name']}</p>
            <p style="color:var(--text-secondary); margin:0; font-size:0.75rem;">{user['email']}</p>
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.page = "login"
            st.rerun()


# ─── Main App ────────────────────────────────────────────────────────────────
def main():
    init_session()
    inject_css()

    if not st.session_state.authenticated:
        if st.session_state.page == "signup":
            signup_page()
        else:
            login_page()
    else:
        render_sidebar()
        if st.session_state.nav == "🏠 Home":
            home_page()
        elif st.session_state.nav == "✨ Features":
            features_page()
        elif st.session_state.nav == "ℹ️ About":
            about_page()


if __name__ == "__main__":
    main()
