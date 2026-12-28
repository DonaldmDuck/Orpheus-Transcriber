import os
import shutil
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import mido
from starlette.datastructures import UploadFile

from backend.services.transcription_service import (
    extract_notes_from_midi,
    get_transkun_device,
    midi_to_note_name,
    transcribe,
)


class TranscriptionServiceTests(unittest.TestCase):
    def test_midi_pitch_names(self):
        self.assertEqual(midi_to_note_name(60), "C4")
        self.assertEqual(midi_to_note_name(69), "A4")

    def test_extract_notes_from_midi(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            midi_path = Path(temp_dir) / "notes.mid"
            midi_file = mido.MidiFile()
            track = mido.MidiTrack()
            track.append(mido.Message("note_on", note=60, velocity=100, time=0))
            track.append(mido.Message("note_off", note=60, velocity=0, time=480))
            midi_file.tracks.append(track)
            midi_file.save(midi_path)

            notes = extract_notes_from_midi(str(midi_path))

        self.assertEqual(
            notes,
            [{
                "pitch": "C4",
                "midi_pitch": 60,
                "onset": 0.0,
                "duration": 0.5,
                "amplitude": 0.787,
            }],
        )

    def test_extract_notes_returns_empty_for_midi_without_notes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            midi_path = Path(temp_dir) / "empty.mid"
            mido.MidiFile().save(midi_path)

            self.assertEqual(extract_notes_from_midi(str(midi_path)), [])

    def test_device_can_be_configured(self):
        with patch.dict(os.environ, {"TRANSKUN_DEVICE": "cpu"}):
            self.assertEqual(get_transkun_device(), "cpu")


class TranscriptionSettingsTests(unittest.IsolatedAsyncioTestCase):
    async def test_transcribe_runs_transkun_and_returns_notes_and_midi_url(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source_midi = Path(temp_dir) / "reference.mid"
            midi_file = mido.MidiFile()
            track = mido.MidiTrack()
            track.append(mido.Message("note_on", note=64, velocity=90, time=0))
            track.append(mido.Message("note_off", note=64, velocity=0, time=240))
            midi_file.tracks.append(track)
            midi_file.save(source_midi)
            output_path = None

            def write_transkun_output(audio_path, midi_path, device):
                nonlocal output_path
                self.assertTrue(Path(audio_path).is_file())
                self.assertEqual(device, "cuda")
                output_path = Path(midi_path)
                shutil.copyfile(source_midi, output_path)

            with (
                patch(
                    "backend.services.transcription_service._run_transkun",
                    side_effect=write_transkun_output,
                ),
                patch(
                    "backend.services.transcription_service.get_transkun_device",
                    return_value="cuda",
                ),
            ):
                result = await transcribe(
                    UploadFile(filename="demo.wav", file=BytesIO(b"audio"))
                )

            self.assertEqual(result["instrument"], "transkun")
            self.assertEqual(result["settings"]["device"], "cuda")
            self.assertEqual(result["settings"]["model"], "Transkun 2.0.1")
            self.assertEqual(result["notes"][0]["pitch"], "E4")
            self.assertEqual(
                result["midi_url"],
                f"/api/download/{result['midi_filename']}",
            )
            self.assertTrue(output_path.is_file())
            output_path.unlink()


if __name__ == "__main__":
    unittest.main()
