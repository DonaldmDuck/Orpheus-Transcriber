AI Audio Transcription MVP

This project is a small full-stack application for uploading an audio file and receiving a transcription-style result. It is designed as an MVP to test the full flow: upload, process, and return structured output.

What it does:

Frontend lets the user choose an audio file
Backend accepts the file through an API
The app returns a JSON response with transcription-like notes
The current version works with piano only
The backend uses Spotify Basic Pitch to create real note detections and a MIDI file.
Stack:

Frontend: React + Vite
Backend: FastAPI
Languages: Python, JavaScript
Project structure: project-root/ ├── backend/ │ └── app.py ├── frontend/ │ ├── src/ │ ├── package.json │ └── ... ├── README.md ├── requirements.txt └── .gitignore

How to run:

Backend: From the project root:

`python -m pip install -r requirements.txt`

`python -m uvicorn backend.app:app --reload`

Frontend: From the frontend folder:

`npm install`

`npm run dev`

Then open: http://localhost:5173

API: POST /api/transcribe

This endpoint accepts:

an audio file
instrument = piano
Example response: { "status": "success", "filename": "example.mp3", "instrument": "basic_pitch", "midi_filename": "example_transcribed.mid", "midi_url": "/api/download/example_transcribed.mid", "settings": { "minimum_note_length_ms": 70.0 }, "notes": [ { "pitch": "C4", "midi_pitch": 60, "onset": 0.1, "duration": 0.5, "amplitude": 0.8 } ] }

Current status: This is a working MVP version. It demonstrates:

file upload flow
frontend-backend communication
structured result handling
The remaining work is to add tests, improve transcription accuracy and UX, and support deployment.

Future improvements:

real AI transcription
support for more instruments
improved UI
better error handling
tests
deployment
Notes: This project is intended as a working prototype for demonstration and further development.
