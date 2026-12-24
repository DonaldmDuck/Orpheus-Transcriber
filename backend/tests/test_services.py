import unittest
from io import BytesIO
from unittest.mock import patch

from starlette.datastructures import UploadFile

from backend.services.transcription_service import (
    extract_notes_from_basic_pitch,
    midi_to_note_name,
    transcribe,
)


class TranscriptionServiceTests(unittest.TestCase):
    def test_midi_pitch_names(self):
        self.assertEqual(midi_to_note_name(60), "C4")
        self.assertEqual(midi_to_note_name(69), "A4")

    def test_extract_notes(self):
        event = (1.25, 1.75, 60, 0.82, [])

        notes = extract_notes_from_basic_pitch([event])

        self.assertEqual(
            notes,
            [{
                "pitch": "C4",
                "midi_pitch": 60,
                "onset": 1.25,
                "duration": 0.5,
                "amplitude": 0.82,
            }],
        )

    def test_extract_notes_returns_empty_for_no_events(self):
        self.assertEqual(extract_notes_from_basic_pitch([]), [])


class TranscriptionSettingsTests(unittest.IsolatedAsyncioTestCase):
    async def test_transcribe_uses_experimental_minimum_note_length(self):
        midi_data = object()
        with (
            patch(
                "backend.services.transcription_service.predict",
                return_value=({}, midi_data, []),
            ) as predict,
            patch(
                "backend.services.transcription_service.save_basic_pitch_midi",
                return_value="demo_transcribed.mid",
            ),
        ):
            result = await transcribe(
                UploadFile(filename="demo.wav", file=BytesIO(b"audio"))
            )

        self.assertEqual(predict.call_args.kwargs["minimum_note_length"], 70.0)
        self.assertEqual(result["settings"]["minimum_note_length_ms"], 70.0)


if __name__ == "__main__":
    unittest.main()
