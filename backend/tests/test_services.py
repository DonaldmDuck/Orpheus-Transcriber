import unittest

from backend.services.transcription_service import (
    extract_notes_from_basic_pitch,
    midi_to_note_name,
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


if __name__ == "__main__":
    unittest.main()
