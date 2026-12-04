"""Demo Streamlit — Model D.

Chạy:
    .venv\Scripts\python.exe -m streamlit run app\streamlit_demo.py --server.port 8501
"""
from __future__ import annotations

from io import BytesIO
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(layout="wide", page_title="Demo phân loại ảnh tai")

if importlib.util.find_spec("torch") is None:
    st.error(
        "Python đang dùng thiếu torch. Dùng lệnh sau từ project root: "
        ".venv\\Scripts\\python.exe -m streamlit run app\\streamlit_demo.py"
    )
    st.stop()

from app.inference_d import (  # noqa: E402
    TEST_DIR,
    load_metrics,
    load_model,
    list_sample_images,
    make_attention_overlay,
    predict_with_attention,
)
from src.common.dataset import CLASSES  # noqa: E402


@st.cache_resource(show_spinner=False)
def cached_load_model():
    return load_model()


@st.cache_data(show_spinner=False)
def cached_samples():
    return list_sample_images()


@st.cache_data(show_spinner=False)
def cached_metrics():
    return load_metrics()


def _prob_table(probs: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame([
        {
            "Lớp": CLASSES[int(idx)],
            "Xác suất": f"{float(probs[int(idx)]) * 100:.2f}%",
        }
        for idx in np.argsort(-probs)
    ])


st.title("Demo phân loại ảnh tai")
metrics = cached_metrics()
summary = metrics["metrics"]
st.write(
    f"Accuracy: {summary['accuracy'] * 100:.2f}% · "
    f"Macro-F1: {summary['macro_f1']:.3f} · "
    f"Params: {metrics['n_params'] / 1e6:.2f}M · "
    f"Latency: {metrics['latency_ms']:.2f} ms"
)

model = None
device = None
model_error = None
try:
    with st.spinner("Đang nạp model..."):
        model, device = cached_load_model()
except Exception as exc:
    model_error = exc

device_name = str(device) if device is not None else "—"

with st.sidebar:
    st.header("Chọn ảnh")
    st.write(f"Thiết bị: {device_name}")
    if model_error is not None:
        st.error(f"Không nạp được model: {model_error}")

    mode = st.radio("Nguồn ảnh", ["Ảnh mẫu", "Upload"])

    source_name = ""
    image = None
    if mode == "Ảnh mẫu":
        samples = cached_samples()
        if not samples:
            st.error(f"Không thấy ảnh mẫu trong {TEST_DIR}")
        else:
            class_names = [name for name in CLASSES if any(c == name for c, _ in samples)]
            chosen_class = st.selectbox("Lớp", class_names)
            options = [(name, path) for name, path in samples if name == chosen_class]
            chosen_path = st.selectbox(
                "Ảnh",
                options,
                format_func=lambda item: Path(item[1]).name,
            )
            source_name = f"{Path(chosen_path[1]).name} — nhãn thật: {chosen_class}"
            try:
                image = Image.open(chosen_path[1])
            except (OSError, UnidentifiedImageError) as exc:
                st.error(f"Ảnh mẫu hỏng: {exc}")
    else:
        uploaded = st.file_uploader("File ảnh", type=["jpg", "jpeg", "png"])
        if uploaded is not None:
            source_name = uploaded.name
            try:
                image = Image.open(BytesIO(uploaded.getvalue()))
            except (OSError, UnidentifiedImageError) as exc:
                st.error(f"File không phải ảnh hợp lệ: {exc}")

if source_name:
    st.write(f"Ảnh: {source_name}")

if image is None:
    st.write("Chọn ảnh để xem kết quả.")
elif model_error is not None or model is None:
    st.error("Model chưa sẵn sàng. Kiểm tra checkpoint.")
else:
    try:
        with st.spinner("Đang dự đoán..."):
            pred_label, probs, attn, rgb = predict_with_attention(model, device, image)
        overlay = make_attention_overlay(rgb, attn, alpha=0.5)
    except Exception as exc:
        st.error(f"Lỗi inference: {exc}")
    else:
        st.write(f"Dự đoán: {pred_label} ({float(probs.max()) * 100:.2f}%)")

        col_img, col_prob, col_attn = st.columns(3)
        with col_img:
            st.write("**Ảnh gốc**")
            st.image(rgb, use_container_width=True)
        with col_prob:
            st.write("**Xác suất**")
            st.bar_chart(pd.Series(probs, index=CLASSES), use_container_width=True)
        with col_attn:
            st.write("**Attention map**")
            st.image(overlay, use_container_width=True)

        st.caption(
            "Attention map chỉ cho thấy vùng mô hình chú ý; "
            "chưa xác nhận vị trí tổn thương."
        )

        st.write("**Xác suất từng lớp**")
        st.dataframe(_prob_table(probs), hide_index=True, use_container_width=True)
