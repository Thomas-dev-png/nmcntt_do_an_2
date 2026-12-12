import streamlit as st
import requests
import yake

st.set_page_config(page_title="BookLens AI - Đồ án 2", page_icon="📚", layout="wide")
st.title("📚 Hệ Thống Tìm Kiếm Thông Tin Sách Qua Ảnh Bìa")
st.caption("Giai đoạn 1: OCR.space API  |  Giai đoạn 2: YAKE (Yet Another Keyword Extractor)")

# --- THANH CẤU HÌNH BÊN TRÁI ---
with st.sidebar:
    st.header("⚙️ Cấu hình hệ thống")
    api_key = st.text_input("OCR.space API Key:", value="", type="password", placeholder="Dán API Key của bạn vào đây...")
    lang_ocr = st.selectbox("Ngôn ngữ OCR:", ["vie", "eng"], index=0)
    engine_ocr = st.selectbox("OCR Engine:", ["2", "1"], index=0, help="Engine 2 nhận diện chữ nghệ thuật trên bìa sách tốt hơn")
    
    st.divider()
    st.subheader("Tham số thuật toán YAKE")
    lang_yake = st.selectbox("Ngôn ngữ YAKE:", ["vi", "en"], index=0)
    max_ngram = st.slider("Độ dài cụm từ khóa tối đa (n-gram):", 1, 4, 3)
    top_k = st.slider("Số lượng từ khóa rút trích:", 3, 10, 5)

# --- GIAO DIỆN CHÍNH ---
col1, col2 = st.columns([1, 1.3])

with col1:
    st.subheader("1️⃣ Tải ảnh bìa sách")
    uploaded_file = st.file_uploader("Chọn ảnh bìa sách (.jpg, .png, .webp)", type=["jpg", "jpeg", "png", "webp"])
    if uploaded_file:
        st.image(uploaded_file, caption="Ảnh bìa đầu vào", use_container_width=True)

with col2:
    st.subheader("2️⃣ Trích xuất văn bản & Từ khóa chính")
    if uploaded_file and st.button("🚀 Chạy OCR.space & Rút từ khóa YAKE", type="primary"):
        if not api_key:
            st.error("⚠️ Vui lòng nhập OCR.space API Key ở thanh bên trái trước khi chạy!")
        else:
            # --- GIAI ĐOẠN 1: GỌI API OCR.SPACE ---
            with st.spinner("Đang gọi OCR.space API trích xuất văn bản..."):
                response = requests.post(
                    "https://api.ocr.space/parse/image",
                    files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
                    data={
                        "apikey": api_key,
                        "language": lang_ocr,
                        "OCREngine": engine_ocr,
                        "isOverlayRequired": False
                    }
                )
                result = response.json()

            if result.get("IsErroredOnProcessing"):
                st.error(f"Lỗi từ OCR.space: {result.get('ErrorMessage')}")
            else:
                raw_text = result["ParsedResults"][0]["ParsedText"].strip()
                st.success("✅ Giai đoạn 1 hoàn tất (OCR.space)")
                edited_text = st.text_area("Văn bản trích xuất được:", value=raw_text, height=150)

                # --- GIAI ĐOẠN 2: CHẠY THƯ VIỆN YAKE CHÍNH CHỦ ---
                kw_extractor = yake.KeywordExtractor(
                    lan=lang_yake,
                    n=max_ngram,
                    dedupLim=0.9,
                    top=top_k,
                    features=None
                )
                keywords = kw_extractor.extract_keywords(edited_text)

                st.success("✅ Giai đoạn 2 hoàn tất (Thư viện YAKE)")
                st.write("**Danh sách từ khóa xếp hạng (Điểm YAKE càng thấp = Độ quan trọng càng cao):**")
                
                for kw, score in keywords:
                    st.markdown(f"- **{kw}** `(YAKE Score: {score:.4f})`")

                # --- GIAI ĐOẠN 3: TÌM KIẾM THÔNG TIN SÁCH ---
                st.divider()
                st.subheader("3️⃣ Tìm kiếm thông tin sách")
                search_query = " ".join([kw for kw, _ in keywords[:2]])
                final_query = st.text_input("Chuỗi từ khóa tìm kiếm:", value=search_query)
                
                q_encoded = requests.utils.quote(final_query)
                c1, c2, c3 = st.columns(3)
                c1.link_button("🔍 Tìm Google", f"https://www.google.com/search?q=sách+{q_encoded}")
                c2.link_button("📖 Google Books", f"https://www.google.com/search?tbm=bks&q={q_encoded}")
                c3.link_button("🛒 Fahasa", f"https://www.fahasa.com/catalogsearch/result/?q={q_encoded}")