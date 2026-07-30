"""
Main Entry Point for Smart Reading Glasses.
Initializes the system logger, loads configuration, instantiates system components,
and starts the core execution event loop.
"""

import time
import sys
import signal
import logging

# Set up main system logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(name)s) %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("smart_glasses.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("Main")

import config
from utils.hardware import HardwareController
from core.vision import CameraController, OCRPipeline, YOLOv11Detector
from core.audio import WhisperTranscriber, PiperSpeechEngine
from core.llm import Gemma3Engine
from core.vlm import LlavaVlmEngine
from core.orchestrator import SystemOrchestrator

def print_banner():
    """Prints a beautiful CLI banner indicating edge services are active."""
    banner = """
  ==============================================================
    SMART READING GLASSES - Raspberry Pi 5 Edge AI Assistant
  ==============================================================
    [Core Systems Status]:
    - OpenCV Camera Capture Stream: ACTIVE
    - Local Multilingual OCR Pipeline: READY
    - YOLOv11 Object Detection Engine: READY
    - Whisper Speech-to-Text Transcribing: READY
    - Standalone Piper TTS Neural Voice: READY
    - 4-bit Gemma 3 Conversational Brain: READY
    - LLaVA Scene Understanding Module: READY
  ==============================================================
    Starting main orchestrator thread...
  """
    print(banner)

def main():
    print_banner()
    
    orchestrator = None
    try:
        # Instantiate system components and start state machine
        orchestrator = SystemOrchestrator(
            hardware_class=HardwareController,
            camera_class=CameraController,
            ocr_class=OCRPipeline,
            yolo_class=YOLOv11Detector,
            whisper_class=WhisperTranscriber,
            piper_class=PiperSpeechEngine,
            gemma_class=Gemma3Engine,
            vlm_class=LlavaVlmEngine
        )
        
        # Keep-alive loop for the main thread
        logger.info("Main thread active. Listening for physical button events/keyboard triggers...")
        while True:
            time.sleep(1.0)
            
    except KeyboardInterrupt:
        logger.info("Termination signal received (Ctrl+C). Cleaning up...")
    except Exception as e:
        logger.critical(f"Unhandled system crash in main loop: {e}", exc_info=True)
    finally:
        if orchestrator:
            orchestrator.shutdown()
        logger.info("Smart Reading Glasses system successfully stopped.")

if __name__ == "__main__":
    main()
