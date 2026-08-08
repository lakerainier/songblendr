import unittest

from songblendr import Song, blend_songs


class BlendSongsTests(unittest.TestCase):
    def test_requires_two_or_more_songs(self) -> None:
        with self.assertRaises(ValueError):
            blend_songs([Song(samples=[0.1, 0.2], bpm=120)])

    def test_blends_multiple_songs(self) -> None:
        songs = [
            Song(samples=[0.0, 0.25, 0.5, 0.25, 0.0], bpm=120),
            Song(samples=[0.0, -0.2, -0.4, -0.2, 0.0], bpm=126),
            Song(samples=[0.1, 0.0, -0.1, 0.0, 0.1], bpm=118),
        ]

        mix = blend_songs(songs, sample_rate=10, crossfade_beats=1)

        self.assertEqual(mix.bpm, 120)
        self.assertGreater(len(mix.samples), 0)
        self.assertTrue(all(-1.0 <= sample <= 1.0 for sample in mix.samples))

    def test_rejects_invalid_bpm(self) -> None:
        with self.assertRaises(ValueError):
            blend_songs(
                [
                    Song(samples=[0.1, 0.2, 0.3], bpm=120),
                    Song(samples=[0.1, 0.2, 0.3], bpm=0),
                ]
            )


if __name__ == "__main__":
    unittest.main()
