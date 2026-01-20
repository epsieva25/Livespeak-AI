# LiveSpeak AI
**Real-Time Hybrid Edge + Cloud Captioning System**

## Overview
LiveSpeak is a prototype live captioning system designed for low latency and high accuracy. It runs **offline first** using an optimized Edge AI model (`faster-whisper`) and intelligently routes difficult audio segments to the Cloud (OpenAI Whisper API) when confidence is low.

## Features
- ⚡ **Real-Time Edge ASR**: <500ms latency using localized quantization.
- ☁️ **Intelligent Cloud Fallback**: Automatically corrects low-confidence transcripts.
- 🎨 **Premium React UI**: Dark mode, visualized confidence usage.
- 🔒 **Privacy-Aware**: Audio is only sent to cloud when necessary.

## Architecture

1. **Audio Capture**: Streams raw audio from microphone (with VAD).
2. **Orchestrator**: Buffers audio, handles Edge ASR.
3. **Decision Engine**: If `confidence < 0.6`, triggers Cloud ASR.
4. **WebSocket Server**: Streams "interim" and "final" results to UI.
5. **React Frontend**: Visualizes the stream.

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js & npm
- [Optional] OpenAI API Key (for Cloud Fallback)

### 1. Backend Setup
Navigate to the project root:
```bash
cd LiveSpeak
pip install -r requirements.txt
```
*Note: faster-whisper will download the model (~100MB) on first run.*

### 2. Frontend Setup
Navigate to the frontend directory:
```bash
cd frontend
npm install
```

### 3. Configuration
Create a `.env` file in `LiveSpeak/backend` if you want Cloud capabilities:
```
OPENAI_API_KEY=sk-your-key-here
```
*If no key is provided, the system runs in Edge-only mode.*

## Running the System

1. **Start Backend Server**:
   ```bash
   # In LiveSpeak/backend (or root if running main from there)
   cd backend
   uvicorn main:app --reload
   ```
   Server will start at `ws://localhost:8000/ws`.

2. **Start Frontend Client**:
   ```bash
   # In LiveSpeak/frontend
   npm run dev
   ```
   Open the link shown (usually `http://localhost:5173`).

3. **Usage**:
   - Click "Start Captioning".
   - Speak into your microphone.
   - Watch the captions appear instantly.
   - Try mumbling to see if Cloud Correction (marked in UI) triggers.

## Troubleshooting
- **Microphone Error**: Ensure PyAudio can access your default input device.
- **Dependency Issues**: You may need to install `ffmpeg` or `libsndfile` depending on your OS, though `faster-whisper` is usually self-contained.
