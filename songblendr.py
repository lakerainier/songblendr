from __future__ import annotations

from dataclasses import dataclass
from math import cos, pi, sin


@dataclass(frozen=True)
class Song:
    samples: list[float]
    bpm: float


@dataclass(frozen=True)
class Mix:
    samples: list[float]
    bpm: float


def _resample_linear(samples: list[float], ratio: float) -> list[float]:
    if not samples:
        return []
    if ratio <= 0:
        raise ValueError("ratio must be greater than 0")

    target_len = max(1, int(round(len(samples) / ratio)))
    if target_len == 1:
        return [samples[0]]

    out: list[float] = []
    source_last = len(samples) - 1
    for i in range(target_len):
        src_pos = (i * source_last) / (target_len - 1)
        left = int(src_pos)
        right = min(left + 1, source_last)
        frac = src_pos - left
        out.append(samples[left] * (1.0 - frac) + samples[right] * frac)
    return out


def _normalize(samples: list[float]) -> list[float]:
    if not samples:
        return []
    peak = max(abs(v) for v in samples)
    if peak == 0:
        return list(samples)
    return [v / peak for v in samples]


def _equal_power_crossfade(a: list[float], b: list[float]) -> list[float]:
    n = min(len(a), len(b))
    if n == 0:
        return []
    out: list[float] = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 1.0
        gain_a = cos((pi / 2.0) * t)
        gain_b = sin((pi / 2.0) * t)
        out.append((a[i] * gain_a) + (b[i] * gain_b))
    return out


def blend_songs(songs: list[Song], sample_rate: int = 44_100, crossfade_beats: int = 16) -> Mix:
    if len(songs) < 2:
        raise ValueError("blend_songs requires at least two songs")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be greater than 0")
    if crossfade_beats <= 0:
        raise ValueError("crossfade_beats must be greater than 0")

    target_bpm = songs[0].bpm
    if target_bpm <= 0:
        raise ValueError("song bpm must be greater than 0")

    processed: list[list[float]] = []
    for song in songs:
        if song.bpm <= 0:
            raise ValueError("song bpm must be greater than 0")
        processed.append(_normalize(_resample_linear(song.samples, target_bpm / song.bpm)))

    crossfade_samples = max(1, int(round((crossfade_beats * 60 / target_bpm) * sample_rate)))
    current = processed[0]
    for next_track in processed[1:]:
        overlap = min(crossfade_samples, len(current), len(next_track))
        if overlap <= 0:
            current = current + next_track
            continue

        lead = current[:-overlap]
        tail = current[-overlap:]
        head = next_track[:overlap]
        fade = _equal_power_crossfade(tail, head)
        current = lead + fade + next_track[overlap:]

    mixed = [max(-1.0, min(1.0, s)) for s in current]
    return Mix(samples=mixed, bpm=target_bpm)
