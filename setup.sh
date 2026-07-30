#!/bin/bash
# setup.sh - Environment and dependency installer for Smart Reading Glasses on Raspberry Pi 5
# Run with: chmod +x setup.sh && ./setup.sh

set -e

echo "=========================================================="
echo " Starting Smart Reading Glasses Setup on Raspberry Pi 5"
echo "=========================================================="

# 1. Update and install Debian system dependencies
echo "Updating apt repositories..."
sudo apt-get update

echo "Installing system dependencies..."
sudo apt-get install -y \
    python3-pip \
    python3-dev \
    python3-venv \
    portaudio19-dev \
    libatlas-base-dev \
    libgl1-mesa-glx \
    libglib2.0-0 \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-spa \
    tesseract-ocr-fra \
    tesseract-ocr-deu \
    alsa-utils \
    espeak-ng \
    git \
    wget \
    curl \
    cmake

# 2. Setup Virtual Environment
echo "Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

echo "Upgrading pip and installing wheels..."
pip install --upgrade pip setuptools wheel

# 3. Install Python Dependencies
echo "Installing requirements from requirements.txt..."
# We use --prefer-binary to avoid slow builds on Raspberry Pi ARM64
pip install --prefer-binary -r requirements.txt

# 4. Install Piper Text-to-Speech (Binary & Models)
echo "Installing Piper TTS system binary..."
PIPER_DIR="core/piper"
mkdir -p "$PIPER_DIR"
if [ ! -f "$PIPER_DIR/piper" ]; then
    echo "Downloading Piper standalone binary for Linux ARM64 (aarch64)..."
    wget -q https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_arm64.tar.gz -O piper_arm64.tar.gz
    tar -xf piper_arm64.tar.gz -C "$PIPER_DIR" --strip-components=1
    rm piper_arm64.tar.gz
    chmod +x "$PIPER_DIR/piper"
    echo "Piper standalone binary installed successfully."
else
    echo "Piper standalone binary already exists."
fi

# 5. Download ONNX Models
echo "Creating models directory..."
mkdir -p models

echo "Downloading ONNX and Quantized Models..."

# Function to download file if it doesn't exist
download_file() {
    local url=$1
    local dest=$2
    if [ ! -f "$dest" ]; then
        echo "Downloading $dest..."
        curl -L "$url" -o "$dest"
    else
        echo "$dest already exists. Skipping download."
    fi
}

# YOLOv11 Nano ONNX Model
download_file \
    "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov11n.onnx" \
    "models/yolov11n.onnx"

# Piper TTS Voice & Config
download_file \
    "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx" \
    "models/en_US-lessac-medium.onnx"

download_file \
    "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json" \
    "models/en_US-lessac-medium.onnx.json"

# Gemma 3 4B IT ONNX Model (4-bit quantized)
# Using HuggingFace Hub to download the Gemma-3-4b-it-ONNX quantized model.
# NOTE: Gemma 3 requires accepting terms or using public repositories.
# We download a quantized ONNX model or prompt the user.
echo "To pull Gemma 3 and LLaVA models, running python download helper..."
python3 -c "
import os
from huggingface_hub import hf_hub_download

print('Downloading Gemma 3 4B Quantized ONNX model (Int4)...')
try:
    # Example repo holding ONNX conversions for edge devices
    # If using official Gemma-3 repos, a Hugging Face login token might be required.
    # We download from a public community repository hosting the ONNX format.
    hf_hub_download(
        repo_id='google/gemma-3-4b-it-onnx',
        filename='cpu-and-mobile/gemma-3-4b-it-int4-rtn.onnx',
        local_dir='models',
        local_dir_use_symlinks=False
    )
    # Rename for convenience
    os.rename('models/cpu-and-mobile/gemma-3-4b-it-int4-rtn.onnx', 'models/gemma3-4b-it-int4.onnx')
    os.rmdir('models/cpu-and-mobile')
    print('Gemma 3 downloaded successfully.')
except Exception as e:
    print('Could not auto-download Gemma 3 via huggingface-hub. Error:', e)
    print('Please check models/gemma3-4b-it-int4.onnx manually.')

print('Downloading LLaVA VLM ONNX model (Int4)...')
try:
    hf_hub_download(
        repo_id='Xenova/llava-phi-3-mini',
        filename='onnx/model_q4.onnx',
        local_dir='models/llava',
        local_dir_use_symlinks=False
    )
    # Move and clean up
    os.rename('models/llava/onnx/model_q4.onnx', 'models/llava-phi-3-mini-int4.onnx')
    print('LLaVA downloaded successfully.')
except Exception as e:
    print('Could not auto-download LLaVA via huggingface-hub. Error:', e)
    print('Please place your LLaVA model in models/llava-phi-3-mini-int4.onnx manually.')
"

echo "=========================================================="
echo " Setup complete! To start the smart reading glasses:"
echo " 1. Activate environment: source venv/bin/activate"
echo " 2. Run: python main.py"
echo "=========================================================="
