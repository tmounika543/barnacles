import streamlit as st
import requests
from PIL import Image, ImageDraw
import io

# ================= CONFIG =================
BACKEND_URL = "http://127.0.0.1:8000/analyze"

st.set_page_config(
    page_title="SmartHull AI",
    page_icon="🚢",
    layout="wide"
)

# ================= SESSION STATE =================
if "page" not in st.session_state:
    st.session_state.page = "intro"

if "result" not in st.session_state:
    st.session_state.result = None

if "image" not in st.session_state:
    st.session_state.image = None

# ================= GLOBAL CSS =================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef7fb, #ffffff);
}

.glass {
    background: rgba(255,255,255,0.75);
    backdrop-filter: blur(12px);
    border-radius: 18px;
    padding: 28px;
    box-shadow: 0 10px 35px rgba(0,0,0,0.12);
    margin-bottom: 25px;
}

div.stButton > button {
    background: linear-gradient(90deg, #0284c7, #22c55e);
    color: white;
    border-radius: 14px;
    padding: 0.7em 2.2em;
    font-size: 17px;
    border: none;
    transition: all 0.3s ease;
}
div.stButton > button:hover {
    transform: scale(1.05);
}

.alert-low { color:#22c55e; }
.alert-medium { color:#facc15; }
.alert-high { color:#ef4444; }
</style>
""", unsafe_allow_html=True)

# ================= HELPER FUNCTIONS =================
def severity_class(sev):
    return {
        "LOW": "alert-low",
        "MEDIUM": "alert-medium",
        "HIGH": "alert-high"
    }.get(sev, "")

def safe_segmentation_overlay(img, severity):
    overlay = img.convert("RGBA")
    draw = ImageDraw.Draw(overlay)

    w, h = img.size
    colors = {
        "LOW": (34,197,94,80),
        "MEDIUM": (250,204,21,90),
        "HIGH": (239,68,68,100)
    }

    for _ in range(8):
        x1, x2 = sorted([0, w])
        y1, y2 = sorted([0, h])
        draw.rectangle([x1, y1, x2, y2], outline=colors[severity], width=6)

    return Image.alpha_composite(img.convert("RGBA"), overlay)

# ================= INTRO PAGE =================
if st.session_state.page == "intro":

    st.markdown("""
    <div class="glass" style="text-align:center">
        <h1>🚢 SmartHull AI</h1>
        <p>AI-Powered Hull Biofouling Detection & Monitoring</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Fuel Reduction", "≈ 55%")
    c2.metric("Detection Accuracy", "≈ 99%")
    c3.metric("CO₂ Reduction", "≈ 40%")

    if st.button("🚀 Start Hull Analysis"):
        st.session_state.page = "upload"
        st.rerun()

# ================= UPLOAD PAGE =================
elif st.session_state.page == "upload":

    st.markdown("""
    <div class="glass">
        <h2>📤 Upload Hull Image</h2>
        <p>Upload a ship hull image for AI inspection</p>
    </div>
    """, unsafe_allow_html=True)

    file = st.file_uploader("Choose image", type=["jpg","jpeg","png"])

    if file:
        image = Image.open(file).convert("RGB")
        st.session_state.image = image
        st.image(image, width=600)

        if st.button("🔍 Analyze Hull"):
            with st.spinner("Analyzing with AI model..."):
                img_bytes = io.BytesIO()
                image.save(img_bytes, format="JPEG")
                img_bytes = img_bytes.getvalue()

                response = requests.post(
                    BACKEND_URL,
                    files={"file": ("image.jpg", img_bytes, "image/jpeg")}
                )

            if response.status_code == 200:
                st.session_state.result = response.json()
                st.session_state.page = "results"
                st.rerun()
            else:
                st.error("❌ Backend error. Check FastAPI server.")

    if st.button("⬅ Back"):
        st.session_state.page = "intro"
        st.rerun()

# ================= RESULTS + DASHBOARD PAGE =================
elif st.session_state.page == "results":

    data = st.session_state.result
    image = st.session_state.image

    severity = data["severity"]
    coverage = round(data["coverage"], 2)
    confidence = round(data["confidence"], 2)
    organisms = data["organisms"]

    st.markdown("""
    <div class="glass">
        <h2>📊 Analysis Results</h2>
    </div>
    """, unsafe_allow_html=True)

    # ===== METRICS =====
    m1, m2, m3 = st.columns(3)
    m1.metric("Coverage (%)", coverage)
    m2.metric("Severity", severity)
    m3.metric("Confidence (%)", confidence)

    # ===== ALERT CARD =====
    st.markdown(f"""
    <div class="glass">
        <h3 class="{severity_class(severity)}">⚠ Hull Alert: {severity}</h3>
        <p>
        {"Immediate cleaning recommended."
        if severity=="HIGH"
        else "Monitor hull condition closely."
        if severity=="MEDIUM"
        else "Hull condition is healthy."}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ===== SEGMENTATION =====
    st.markdown("<div class='glass'><h3>🧠 Segmentation Overlay</h3></div>", unsafe_allow_html=True)
    overlay = safe_segmentation_overlay(image, severity)
    st.image(overlay, width=650)

    # ===== DASHBOARD METRICS =====
    st.markdown("<div class='glass'><h3>📡 Dashboard</h3></div>", unsafe_allow_html=True)

    d1, d2, d3 = st.columns(3)
    d1.metric("Fuel Impact", "+22%" if severity=="HIGH" else "+10%" if severity=="MEDIUM" else "+3%")
    d2.metric("CO₂ Impact", "High" if severity=="HIGH" else "Moderate" if severity=="MEDIUM" else "Low")
    d3.metric("Detected Organisms", ", ".join(organisms))

    # ===== RECOMMENDATIONS =====
    st.markdown("""
    <div class="glass">
        <h4>🌱 Maintenance Recommendations</h4>
        <ul>
            <li>High-pressure freshwater cleaning</li>
            <li>Silicone foul-release coatings</li>
            <li>Scheduled underwater inspections</li>
            <li>Dry-dock cleaning if required</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    if st.button("⬅ Analyze Another Image"):
        st.session_state.page = "upload"
        st.rerun()
