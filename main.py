import streamlit as st
import google.generativeai as genai
from streamlit_mic_recorder import mic_recorder
import pandas as pd

# Cấu hình API từ mục Secrets của Streamlit
if "GOOGLE_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
else:
    st.error("Lỗi: Chưa cài đặt API Key!")

model = genai.GenerativeModel('gemini-1.5-flash')

# Danh sách chủ đề các khối
DATA_TOPICS = {
    "Khối 6": ["My new school", "My favorite room", "My best friend"],
    "Khối 7": ["Hobbies", "Healthy living", "Music and arts"],
    "Khối 8": ["Leisure activities", "Life in the countryside", "Ethnic groups in VN"],
    "Khối 9": ["Local environment", "City life", "Teen stress and pressure"]
}

st.set_page_config(page_title="Thi Nói Tiếng Anh", layout="wide")
st.title("🏆 PHẦN MỀM KIỂM TRA NÓI TIẾNG ANH THCS")

if 'leaderboard' not in st.session_state:
    st.session_state.leaderboard = []

with st.sidebar:
    st.header("CÀI ĐẶT")
    grade = st.selectbox("Chọn Khối:", list(DATA_TOPICS.keys()))
    current_topic = st.selectbox("Chọn chủ đề:", DATA_TOPICS[grade])
    if st.button("Xóa bảng điểm"):
        st.session_state.leaderboard = []
        st.rerun()

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader(f"📍 Chủ đề: {current_topic}")
    name = st.text_input("Tên học sinh:")
    audio = mic_recorder(start_prompt="⏺ BẮT ĐẦU NÓI", stop_prompt="⏹ NỘP BÀI")

    if audio and name:
        with st.spinner("Giám khảo AI đang chấm điểm..."):
            prompt = f"Grade this student '{name}' on topic '{current_topic}'. Return SCORE: [0-10], FEEDBACK: [Vietnamese], TRANSCRIPT: [English]."
            response = model.generate_content([prompt, {"mime_type": "audio/wav", "data": audio['bytes']}])
            
            # Xử lý điểm để đưa vào bảng xếp hạng (tạm tính)
            import re
            scores = re.findall(r"SCORE:\s*(\d+\.?\d*)", response.text)
            final_score = float(scores[0]) if scores else 0.0
            
            st.session_state.leaderboard.append({"Tên": name, "Điểm": final_score})
            st.markdown(response.text)

with col2:
    st.header("📊 BẢNG ĐIỂM")
    if st.session_state.leaderboard:
        st.table(pd.DataFrame(st.session_state.leaderboard).sort_values(by="Điểm", ascending=False))
