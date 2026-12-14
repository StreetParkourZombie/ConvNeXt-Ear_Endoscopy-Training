"""Demo Streamlit — năm mô hình A/B/C/D/E theo slide.

Chạy:
    .venv\\Scripts\\python.exe -m streamlit run app\\streamlit_demo.py --server.port 8501

A/B/C/D/E là tên hiển thị theo slide. Checkpoint internal tương ứng a/b/c/d/g.
"""
from __future__ import annotations

import importlib.util
import sys
from io import BytesIO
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
        ".venv\\\\Scripts\\\\python.exe -m streamlit run app\\\\streamlit_demo.py"
    )
    st.stop()

from app.inference import (  # noqa: E402
    CLASSES,
    DISPLAY_ORDER,
    MODEL_SPECS,
    MODEL_BY_LABEL,
    TEST_DIR,
    UNCERTAINTY_NAMES,
    list_sample_images,
    load_model,
    load_summary,
    predict,
)


@st.cache_resource(show_spinner=False)
def cached_load_model(internal: str):
    return load_model(internal)


@st.cache_data(show_spinner=False)
def cached_samples():
    return list_sample_images()


@st.cache_data(show_spinner=False)
def cached_summary(internal: str):
    return load_summary(internal)


def _probability_frame(probs: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame([
        {
            "Lớp": CLASSES[int(idx)],
            "Xác suất": f"{float(probs[int(idx)]) * 100:.2f}%",
        }
        for idx in np.argsort(-probs)
    ])


def _format_number(value, digits: int, suffix: str = "") -> str:
    if value is None:
        return "—"
    try:
        text = f"{float(value):.{digits}f}".replace(".", ",")
    except (TypeError, ValueError):
        text = str(value)
    return text + suffix


def _model_options() -> list[str]:
    return [
        f"{MODEL_SPECS[internal].label} — {MODEL_SPECS[internal].name}"
        for internal in DISPLAY_ORDER
    ]


def _selected_spec(option: str):
    label = option.split(" — ", 1)[0]
    return MODEL_BY_LABEL[label]


def _render_summary(internal: str) -> None:
    summary = cached_summary(internal)
    parts = [
        f"Test accuracy: {_format_number(summary['accuracy'], 4)}",
        f"Test macro-F1: {_format_number(summary['macro_f1'], 4)}",
        f"Val macro-F1: {_format_number(summary['val_f1'], 4)}",
        f"Params: {_format_number((summary['params'] or 0) / 1e6, 2)}M",
    ]
    if summary["latency"] is not None and str(summary["latency"]).strip():
        text = str(summary["latency"])
        if text.replace(".", "", 1).replace(",", "", 1).isdigit():
            text = f"{float(text.replace(',', '.')):.2f}".replace(".", ",") + " ms"
        parts.append(f"Latency: {text}")
    st.write(" · ".join(parts))


def _select_image(samples, mode: str):
    source_name = ""
    image = None
    if mode == "Ảnh mẫu":
        if not samples:
            st.error(f"Không thấy ảnh mẫu trong {TEST_DIR}")
            return source_name, image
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
    return source_name, image


def _render_attention_tab(result, mode: str) -> None:
    if mode == "Gate/uncertainty":
        aux = result["aux"]
        if aux is None:
            st.error("Checkpoint không trả thông tin gate/uncertainty.")
            return
        gate = pd.DataFrame({
            "Thành phần": ["ConvNeXt semantic", "ResNet texture"],
            "Trọng số gate": [f"{float(x) * 100:.2f}%" for x in aux["gate_weights"]],
        })
        st.write("**Trọng số góp phần vào fusion**")
        st.dataframe(gate, hide_index=True, width="stretch")
        st.bar_chart(
            pd.Series(aux["gate_weights"], index=["Semantic", "Texture"]),
            width="stretch",
        )
        st.write("**Độ bất định từ từng nhánh**")
        rows = []
        for index, branch in enumerate(("Semantic", "Texture")):
            values = aux[f"uncertainty_{'sem' if index == 0 else 'tex'}"]
            rows.append({
                "Nhánh": branch,
                **{name: f"{float(value):.4f}" for name, value in zip(UNCERTAINTY_NAMES, values)},
            })
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.metric(
            "JS disagreement giữa hai nhánh",
            f"{aux['js_disagreement']:.4f}",
        )
        st.caption(
            "Đây là trọng số/độ bất định tại mức ảnh. Không phải bản đồ không gian."
        )
        return

    overlay = result["native_attention"] if mode == "Cross-attention" else result["gradcam"]
    if overlay is None:
        st.error("Không có bản đồ cho chế độ này.")
        return
    if mode == "Cross-attention":
        label = "Cross-attention native (14x14, mean heads)"
        note = (
            "Đây là attention map thật từ model D. Attention cao không đồng nghĩa vị trí tổn thương."
        )
    else:
        label = "Grad-CAM (saliency sau khi huấn luyện)"
        note = (
            "Grad-CAM là giải thích hồi quy gradient, không phải cross-attention native. "
            "Chỉ cho thấy vùng ảnh ảnh hưởng lớn đến lớp dự đoán."
        )
    st.image(overlay, width="stretch")
    st.caption(label)
    st.caption(note)


def _render_result(model, spec, image, mode: str) -> None:
    try:
        with st.spinner("Đang dự đoán..."):
            result = predict(model, spec, image, mode)
    except Exception as exc:
        st.error(f"Lỗi inference: {exc}")
        return

    probs = result["probs"]
    st.write(f"Dự đoán: {result['label']} ({float(probs.max()) * 100:.2f}%)")
    col_image, col_prob, col_overlay = st.columns(3)
    with col_image:
        st.write("**Ảnh gốc**")
        st.image(result["rgb"], width="stretch")
    with col_prob:
        st.write("**Xác suất**")
        st.bar_chart(pd.Series(probs, index=CLASSES), width="stretch")
    with col_overlay:
        st.write(f"**Giải thích: {mode}**")
        _render_attention_tab(result, mode)

    st.write("**Xác suất từng lớp**")
    st.dataframe(_probability_frame(probs), hide_index=True, width="stretch")


st.title("Demo phân loại ảnh tai — A/B/C/D/E")

with st.sidebar:
    st.header("Chọn mô hình")
    model_option = st.selectbox("Mô hình", _model_options())
    spec = _selected_spec(model_option)
    st.write(f"**{spec.label}. {spec.name}**")
    st.caption(spec.how_it_reads)

    st.header("Chọn ảnh")
    mode = st.radio("Nguồn ảnh", ["Ảnh mẫu", "Upload"])

model, device = None, None
model_error = None
try:
    with st.spinner(f"Đang nạp model {spec.label}..."):
        model, device = cached_load_model(spec.internal)
except Exception as exc:
    model_error = exc

device_name = str(device) if device is not None else "—"
_render_summary(spec.internal)

with st.sidebar:
    st.write(f"Thiết bị: {device_name}")
    if model_error is not None:
        st.error(f"Không nạp được model: {model_error}")

source_name, image = _select_image(cached_samples(), mode)
if source_name:
    st.write(f"Ảnh: {source_name}")

if image is None:
    st.write("Chọn ảnh để xem kết quả.")
elif model_error is not None or model is None:
    st.error("Model chưa sẵn sàng. Kiểm tra checkpoint.")
else:
    explanation_mode = st.radio(
        "Cách xem thông tin mô hình chú ý",
        list(spec.explanation_modes),
        horizontal=True,
    )
    _render_result(model, spec, image, explanation_mode)

st.caption(
    "MAD=1. A/B/C/D/E là tên trình bày theo slide; checkpoint gốc là A/B/C/D/G (internal a/b/c/d/g). "
    "Bản đồ/độ bất định chỉ để quan sát hành vi mô hình, không dùng làm bằng chứng định vị bệnh."
)
