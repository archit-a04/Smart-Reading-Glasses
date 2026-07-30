"""
Configuration settings for Smart Reading Glasses.
Contains system-wide parameters, file paths, GPIO pin assignments, and model thresholds.
"""

import os
from pathlib import Path

# Base Directories
BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
AUDIO_OUTPUT_DIR = BASE_DIR / "temp_audio"

# Ensure directories exist
MODEL_DIR.mkdir(exist_ok=True)
AUDIO_OUTPUT_DIR.mkdir(exist_ok=True)

# GPIO Pin Mapping (Raspberry Pi 5 BCM numbering)
GPIO_PINS = {
    "BUTTON_MODE": 17,       # Switch between modes (OCR, Object Detect, Scene Describe, Assist)
    "BUTTON_TRIGGER": 27,    # Trigger current action (e.g., capture frame & process)
    "BUTTON_VOLUME_UP": 22,  # Increase volume
    "BUTTON_VOLUME_DOWN": 23,# Decrease volume
    "LED_STATUS": 24,        # Status LED (blinking = processing, solid = ready)
    "BATTERY_ADC": 4,        # ADC input pin for battery monitoring (via basic SPI or I2C)
}

# Vision Pipeline Config
CAMERA_INDEX = 0             # Index of the CSI camera or USB camera (/dev/video0)
CAMERA_RESOLUTION = (1920, 1080)
CAMERA_WARMUP_FRAMES = 5

OCR_CONFIDENCE_THRESHOLD = 0.5  # Ignore text detections below this confidence
OCR_DEFAULT_LANGUAGE = "en"     # Multilingual support default

YOLO_MODEL_PATH = str(MODEL_DIR / "yolov11n.onnx")
YOLO_CONFIDENCE_THRESHOLD = 0.35
YOLO_IOU_THRESHOLD = 0.45
# Focus classes for obstacle/wearable safety (e.g. person, bicycle, car, door, chair, table, cup, stairs)
YOLO_TARGET_CLASSES = [0, 1, 2, 9, 56, 60, 62, 73]  

# Audio Settings (Whisper & Piper)
WHISPER_MODEL_PATH = str(MODEL_DIR / "whisper-small-en.onnx")
WHISPER_LANGUAGE = "en"
WHISPER_BEAM_SIZE = 5

PIPER_MODEL_PATH = str(MODEL_DIR / "en_US-lessac-medium.onnx")
PIPER_CONFIG_PATH = str(MODEL_DIR / "en_US-lessac-medium.onnx.json")
PIPER_VOICE_RATE = 1.0       # TTS Speed multiplier
PIPER_VOICE_VOLUME = 1.0     # Volume level

# LLM (Gemma 3 4B) Config
GEMMA_MODEL_PATH = str(MODEL_DIR / "gemma3-4b-it-int4.onnx")
GEMMA_MAX_NEW_TOKENS = 256
GEMMA_TEMPERATURE = 0.3
GEMMA_TOP_P = 0.9

# VLM (LLaVA Scene Understanding) Config
LLAVA_MODEL_PATH = str(MODEL_DIR / "llava-phi-3-mini-int4.onnx")
LLAVA_MAX_NEW_TOKENS = 128
LLAVA_TEMPERATURE = 0.5

# System States
class SystemState:
    OCR_READING = "OCR_READING"
    OBJECT_DETECTION = "OBJECT_DETECTION"
    SCENE_UNDERSTANDING = "SCENE_UNDERSTANDING"
    CONVERSATIONAL_ASSISTANT = "CONVERSATIONAL_ASSISTANT"
    IDLE = "IDLE"
