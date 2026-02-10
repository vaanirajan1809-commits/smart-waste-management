import streamlit as st
import cv2
import numpy as np
import pandas as pd
from PIL import Image
from datetime import datetime
import os

# =====================================================
# CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Clear Earth - Smart Waste System",
    page_icon="♻️",
    layout="wide"
)

ALERT_FILE = "alerts.csv"
MAX_CAPACITY = 20.0
FULL_THRESHOLD = 80

# =====================================================
# INITIAL CSV SETUP
# =====================================================
if not os.path.exists(ALERT_FILE):
    pd.DataFrame(columns=[
        "Time", "Bin ID", "Location",
        "Latitude", "Longitude",
        "Weight (kg)", "Fill %",
        "Image Status", "Final Status"
    ]).to_csv(ALERT_FILE, index=False)

# =====================================================
# CUSTOM STYLING
# =====================================================
st.markdown("""
<style>
.main-title {
    font-size: 42px;
    font-weight: 800;
    background: linear-gradient(to right, #7b2ff7, #f107a3);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.status-full {color: red; font-weight: bold; font-size: 20px;}
.status-ok {color: green; font-weight: bold; font-size: 20px;}
</style>
""", unsafe_allow_html=True)

# =====================================================
# SIDEBAR
# =====================================================
st.sidebar.title("♻️ EcoWaste")
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "🧠 AI Detection", "📊 Admin Monitor"]
)

# =====================================================
# DASHBOARD PAGE
# =====================================================
if page == "🏠 Dashboard":

    st.markdown('<div class="main-title">Clear Earth Dashboard 🌍</div>', unsafe_allow_html=True)
    st.write("Smart Waste Monitoring & AI Powered Detection System")

    st.markdown("---")
    st.subheader("⚠️ Why Smart Management Matters")

    with st.expander("🌍 Pollution"):
        st.write("""
        • Air & water contamination  
        • Wildlife destruction  
        • Soil degradation  
        """)

    with st.expander("🌡️ Warming"):
        st.write("""
        • Methane from landfills  
        • Global temperature rise  
        • Extreme weather  
        """)

    with st.expander("🏥 Health"):
        st.write("""
        • Infectious disease spread  
        • Respiratory issues  
        • Water contamination  
        """)

    with st.expander("🐋 Marine"):
        st.write("""
        • Ocean plastic damage  
        • Fish ingest waste  
        • Ecosystem imbalance  
        """)

    with st.expander("💰 Economy"):
        st.write("""
        • Cleanup costs  
        • Tourism loss  
        • Healthcare burden  
        """)

    st.info("💡 AI uses edge detection to confirm bin overflow and reduce false alerts.")

# =====================================================
# AI DETECTION PAGE (LIVE CAMERA)
# =====================================================
elif page == "🧠 AI Detection":

    st.markdown('<div class="main-title">Smart Bin Detection</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("⚙️ Bin Configuration")

        bin_id = st.text_input("Bin ID", "BIN_01")
        location = st.text_input("Location", "Zone A")
        latitude = st.text_input("Latitude", "13.0827")
        longitude = st.text_input("Longitude", "80.2707")
        weight = st.slider("Current Weight (kg)", 0.0, 30.0, 5.0, 0.5)

    with col2:
        st.subheader("📷 Live Camera")

        camera_image = st.camera_input("Capture Bin Image")

    # =================================================
    # IMAGE DETECTION FUNCTION
    # =================================================
    def detect_from_image(image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 50, 150)
        edge_density = np.count_nonzero(edges) / edges.size

        if edge_density > 0.07:
            return "FULL"
        else:
            return "NOT FULL"

    fill_percent = min((weight / MAX_CAPACITY) * 100, 100)
    weight_status = "FULL" if fill_percent >= FULL_THRESHOLD else "NOT FULL"

    image_status = "NOT PROVIDED"

    if camera_image:
        img = Image.open(camera_image)
        st.image(img, caption="Captured Image", width=400)

        img_np = np.array(img)
        img_np = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

        image_status = detect_from_image(img_np)

    # FINAL DECISION
    if weight_status == "FULL" or image_status == "FULL":
        final_status = "FULL"
    else:
        final_status = "NOT FULL"

    st.markdown("---")
    st.subheader("📊 Detection Result")

    if final_status == "FULL":
        st.markdown('<p class="status-full">🚨 BIN FULL - Pickup Required</p>', unsafe_allow_html=True)
    else:
        st.markdown('<p class="status-ok">✅ BIN NORMAL</p>', unsafe_allow_html=True)

    st.progress(int(fill_percent))
    st.write(f"Fill Level: {fill_percent:.1f}%")

    # SAVE LOG
    if st.button("💾 Save Log"):
        df = pd.read_csv(ALERT_FILE)

        new_row = pd.DataFrame([{
            "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Bin ID": bin_id,
            "Location": location,
            "Latitude": latitude,
            "Longitude": longitude,
            "Weight (kg)": weight,
            "Fill %": round(fill_percent, 1),
            "Image Status": image_status,
            "Final Status": final_status
        }])

        df = pd.concat([df, new_row], ignore_index=True)
        df.to_csv(ALERT_FILE, index=False)

        st.success("Data Logged Successfully!")

# =====================================================
# ADMIN MONITOR PAGE
# =====================================================
elif page == "📊 Admin Monitor":

    st.markdown('<div class="main-title">Central Monitoring</div>', unsafe_allow_html=True)

    df = pd.read_csv(ALERT_FILE)

    if df.empty:
        st.info("No logs available.")
    else:
        col1, col2, col3 = st.columns(3)

        col1.metric("Total Logs", len(df))
        col2.metric("🚨 Critical Bins", len(df[df["Final Status"] == "FULL"]))
        col3.metric("✅ Safe Bins", len(df[df["Final Status"] == "NOT FULL"]))

        st.markdown("---")
        st.subheader("🗺️ Bin Locations")

        df["Latitude"] = pd.to_numeric(df["Latitude"], errors='coerce')
        df["Longitude"] = pd.to_numeric(df["Longitude"], errors='coerce')
        map_df = df.dropna(subset=["Latitude", "Longitude"])

        if not map_df.empty:
            st.map(map_df.rename(columns={"Latitude": "lat", "Longitude": "lon"}))

        st.markdown("---")
        st.subheader("📋 Log Data")
        st.dataframe(df, use_container_width=True)

        if st.button("🧹 Clear Logs"):
            df.iloc[0:0].to_csv(ALERT_FILE, index=False)
            st.success("Logs Cleared!")
            st.rerun()

# =====================================================
# FOOTER
# =====================================================
st.markdown("---")
st.markdown("### 🌱 A Cleaner Earth Starts With Smart Monitoring")
