# Orpheus Transcriber

A piano transcription prototype with a React/Vite frontend and FastAPI backend. The backend uses Transkun 2.0.1 to produce a MIDI file and note events from an uploaded audio recording.

## Requirements

- Python 3.10
- Node.js and npm
- On Windows, Visual Studio C++ Build Tools may be needed to install Transkun's `ncls` dependency.

## Setup on Windows

From the repository root, create a Python environment and install the backend dependencies:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Install the frontend dependencies:

```powershell
cd frontend
npm install
cd ..
```

By default, Transkun uses CUDA when the installed PyTorch build can access an NVIDIA GPU; otherwise, it uses the CPU. To use an NVIDIA GPU, install matching CUDA-enabled PyTorch and TorchAudio builds before the requirements:

```powershell
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cu128 torch==2.11.0+cu128 torchaudio==2.11.0+cu128
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The CUDA PyTorch download is several gigabytes. Set `TRANSKUN_DEVICE=cpu` or `TRANSKUN_DEVICE=cuda` to override automatic device selection.

## Start the app

Double-click `start-app.bat` to start the backend and frontend in separate terminal windows and open the app at http://localhost:5173. To make a desktop shortcut, right-click `start-app.bat` and choose **Show more options > Send to > Desktop (create shortcut)**.

To start the services manually instead:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --reload
```

In another terminal:

```powershell
cd frontend
npm run dev
```

## API

`POST /api/transcribe` accepts an audio file (`.mp3`, `.wav`, or `.m4a`) and `instrument=piano`. It returns note events and a URL for downloading the generated MIDI:

```json
{
  "status": "success",
  "filename": "example.mp3",
  "midi_filename": "example_transcribed.mid",
  "midi_url": "/api/download/example_transcribed.mid",
  "instrument": "transkun",
  "settings": {
    "model": "Transkun 2.0.1",
    "device": "cuda"
  },
  "notes": [
    {
      "pitch": "C4",
      "midi_pitch": 60,
      "onset": 0.1,
      "duration": 0.5,
      "amplitude": 0.8
    }
  ]
}
```
