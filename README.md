# Smart Reading Glasses — AI-Powered Assistive Wearable for the Visually Impaired

[![Platform: Raspberry Pi 5](https://img.shields.io/badge/Platform-Raspberry%20Pi%205-red.svg?logo=raspberry-pi)](https://www.raspberrypi.com/)
[![Runtime: ONNX Runtime](https://img.shields.io/badge/Runtime-ONNX%20Runtime-blue.svg?logo=onnx)](https://onnxruntime.ai/)
[![Model: Gemma 3 4B](https://img.shields.io/badge/LLM-Gemma%203%204B%20%284--bit%29-purple.svg)](https://huggingface.co/google/gemma-3-4b-it)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An AI-powered smart assistive wearable designed for real-time, completely **offline** text recognition, scene understanding, object detection, and speech assistance on the **Raspberry Pi 5**. 

This system operates fully at the edge, requiring zero internet connectivity. It achieves low-latency inference within a <2 GB RAM footprint using 4-bit quantized ONNX models.

---

## 👁️ System Overview & Architecture

```mermaid
graph TD
    %% Inputs
    subgraph Inputs [Wearable Inputs]
        CAM[CSI/USB Camera]
        MIC[Wearable Mic]
        BTN[GPIO Buttons:<br>Mode & Trigger]
    end

    %% Orchestrator
    subgraph Core [Edge AI Orchestrator]
        State[System State Machine]
        Vision[Vision Pipeline]
        Audio[Audio Pipeline]
        Brains[Edge AI Inference Engines]
    end

    %% Vision sub-components
    Vision --> OpenCV[OpenCV Frame Capture]
    Vision --> Preproc[Adaptive Preprocessing]
    Vision --> Paddle[PaddleOCR & Tesseract]
    Vision --> YOLO[YOLOv11 Object Detection]

    %% Audio sub-components
    Audio --> Whisper[Whisper Small STT]
    Audio --> Piper[Piper Neural TTS]

    %% Brains
    Brains --> Gemma[Gemma 3 4B IT <br/> ONNX Runtime Int4]
    Brains --> LLaVA[LLaVA Phi 3 <br/> ONNX Runtime Int4]

    %% Outputs
    subgraph Outputs [Wearable Feedback]
        SPK[Speech Audio Output]
        LED[Status LED Indicators]
    end

    %% Signal flows
    BTN -->|Hardware Interupts| State
    CAM -->|Frames| OpenCV
    MIC -->|Audio Buffer| Whisper
    
    State -->|Triggers| Vision
    State -->|Triggers| Audio
    
    Paddle -->|Raw Text| Gemma
    Whisper -->|Query Text| Gemma
    OpenCV -->|Visual Tokens| LLaVA
    
    YOLO -->|Obstacles| State
    LLaVA -->|Scene Descriptions| State
    Gemma -->|Synthesized Assistance| State
    
    State -->|Synthesized Text| Piper
    Piper -->|Audio Signal| SPK
    State -->|Blink Signals| LED
```

---

## ✨ Features

- **Optimized Vision Pipeline:** Integrates **PaddleOCR** for high-accuracy tabular and structured text recognition, with a **Tesseract OCR** fallback. Features automatic deskewing, denoising, and adaptive contrast thresholding for low-light edge environments.
- **Offline Conversational Assistant:** Uses a 4-bit quantized **Gemma 3 4B** model loaded in ONNX Runtime, offering low-latency, high-accuracy conversational support, document summarization, and query execution within a 2 GB RAM boundary.
- **Micro-Latency TTS & STT:** Utilizes a standalone **Piper TTS** C++ engine for speech synthesis in sub-second response times, and **Whisper Small** (via `faster-whisper` INT8) for hands-free voice control.
- **YOLOv11 Obstacle Detection:** A quantized YOLOv11 model maps key environmental obstacles (chairs, tables, bottles, people, stairs) and spatializes them relative to the user ("on your left", "straight ahead").
- **LLaVA Scene Understanding:** Multi-modal VLM scene description for visual environments, with a dynamic fallback to YOLO layout summaries to guarantee reliability and speed.
- **Dual Hardware/Simulation Layer:** Run natively on Raspberry Pi 5 GPIO pins or run in simulation mode on a PC using standard keyboard input emulation.

---

## 🛠️ Hardware Requirements

1. **Processor:** Raspberry Pi 5 (4GB or 8GB model recommended)
2. **Camera:** Raspberry Pi Camera Module 3 (CSI) or standard high-speed USB webcam
3. **Audio Output:** 3.5mm headphone jack, USB audio card, or Bluetooth bone-conduction headphones
4. **Audio Input:** USB mini clip-on microphone
5. **Physical Buttons:** 4x Momentary tactile buttons (Mode, Trigger, Volume Up, Volume Down)
6. **Visual Feedback:** 1x 5V/3.3V Status LED (Green/Blue)
7. **Power:** 5V 5A Power Supply or high-capacity power bank

---

## ⚙️ Installation & Setup

Cloning the repository and executing the automated setup shell script will configure your system packages, create a virtual environment, compile binaries, and fetch target ONNX model weights.

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/smart-reading-glasses.git
cd smart-reading-glasses
```

### 2. Run the Installation Script
On Raspberry Pi OS:
```bash
chmod +x setup.sh
./setup.sh
```

> [!NOTE]
> The setup script installs required system libraries (like `portaudio19-dev` and `tesseract-ocr`), downloads the precompiled ARM64 Piper TTS binary, installs Python dependencies via wheels, and downloads target model files (YOLOv11, Piper voice configs, Gemma 3, and LLaVA).

---

## 🚀 Running the System

Ensure your virtual environment is active before starting:
```bash
source venv/bin/activate
python main.py
```

### Operational Modes

The wearable supports four active modes. Press the **Mode Button** (or press `M` in simulation) to cycle through them:

1. **Reading Mode (OCR)**
   - Aim camera at any text and press the **Trigger Button** (or `T`).
   - The device captures the frame, optimizes it, runs OCR, and reads the text aloud.

2. **Obstacle Detection Mode (YOLO)**
   - Press the **Trigger Button** (or `T`).
   - The camera detects structural obstacles and announces their direction (e.g., *"a chair is located on your right"*).

3. **Scene Description Mode (VLM)**
   - Press the **Trigger Button** (or `T`).
   - The system uses LLaVA to synthesize a description of the room (e.g., *"In front of you is a desk with a laptop and a coffee cup"*).

4. **Interactive Assistant Mode (LLM + STT)**
   - Press the **Trigger Button** (or `T`). The status LED will blink rapidly.
   - Speak your prompt (e.g., *"Summarize the document I just read"* or *"What time is it?"*).
   - Whisper transcribes your voice, Gemma 3 processes the prompt with respect to visual text history, and replies via TTS.

---

## 🛠️ Simulation / Development Mode

If you run the project on a non-Raspberry Pi system (e.g. Windows/Mac/Ubuntu desktop) for testing, it automatically defaults to **Simulation Mode**:
- **Camera:** Uses a preprocessed synthetic gradient page frame with text lines and simulated obstacles.
- **GPIO Buttons:** Handled via local terminal keyboard inputs:
  - `M` — Mode Button Switch
  - `T` — Trigger Button Execution
  - `U`/`D` — Volume Control
  - `Q` — Clean Exit
- **Microphone:** Replaces live transcription with a terminal CLI prompt for keyboard-typed voice questions.
- **Audio Output:** Uses your OS default speakers via `winsound` / `espeak` / `pyttsx3`.

---

## 📂 Project Structure

- [main.py](file:///e:/project/ssmart%20glasses/main.py): Startup entry point and keep-alive event loop.
- [config.py](file:///e:/project/ssmart%20glasses/config.py): Core configurations (model paths, GPIO pin assignments, confidence thresholds, system states).
- [core/vision.py](file:///e:/project/ssmart%20glasses/core/vision.py): Vision Pipeline class wrappers (OpenCV capture, PaddleOCR, Tesseract, YOLOv11 ONNX).
- [core/audio.py](file:///e:/project/ssmart%20glasses/core/audio.py): Audio sub-system wrappers (Whisper recording/STT, Piper standalone execution).
- [core/llm.py](file:///e:/project/ssmart%20glasses/core/llm.py): Gemma 3 4B ONNX Runtime engine wrapper.
- [core/vlm.py](file:///e:/project/ssmart%20glasses/core/vlm.py): LLaVA scene description handler.
- [core/orchestrator.py](file:///e:/project/ssmart%20glasses/core/orchestrator.py): Coordinates interrupts, state machine flows, thread safety, and UI cues.
- [utils/hardware.py](file:///e:/project/ssmart%20glasses/utils/hardware.py): GPIO zero button and LED wrappers with keyboard input simulation fallback.

---

## 🛡️ License

This project is licensed under the MIT License - see the LICENSE file for details.
