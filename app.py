import streamlit as st
from ultralytics import YOLO
from PIL import Image
import numpy as np

st.set_page_config(page_title="Détection de plaques Y3", page_icon="🚗", layout="centered")

st.title("🚗 Détection de plaques d'immatriculation")
st.markdown("Projet Y3 — Master 2 IA. Téléversez une photo de véhicule pour localiser la plaque.")

@st.cache_resource
def load_model():
    return YOLO("best.pt")

try:
    model = load_model()
    st.success("Modèle YOLO11n chargé avec succès.")
except Exception as e:
    st.error(f"Erreur de chargement du modèle : {e}")
    st.stop()

uploaded_file = st.file_uploader("Choisissez une image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Image téléversée", use_container_width=True)

    with st.spinner("Détection en cours..."):
        results = model(image)
        annotated = results[0].plot()
        annotated_rgb = annotated[..., ::-1]
        st.image(annotated_rgb, caption="Plaque(s) détectée(s)", use_container_width=True)

        boxes = results[0].boxes
        if len(boxes) > 0:
            best = boxes[boxes.conf.argmax()]
            x1, y1, x2, y2 = map(int, best.xyxy[0].tolist())
            conf = float(best.conf[0])

            img_array = np.array(image)
            h, w = img_array.shape[:2]
            x1c, y1c = max(0, x1 - 5), max(0, y1 - 5)
            x2c, y2c = min(w, x2 + 5), min(h, y2 + 5)
            crop = img_array[y1c:y2c, x1c:x2c]

            if crop.size > 0:
                st.image(crop, caption=f"Plaque recadrée (confiance : {conf:.1%})", use_container_width=True)
        else:
            st.warning("Aucune plaque détectée sur cette image.")