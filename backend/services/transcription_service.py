import asyncio
import os
import re
import subprocess
import sys
import tempfile
import uuid
from collections import defaultdict
from pathlib import Path

import mido


def midi_to_note_name(midi_pitch: int) -> str:
    note_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    octave = (midi_pitch // 12) - 1
    return f"{note_names[midi_pitch % 12]}{octave}"


def get_transkun_device() -> str:
    configured_device = os.getenv("TRANSKUN_DEVICE")
    if configured_device:
        return configured_device

    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


def extract_notes_from_midi(midi_path: str) -> list:
    midi_file = mido.MidiFile(midi_path)
    tempo = 500_000
    elapsed_seconds = 0.0
    active_notes = defaultdict(list)
    notes = []

    for message in mido.merge_tracks(midi_file.tracks):
        elapsed_seconds += mido.tick2second(
            message.time,
            midi_file.ticks_per_beat,
            tempo,
        )

        if message.type == "set_tempo":
            tempo = message.tempo
        elif message.type in ("note_on", "note_off"):
            note_key = (getattr(message, "channel", 0), message.note)

            if message.type == "note_on" and message.velocity > 0:
                active_notes[note_key].append((elapsed_seconds, message.velocity))
            elif active_notes[note_key]:
                onset, velocity = active_notes[note_key].pop(0)
                notes.append(
                    {
                        "pitch": midi_to_note_name(message.note),
                        "midi_pitch": message.note,
                        "onset": round(onset, 3),
                        "duration": round(elapsed_seconds - onset, 3),
                        "amplitude": round(velocity / 127, 3),
                    }
                )

    return notes


def _run_transkun(audio_path: str, output_path: str, device: str) -> None:
    subprocess.run(
        [
            sys.executable,
            "-m",
            "transkun.transcribe",
            audio_path,
            output_path,
            "--device",
            device,
        ],
        check=True,
    )


def _transcribe_file(audio_path: str, output_path: str, device: str) -> dict:
    _run_transkun(audio_path, output_path, device)

    if not Path(output_path).is_file():
        raise RuntimeError("Transkun completed without creating a MIDI file.")

    return {
        "midi_path": output_path,
        "notes": extract_notes_from_midi(output_path),
    }


async def transcribe(file):
    original_filename = file.filename or "audio.wav"
    stem = re.sub(r"[^A-Za-z0-9_-]", "_", Path(original_filename).stem).strip("_") or "audio"
    suffix = Path(original_filename).suffix or ".wav"
    output_dir = Path(tempfile.gettempdir()) / "orpheus_transcriber"
    output_dir.mkdir(parents=True, exist_ok=True)
    midi_path = output_dir / f"{stem}_{uuid.uuid4().hex[:8]}_transcribed.mid"
    audio_path = None

    try:
        content = await file.read()

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as audio_file:
            audio_file.write(content)
            audio_path = audio_file.name

        device = await asyncio.to_thread(get_transkun_device)
        result = await asyncio.to_thread(
            _transcribe_file,
            audio_path,
            str(midi_path),
            device,
        )

        midi_filename = Path(result["midi_path"]).name

        return {
            "status": "success",
            "filename": original_filename,
            "midi_filename": midi_filename,
            "midi_url": f"/api/download/{midi_filename}",
            "instrument": "transkun",
            "settings": {
                "model": "Transkun 2.0.1",
                "device": device,
            },
            "notes": result["notes"],
            "message": "Audio transcription completed",
        }

    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
