import io
import os
from PIL import Image
import streamlit as st
import replicate

st.set_page_config(
    page_title="ClearPixel AI Upscaler",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
.block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;}
.cp-hero {padding: 1.8rem 2rem; border-radius: 22px; background: linear-gradient(120deg,#eef5ff,#fff4e9); margin-bottom: 1.4rem;}
.cp-brand {font-size: 1rem; font-weight: 800; letter-spacing: .08em; color:#3478db;}
.cp-title {font-size: clamp(2rem,5vw,3.5rem); font-weight: 850; line-height:1.05; color:#101828; margin:.5rem 0;}
.cp-sub {font-size:1.05rem; color:#475467; max-width:680px;}
div.stButton > button[kind="primary"] {background:#3478db; border-color:#3478db;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="cp-hero">
  <div class="cp-brand">✦ CLEARPIXEL</div>
  <div class="cp-title">Make every image look its best.</div>
  <div class="cp-sub">AI-powered image upscaling and face restoration. Enlarge images and inspect fine details with a zoomed preview.</div>
</div>
""", unsafe_allow_html=True)

def get_token():
    try:
        return st.secrets.get("REPLICATE_API_TOKEN", "")
    except Exception:
        return os.getenv("REPLICATE_API_TOKEN", "")

with st.sidebar:
    st.header("Enhancement settings")
    scale = st.select_slider("Upscale factor", options=[2, 4, 8], value=4)
    face_enhance = st.toggle("Face restoration (GFPGAN)", value=False)
    st.caption("Face restoration is useful for portraits. It may change facial appearance slightly.")
    st.divider()
    st.caption("Powered by Real-ESRGAN on Replicate. Cloud inference requires an API token and may incur usage charges.")

uploaded = st.file_uploader(
    "Upload an image",
    type=["png", "jpg", "jpeg", "webp", "bmp"],
    help="Choose a PNG, JPG, WEBP or BMP image. For best results, start with the highest-quality original.",
)

if uploaded:
    try:
        original_bytes = uploaded.getvalue()
        original = Image.open(io.BytesIO(original_bytes)).convert("RGB")
        st.caption(f"Original: {original.width:,} × {original.height:,} pixels · {len(original_bytes)/1024/1024:.2f} MB")
        left, right = st.columns(2, gap="large")
        with left:
            st.subheader("Original")
            st.image(original, use_container_width=True)
        with right:
            st.subheader("AI-enhanced result")
            if "enhanced_bytes" in st.session_state and st.session_state.get("source_name") == uploaded.name and st.session_state.get("source_size") == len(original_bytes):
                enhanced = Image.open(io.BytesIO(st.session_state["enhanced_bytes"])).convert("RGB")
                st.image(enhanced, use_container_width=True)
                st.success(f"Enhanced to {enhanced.width:,} × {enhanced.height:,} pixels")
            else:
                st.info("Your enhanced image will appear here after processing.")

        st.markdown("### Inspect details")
        zoom = st.slider("Zoom level", min_value=1.0, max_value=4.0, value=2.0, step=0.25)
        col_a, col_b = st.columns(2, gap="large")
        def center_crop(img, factor):
            if factor <= 1:
                return img
            w, h = img.size
            cw, ch = max(1, int(w/factor)), max(1, int(h/factor))
            x0, y0 = (w-cw)//2, (h-ch)//2
            return img.crop((x0, y0, x0+cw, y0+ch))
        with col_a:
            st.caption("Original — zoomed crop")
            st.image(center_crop(original, zoom), use_container_width=True)
        with col_b:
            st.caption("Enhanced — zoomed crop")
            if "enhanced_bytes" in st.session_state and st.session_state.get("source_name") == uploaded.name and st.session_state.get("source_size") == len(original_bytes):
                st.image(center_crop(enhanced, zoom), use_container_width=True)
            else:
                st.image(center_crop(original, zoom), use_container_width=True)

        if st.button("✨ Enhance with AI", type="primary", use_container_width=True):
            token = get_token()
            if not token:
                st.error("Missing Replicate API token. Add REPLICATE_API_TOKEN in Streamlit app Secrets.")
            else:
                try:
                    os.environ["REPLICATE_API_TOKEN"] = token
                    with st.spinner("Running Real-ESRGAN AI enhancement… this can take a little while."):
                        output = replicate.run(
                            "nightmareai/real-esrgan",
                            input={
                                "image": io.BytesIO(original_bytes),
                                "scale": int(scale),
                                "face_enhance": bool(face_enhance),
                            },
                        )
                        if hasattr(output, "read"):
                            enhanced_bytes = output.read()
                        elif isinstance(output, (list, tuple)) and output and hasattr(output[0], "read"):
                            enhanced_bytes = output[0].read()
                        else:
                            raise RuntimeError("The AI service returned an unexpected output format.")
                        checked = Image.open(io.BytesIO(enhanced_bytes))
                        checked.verify()
                    st.session_state["enhanced_bytes"] = enhanced_bytes
                    st.session_state["source_name"] = uploaded.name
                    st.session_state["source_size"] = len(original_bytes)
                    st.rerun()
                except Exception as exc:
                    st.error(f"AI enhancement failed: {exc}")

        if "enhanced_bytes" in st.session_state and st.session_state.get("source_name") == uploaded.name and st.session_state.get("source_size") == len(original_bytes):
            st.download_button(
                "⬇ Download enhanced PNG",
                data=st.session_state["enhanced_bytes"],
                file_name=f"{Path(uploaded.name).stem}-{scale}x-clearpixel.png",
                mime="image/png",
                type="primary",
                use_container_width=True,
            )
    except Exception as exc:
        st.error(f"Could not open this image: {exc}")
else:
    st.info("Upload an image to begin. ClearPixel keeps the original unchanged and creates a separate enhanced PNG.")

st.divider()
st.caption("Note: AI enhancement can reconstruct plausible details, but it cannot guarantee recovery of the exact original scene. Cloud processing is performed by Replicate; review its privacy and pricing terms before uploading sensitive images.")
