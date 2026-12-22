physics-motion-game/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── history.csv   (ระบบจะสร้างให้อัตโนมัติหากยังไม่มี)
streamlit>=1.35.0
pandas>=2.0.0
from datetime import datetime
from pathlib import Path
import random
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ภารกิจพิชิตสูตรการเคลื่อนที่แนวตรง",
    page_icon="🚀",
    layout="wide",
)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
HISTORY_FILE = DATA_DIR / "history.csv"

UNIT_CONVERSION = {
    "m": 1.0,
    "km": 1000.0,
    "m/s": 1.0,
    "km/h": 1.0 / 3.6,
    "m/s^2": 1.0,
    "s": 1.0,
}

UNIT_LABELS = {
    "m": "เมตร (m)",
    "km": "กิโลเมตร (km)",
    "m/s": "เมตรต่อวินาที (m/s)",
    "km/h": "กิโลเมตรต่อชั่วโมง (km/h)",
    "m/s^2": "เมตรต่อวินาที² (m/s^2)",
    "s": "วินาที (s)",
}


def load_history() -> pd.DataFrame:
    columns = ["ชื่อผู้ใช้งาน", "โจทย์", "คำตอบที่กรอก", "หน่วย", "คะแนน", "เหรียญรางวัล", "วันที่/เวลา"]
    if HISTORY_FILE.exists():
        try:
            df = pd.read_csv(HISTORY_FILE)
            for col in columns:
                if col not in df.columns:
                    df[col] = ""
            return df[columns]
        except Exception:
            return pd.DataFrame(columns=columns)
    return pd.DataFrame(columns=columns)


def save_record(record: dict) -> None:
    df = load_history()
    df = pd.concat([df, pd.DataFrame([record])], ignore_index=True)
    df.to_csv(HISTORY_FILE, index=False, encoding="utf-8-sig")


def get_medal(score: int, max_score: int = 100) -> str:
    ratio = (score / max_score) * 100 if max_score > 0 else 0
    if ratio >= 80:
        return "เหรียญทอง (Gold)"
    if ratio >= 50:
        return "เหรียญเงิน (Silver)"
    return "เหรียญทองแดง (Bronze)"


def generate_question() -> dict:
    q_type = random.choice(["v_st", "v_uat", "s_uvat", "v2_u2as"])

    if q_type == "v_st":
        s = random.choice([60, 100, 120, 150, 200, 240, 300])
        t = random.choice([10, 15, 20, 25, 30])
        ans = s / t
        return {
            "level": "ง่าย",
            "formula": "v = s / t",
            "text": f"วัตถุเคลื่อนที่ด้วยอัตราเร็วคงที่เป็นระยะทาง {s} เมตร ในเวลา {t} วินาที จงหาความเร็ว (v)",
            "answer": ans,
            "base_unit": "m/s",
            "unit_options": ["m/s", "km/h"],
            "points": 10,
        }

    if q_type == "v_uat":
        u = random.choice([0, 5, 10, 15])
        a = random.choice([2, 2.5, 3, 4, 5])
        t = random.choice([4, 5, 6, 8, 10])
        ans = u + a * t
        return {
            "level": "ปานกลาง",
            "formula": "v = u + at",
            "text": f"รถยนต์เคลื่อนที่ด้วยความเร่งคงที่ {a} m/s² โดยมีต้นทาง u = {u} m/s เป็นเวลา {t} วินาที จงหาความเร็วปลาย (v)",
            "answer": ans,
            "base_unit": "m/s",
            "unit_options": ["m/s", "km/h"],
            "points": 15,
        }

    if q_type == "s_uvat":
        u = random.choice([0, 4, 6, 10])
        a = random.choice([2, 3, 4])
        t = random.choice([3, 4, 5, 6])
        ans = u * t + 0.5 * a * (t ** 2)
        return {
            "level": "ปานกลาง",
            "formula": "s = ut + 1/2at²",
            "text": f"วัตถุเริ่มเคลื่อนที่ด้วยความเร็วต้น u = {u} m/s และความเร่งคงที่ a = {a} m/s² นาน {t} วินาที จงหาการกระจัด (s)",
            "answer": ans,
            "base_unit": "m",
            "unit_options": ["m", "km"],
            "points": 20,
        }

    u = random.choice([0, 10, 20])
    a = random.choice([2, 4, 5, 8])
    s = random.choice([25, 40, 50, 100])
    v = (u ** 2 + 2 * a * s) ** 0.5
    return {
        "level": "ท้าทาย",
        "formula": "v² = u² + 2as",
        "text": f"วัตถุมีความเร็วต้น u = {u} m/s เคลื่อนที่ด้วยความเร่ง a = {a} m/s² เป็นระยะทาง s = {s} m จงหาความเร็วปลาย (v)",
        "answer": v,
        "base_unit": "m/s",
        "unit_options": ["m/s", "km/h"],
        "points": 25,
    }


# --- Session State ---
if "username" not in st.session_state:
    st.session_state.username = ""
if "question" not in st.session_state:
    st.session_state.question = generate_question()
if "score" not in st.session_state:
    st.session_state.score = 0
if "total_q" not in st.session_state:
    st.session_state.total_q = 0
if "correct_q" not in st.session_state:
    st.session_state.correct_q = 0
if "answered_current" not in st.session_state:
    st.session_state.answered_current = False

# --- Header ---
st.title("🚀 ภารกิจพิชิตสูตรการเคลื่อนที่แนวตรง")
st.caption("ระบบฝึกทักษะฟิสิกส์ (Python + Streamlit) — โครงงานคอมพิวเตอร์ ม.4/9")

# --- Sidebar: ผู้ใช้งาน & สรุป ---
with st.sidebar:
    st.header("1. ข้อมูลผู้ใช้งาน")
    name_input = st.text_input("ชื่อผู้ใช้งาน", value=st.session_state.username, placeholder="เช่น สมชาย ใจดี")
    if st.button("บันทึกชื่อผู้ใช้งาน", use_container_width=True):
        st.session_state.username = name_input.strip()
        st.success(f"พร้อมเล่นแล้ว: {st.session_state.username}" if st.session_state.username else "กรุณากรอกชื่อ")

    st.divider()
    st.header("สรุปผลรอบนี้")
    st.metric("คะแนนสะสม", f"{st.session_state.score} คะแนน")
    st.metric("ตอบถูก / ข้อที่ทำ", f"{st.session_state.correct_q} / {st.session_state.total_q}")
    st.info(f"ระดับเหรียญปัจจุบัน: **{get_medal(st.session_state.score)}**")

    if st.button("เริ่มรอบใหม่ (รีเซ็ตคะแนน)", use_container_width=True):
        st.session_state.score = 0
        st.session_state.total_q = 0
        st.session_state.correct_q = 0
        st.session_state.answered_current = False
        st.session_state.question = generate_question()
        st.rerun()

# --- Main Tabs ---
tab_game, tab_history = st.tabs(["🎮 ทำโจทย์คำนวณ", "📊 ประวัติและตารางคะแนน"])

with tab_game:
    active_user = st.session_state.username or name_input.strip()
    if not active_user:
        st.warning("กรุณากรอก **ชื่อผู้ใช้งาน** ที่แถบด้านซ้ายก่อนเริ่มทำภารกิจ")

    q = st.session_state.question
    col_a, col_b = st.columns([3, 1])
    with col_a:
        st.subheader(f"โจทย์สุ่ม (ระดับ: {q['level']} | +{q['points']} คะแนน)")
    with col_b:
        if st.button("🎲 สุ่มโจทย์ใหม่", use_container_width=True):
            st.session_state.question = generate_question()
            st.session_state.answered_current = False
            st.rerun()

    st.write(q["text"])
    with st.expander("ดูใบ้สูตร (ลดความกดดันตอนฝึก)"):
        st.code(q["formula"], language="text")

    c1, c2 = st.columns([2, 1])
    with c1:
        user_val = st.number_input("กรอกคำตอบ (ตัวเลข)", value=0.0, step=0.5, format="%.2f")
    with c2:
        chosen_unit = st.selectbox(
            "เลือกหน่วย",
            options=q["unit_options"],
            format_func=lambda u: UNIT_LABELS.get(u, u),
        )

    if st.button("✅ ตรวจคำตอบ", type="primary", disabled=st.session_state.answered_current):
        converted_val = user_val * UNIT_CONVERSION[chosen_unit]
        expected_val = q["answer"]
        is_correct = abs(converted_val - expected_val) <= max(0.05 * abs(expected_val), 0.1)

        st.session_state.total_q += 1
        st.session_state.answered_current = True

        if is_correct:
            st.session_state.score += q["points"]
            st.session_state.correct_q += 1
            st.success(f"ถูกต้อง! +{q['points']} คะแนน (คำตอบอ้างอิง ≈ {expected_val:.2f} {q['base_unit']})")
        else:
            st.error(f"ยังไม่ถูกต้อง คำตอบที่ควรได้คือ ≈ {expected_val:.2f} {q['base_unit']} (ลองกด 'สุ่มโจทย์ใหม่' เพื่อฝึกต่อ)")

        medal_now = get_medal(st.session_state.score)
        save_record(
            {
                "ชื่อผู้ใช้งาน": active_user or "ไม่ระบุชื่อ",
                "โจทย์": q["text"],
                "คำตอบที่กรอก": user_val,
                "หน่วย": UNIT_LABELS.get(chosen_unit, chosen_unit),
                "คะแนน": st.session_state.score,
                "เหรียญรางวัล": medal_now,
                "วันที่/เวลา": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

with tab_history:
    st.subheader("ตารางประวัติการทำแบบทดสอบ")
    history_df = load_history()

    if history_df.empty:
        st.info("ยังไม่มีประวัติการบันทึก ลองตอบคำถามในแท็บแรกดูครับ")
    else:
        search = st.text_input("ค้นหาชื่อผู้ใช้งาน", placeholder="พิมพ์ชื่อเพื่อกรอง...")
        filtered = history_df[history_df["ชื่อผู้ใช้งาน"].astype(str).str.contains(search, case=False, na=False)] if search else history_df
        st.dataframe(filtered.iloc[::-1], use_container_width=True, hide_index=True)

        csv_bytes = filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="⬇️ ส่งออกข้อมูล (CSV)",
            data=csv_bytes,
            file_name="motion_game_history.csv",
            mime="text/csv",
        )
