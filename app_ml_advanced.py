import streamlit as st
import pandas as pd

# ===== PAGE CONFIG =====
st.set_page_config(page_title="Highway Decision System", layout="wide")

# ===== HEADER =====
col1, col2 = st.columns([1, 6])

with col1:
    st.image("https://upload.wikimedia.org/wikipedia/th/thumb/3/3c/Department_of_Highways_Thailand_Logo.svg/1200px-Department_of_Highways_Thailand_Logo.svg.png", width=80)

with col2:
    st.markdown("""
    <h2>🚧 ตัวอย่างระบบวิเคราะห์การเพิ่มประสิทธิภาพทางหลวง (Decision Model)</h2>
    <div style='color: gray;'>Big Data + Scoring Model เพื่อสนับสนุนการตัดสินใจ</div>
    <div style='text-align:right; font-size:14px; color:gray;'>
    จัดทำโดย นางสาว สุลัดดา ทรัพย์สิน | สำนักแผนงาน
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ===== UPLOAD =====
file = st.file_uploader("📂 อัปโหลดข้อมูล (Excel)", type=["xlsx"])

# ===== FUNCTIONS =====
def calculate_score(df):
    df = df.copy()

    # Normalize
    df['Traffic_n'] = df['Traffic'] / df['Traffic'].max()
    df['Accident_n'] = df['Accident'] / df['Accident'].max()
    df['LOS_n'] = df['LOS'] / df['LOS'].max()

    # Score
    df['Score'] = (
        df['Traffic_n'] * 0.3 +
        df['V_C'] * 0.3 +
        df['Accident_n'] * 0.2 +
        df['LOS_n'] * 0.2
    )

    return df

def decision(row):
    if row['Score'] > 0.75:
        return "ควรขยายเร่งด่วน"
    elif row['Score'] > 0.60:
        return "ควรวางแผน"
    else:
        return "ติดตาม"

def lane_plan(row):
    if row['V_C'] > 1.0 and row['Traffic'] > 20000:
        return "ขยาย 4 → 6 ช่อง"
    elif row['V_C'] > 0.85 and row['Traffic'] > 10000:
        return "ขยาย 2 → 4 ช่อง"
    elif row['LOS'] >= 4:
        return "ปรับปรุงจุดคอขวด"
    else:
        return "ยังไม่จำเป็น"

# ===== MAIN =====
if file:
    df = pd.read_excel(file)

    df = calculate_score(df)

    df['Decision'] = df.apply(decision, axis=1)
    df['Lane Plan'] = df.apply(lane_plan, axis=1)

    df = df.sort_values(by='Score', ascending=False)

    # ===== KPI =====
    k1, k2, k3 = st.columns(3)

    k1.metric("📊 จำนวนสายทาง", len(df))
    k2.metric("🚧 ควรขยาย", (df['Decision'] == "ควรขยายเร่งด่วน").sum())
    k3.metric("🔥 เร่งด่วน (4→6 ช่อง)", (df['Lane Plan'] == "ขยาย 4 → 6 ช่อง").sum())

    st.divider()

    # ===== EXECUTIVE SUMMARY =====
    st.markdown("## 📌 สรุปเพื่อการตัดสินใจ")

    total = len(df)
    expand = (df['Decision'] == "ควรขยายเร่งด่วน").sum()
    high = (df['Lane Plan'] == "ขยาย 4 → 6 ช่อง").sum()

    st.markdown(f"""
- วิเคราะห์ทั้งหมด: **{total} สายทาง**  
- ควรขยาย: **{expand} สายทาง**  
- เร่งด่วนสูง: **{high} สายทาง**
""")

    st.markdown("### 🔥 Top Priority")
    st.dataframe(df.head(5))

    st.divider()

    # ===== TABLE =====
    st.subheader("📊 ผลการวิเคราะห์")
    st.dataframe(df[['Road','Traffic','V_C','LOS','Score','Decision','Lane Plan']])

    st.divider()

    # ===== CHART =====
    st.subheader("📈 Priority Score")
    st.bar_chart(df.set_index('Road')['Score'])

else:
    st.info("📌 กรุณาอัปโหลดไฟล์ Excel")

# ===== FOOTER =====
st.divider()
st.markdown("""
<div style='text-align:center; color:gray; font-size:12px;'>
Decision Model เพื่อสนับสนุนการวางแผนงานทางหลวง | Department of Highways
</div>
""", unsafe_allow_html=True)