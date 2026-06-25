"""
utils/model_loader.py
Lazy-loads ML models once and provides prediction functions.
"""
import pickle
import numpy as np
import tensorflow as tf
from config import Config

# ── Singletons ─────────────────────────────────────────────────────────────
_disease_model = None
_crop_model    = None
_crop_scaler   = None


def get_disease_model():
    global _disease_model
    if _disease_model is None:
        _disease_model = tf.keras.models.load_model(Config.DISEASE_MODEL_PATH)
    return _disease_model


def get_crop_model():
    global _crop_model
    if _crop_model is None:
        with open(Config.CROP_MODEL_PATH, "rb") as f:
            _crop_model = pickle.load(f)
    return _crop_model


def get_crop_scaler():
    global _crop_scaler
    if _crop_scaler is None:
        with open(Config.CROP_SCALER_PATH, "rb") as f:
            _crop_scaler = pickle.load(f)
    return _crop_scaler


# ── Disease prediction ──────────────────────────────────────────────────────
def predict_disease(image_path: str) -> dict:
    model = get_disease_model()
    image = tf.keras.utils.load_img(image_path, target_size=Config.DISEASE_IMG_SIZE)
    arr   = tf.keras.utils.img_to_array(image)
    arr   = np.expand_dims(arr, axis=0).astype("float32")

    preds      = model.predict(arr, verbose=0)
    idx        = int(np.argmax(preds))
    confidence = float(np.max(preds) * 100)

    return {
        "disease_name": Config.DISEASE_CLASSES[idx],
        "confidence":   round(confidence, 2),
    }


# ── Crop prediction ─────────────────────────────────────────────────────────
CROP_FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

def predict_crop(features: dict) -> str:
    """
    features: dict with keys N, P, K, temperature, humidity, ph, rainfall
    Returns: recommended crop name as string
    """
    model  = get_crop_model()
    scaler = get_crop_scaler()

    input_arr    = np.array([[features[f] for f in CROP_FEATURES]], dtype="float32")
    input_scaled = scaler.transform(input_arr)   # scale before predicting
    prediction   = model.predict(input_scaled)

    return str(prediction[0])