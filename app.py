import streamlit as st
from ultralytics import YOLO
from PIL import Image
import cv2
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# 1. การตั้งค่าหน้าเว็บหลัก
st.set_page_config(page_title="RICE QC TERMINAL | ENTERPRISE", page_icon="🏭", layout="wide", initial_sidebar_state="expanded")

# 2. Custom CSS สำหรับ Dark Mode และส่วนแสดงผลข้อมูล
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {
        font-family: 'Chakra Petch', sans-serif;
        background-color: #1e293b; 
        color: #f8fafc;
    }

    #MainMenu, footer, header {visibility: hidden;}
    
    /* ปุ่ม Execute */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #00c6ff 0%, #0072ff 100%);
        color: white;
        border-radius: 4px;
        height: 60px;
        font-size: 22px;
        font-weight: 700;
        border: none;
        box-shadow: 0 0 15px rgba(0, 198, 255, 0.4);
        text-transform: uppercase;
        letter-spacing: 2px;
        transition: 0.3s;
    }
    div.stButton > button:first-child:hover {
        box-shadow: 0 0 25px rgba(0, 198, 255, 0.7);
        transform: scale(1.02);
    }

    /* กล่องข้อมูล (Cards) */
    .css-card {
        background: rgba(51, 65, 85, 0.8);
        border: 1px solid #475569;
        border-radius: 8px;
        padding: 20px;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
        margin-bottom: 20px;
    }

    /* Metric Containers พื้นหลังแถบข้อมูล */
    [data-testid="metric-container"] {
        background-color: #334155;
        border-radius: 8px;
        padding: 15px;
        border-left: 5px solid #3b82f6;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    [data-testid="metric-container"]:has(div:contains("ข้าวสมบูรณ์")) { border-left-color: #10b981; }
    [data-testid="metric-container"]:has(div:contains("ข้าวหัก")) { border-left-color: #f59e0b; }
    [data-testid="metric-container"]:has(div:contains("ข้าวเสีย")) { border-left-color: #ef4444; }

    /* ปรับความชัดของตัวเลขและข้อความใน Metric */
    [data-testid="stMetricValue"] > div {
        color: #ffffff !important;
        font-size: 45px !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricLabel"] {
        color: #e2e8f0 !important;
        font-size: 18px !important;
        font-weight: 600 !important;
    }

    /* ปรับแต่งข้อความ Label ของ Slider (Confidence Threshold) ให้ชัดเจน */
    [data-testid="stWidgetLabel"] p {
        color: #f8fafc !important;
        font-size: 16px !important;
        font-weight: 600 !important;
    }

    /* Header */
    .terminal-header {
        background: #334155;
        border-bottom: 2px solid #3b82f6;
        padding: 20px;
        border-radius: 8px;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .terminal-title {
        font-size: 28px;
        font-weight: 700;
        color: #60a5fa;
        margin: 0;
        text-transform: uppercase;
    }
    .terminal-subtitle {
        color: #cbd5e1;
        font-size: 14px;
        margin: 0;
        letter-spacing: 1px;
    }
    .status-badge {
        background: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid #10b981;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 14px;
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.2);
    }
    
    /* ปรับแต่งกล่องอัปโหลดไฟล์ (File Uploader) */
    [data-testid="stFileUploadDropzone"] {
        background-color: #1e293b !important;
        border: 2px dashed #64748b !important;
    }
    [data-testid="stFileUploadDropzone"] div {
        color: #cbd5e1 !important;
    }
    [data-testid="stFileUploadDropzone"] button {
        background-color: #3b82f6 !important;
        color: white !important;
        border: none !important;
        border-radius: 4px !important;
    }
    [data-testid="stFileUploadDropzone"] button:hover {
        background-color: #2563eb !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Header (พร้อมระบบนาฬิกา Real-time แก้ไขรูปแบบ HTML บรรทัดเดียว)
clock_html = "<iframe srcdoc=\"<html><head><style>@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;600;700&display=swap');body {margin: 0; padding: 0; background-color: transparent; color: #94a3b8; font-family: 'Chakra Petch', sans-serif; font-size: 12px; text-align: right; overflow: hidden;}</style></head><body><div id='clock'></div><script>function updateClock(){let d = new Date();let pad = (n) => n.toString().padStart(2, '0');document.getElementById('clock').innerText = d.getFullYear() + '-' + pad(d.getMonth()+1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds());}setInterval(updateClock, 1000);updateClock();</script></body></html>\" width=\"150\" height=\"20\" style=\"border:none; background:transparent;\" scrolling=\"no\"></iframe>"

st.markdown(f"""
<div class="terminal-header">
    <div>
        <p class="terminal-title">🏭 RICE-Q VISION: AUTONOMOUS QUALITY & VARIETY INSPECTION TERMINAL</p>
        <p class="terminal-subtitle">POWERED BY YOLOV8 DEEP LEARNING ARCHITECTURE</p>
    </div>
    <div style="text-align: right;">
        <span class="status-badge">● SYSTEM ONLINE</span>
        <div style="margin-top: 8px;">
            {clock_html}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# 4. โหลดโมเดล
@st.cache_resource
def load_model():
    return YOLO("best.pt")

try:
    model = load_model()
except Exception:
    st.error("SYSTEM HALTED: Model weight 'best.pt' not found.")
    st.stop()

# 5. แผงควบคุม (Sidebar)
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2103/2103284.png", width=80)
    st.markdown("### 🎛️ Control Panel")
    st.markdown("---")
    confidence = st.slider("Confidence Threshold", 0.1, 1.0, 0.25, 0.05)
    st.markdown("---")
    st.markdown("**System Info:**")
    st.caption("Algorithm: YOLOv8")
    st.caption("Operator: QC-LINE-01")

# 6. พื้นที่ทำงาน (Main Workspace)
col1, col2 = st.columns([1, 1.3], gap="large")

with col1:
    st.markdown('<div class="css-card">', unsafe_allow_html=True)
    st.subheader("📸 1. Input Source")
    uploaded_file = st.file_uploader("Drop image file here (JPG, PNG)", type=["jpg", "png", "jpeg"], label_visibility="collapsed")
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, use_container_width=True, caption="RAW FEED")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="css-card">', unsafe_allow_html=True)
    st.subheader("⚙️ 2. Inference & Analytics")
    
    if uploaded_file is not None:
        if st.button("🚀 INITIATE SCAN"):
            with st.spinner("Processing Matrix..."):
                results = model.predict(source=image, conf=confidence)
                
                res_plotted = results[0].plot()
                res_rgb = cv2.cvtColor(res_plotted, cv2.COLOR_BGR2RGB)
                result_image = Image.fromarray(res_rgb)
                
                names_dict = results[0].names
                detected_classes = [names_dict[int(c)].lower() for c in results[0].boxes.cls]
                total_grains = len(detected_classes)

                st.image(result_image, use_container_width=True, caption="DETECTION MAP")
                
                if total_grains > 0:
                    st.markdown("---")
                    
                    whole = sum(1 for c in detected_classes if 'whole' in c)
                    broken = sum(1 for c in detected_classes if 'broken' in c)
                    unsound = sum(1 for c in detected_classes if 'unsound' in c)
                    
                    whole_per = (whole/total_grains)*100
                    broken_per = (broken/total_grains)*100
                    unsound_per = (unsound/total_grains)*100
                    defect_per = broken_per + unsound_per
                    
                    jasmine_count = sum(1 for c in detected_classes if 'jasmine' in c)
                    sticky_count = sum(1 for c in detected_classes if 'sticky' in c)
                    
                    if jasmine_count > sticky_count:
                        variety_detected = "JASMINE RICE (หอมมะลิ)"
                        v_color = "#3b82f6"
                    elif sticky_count > jasmine_count:
                        variety_detected = "STICKY RICE (ข้าวเหนียว)"
                        v_color = "#f59e0b"
                    elif jasmine_count > 0 and sticky_count > 0:
                        variety_detected = "MIXED (ข้าวผสม)"
                        v_color = "#8b5cf6"
                    else:
                        variety_detected = "UNKNOWN"
                        v_color = "#64748b"

                    if whole_per >= 80:
                        grade_text = "ดี (GOOD)"
                        grade_color = "#10b981"
                        grade_reason = f"ผ่านเกณฑ์: สัดส่วนข้าวสมบูรณ์ {whole_per:.1f}% (มาตรฐาน ≥ 80%)"
                    elif whole_per >= 50:
                        grade_text = "พอใช้ (FAIR)"
                        grade_color = "#f59e0b"
                        grade_reason = f"ตรวจสอบ: พบข้าวบกพร่อง {defect_per:.1f}% (สมบูรณ์ไม่ถึง 80%)"
                    else:
                        grade_text = "แย่ (POOR)"
                        grade_color = "#ef4444"
                        grade_reason = f"ไม่ผ่านเกณฑ์: พบข้าวบกพร่องสูงถึง {defect_per:.1f}% (สมบูรณ์ต่ำกว่า 50%)"
                    
                    c_info1, c_info2 = st.columns(2)
                    with c_info1:
                        st.markdown(f"""
                        <div style="border: 2px solid {v_color}; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; text-align: center; height: 130px; display: flex; flex-direction: column; justify-content: center;">
                            <span style="color: #cbd5e1; font-size: 14px;">PRIMARY VARIETY</span>
                            <span style="color: {v_color}; font-size: 20px; font-weight: 700; margin-top: 5px;">{variety_detected}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    with c_info2:
                        st.markdown(f"""
                        <div style="border: 2px solid {grade_color}; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; text-align: center; height: 130px; display: flex; flex-direction: column; justify-content: center;">
                            <span style="color: #cbd5e1; font-size: 14px;">OVERALL GRADE</span>
                            <span style="color: {grade_color}; font-size: 26px; font-weight: 700;">{grade_text}</span>
                            <span style="color: #94a3b8; font-size: 12px; margin-top: 5px;">{grade_reason}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    m1, m2, m3 = st.columns(3)
                    m1.metric("ข้าวสมบูรณ์ (Whole)", f"{whole}", f"{whole_per:.1f}%")
                    m2.metric("ข้าวหัก (Broken)", f"{broken}", f"{broken_per:.1f}%")
                    m3.metric("ข้าวเสีย (Unsound)", f"{unsound}", f"{unsound_per:.1f}%")

                    st.markdown("---")
                    c_chart1, c_chart2 = st.columns(2)
                    
                    with c_chart1:
                        fig_gauge = go.Figure(go.Indicator(
                            mode = "gauge+number",
                            value = whole_per,
                            title = {'text': "Quality Score (สมบูรณ์)", 'font': {'color': "#cbd5e1"}},
                            number = {'suffix': "%", 'font': {'color': "#f8fafc"}},
                            gauge = {
                                'axis': {'range': [0, 100], 'tickmode': 'array', 'tickvals': [0, 50, 100], 'ticktext': ['0', '50', '100'], 'tickcolor': "#475569"},
                                'bar': {'color': "#10b981"},
                                'bgcolor': "#1e293b",
                                'borderwidth': 2,
                                'bordercolor': "#475569",
                                'steps': [
                                    {'range': [0, 50], 'color': "rgba(239, 68, 68, 0.2)"},
                                    {'range': [50, 80], 'color': "rgba(245, 158, 11, 0.2)"},
                                    {'range': [80, 100], 'color': "rgba(16, 185, 129, 0.2)"}],
                            }
                        ))
                        fig_gauge.update_layout(height=250, margin=dict(l=30, r=50, t=40, b=20), paper_bgcolor="rgba(0,0,0,0)", font={'color': "#f8fafc"})
                        st.plotly_chart(fig_gauge, use_container_width=True)
                        
                    with c_chart2:
                        df = pd.DataFrame({"Category": ["Whole", "Broken", "Unsound"], "Count": [whole, broken, unsound]})
                        fig_pie = px.pie(df, values='Count', names='Category', hole=0.6,
                                         color='Category', color_discrete_map={"Whole": "#10b981", "Broken": "#f59e0b", "Unsound": "#ef4444"})
                        fig_pie.update_layout(height=250, margin=dict(l=0, r=0, t=40, b=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font={'color': "#f8fafc"}, showlegend=False)
                        fig_pie.add_annotation(text=f"Total<br>{total_grains}", x=0.5, y=0.5, font_size=20, showarrow=False, font_color="#f8fafc")
                        st.plotly_chart(fig_pie, use_container_width=True)

                    # ระบบ Debug เพื่อตรวจสอบชื่อคลาสที่แท้จริง
                    st.markdown(f"<div style='color: #475569; font-size: 12px; text-align: right; margin-top: 20px;'>SYSTEM DEBUG - DETECTED CLASSES: {list(set(detected_classes))}</div>", unsafe_allow_html=True)
                        
                else:
                    st.warning("No detection. Adjust confidence threshold.")
    st.markdown('</div>', unsafe_allow_html=True)