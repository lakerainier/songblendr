# songblendr

`songblendr` now includes a small DJ-style blending algorithm for **two or more songs**.

## What it does

- Validates at least two songs are provided
- Beat-matches each incoming song to a target BPM
- Uses equal-power crossfades between tracks
- Normalizes output and hard-limits samples to avoid clipping

## Usage

```python
from songblendr import Song, blend_songs

songs = [
    Song(samples=[0.0, 0.2, 0.4, 0.1], bpm=120),
    Song(samples=[0.1, 0.3, 0.2, 0.0], bpm=128),
]

mix = blend_songs(songs, sample_rate=44100, crossfade_beats=16)
print(len(mix.samples), mix.bpm)
```
