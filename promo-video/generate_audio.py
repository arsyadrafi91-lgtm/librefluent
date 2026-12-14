#!/usr/bin/env python3
"""Generate a clean, royalty-free Apple Keynote-style minimalist soundtrack
(30.0s, 44.1kHz stereo WAV) synced frame-for-frame with LibreFluentCommercial.
Uses Python stdlib only (math, array, wave).
"""

from __future__ import annotations

import array
import math
import random
import wave
from pathlib import Path

SR = 44100
DURATION = 30.0
N_SAMPLES = int(SR * DURATION)
OUT_WAV = Path(__file__).resolve().parent / "public" / "soundtrack.wav"


def add_tone(buf_l: list[float], buf_r: list[float], start_s: float, dur_s: float, freq: float, amp: float, pan: float = 0.0, decay: float = 6.0, harmonics: bool = True) -> None:
    i0 = max(0, int(start_s * SR))
    i1 = min(N_SAMPLES, int((start_s + dur_s) * SR))
    g_l = math.cos((pan + 1.0) * math.pi * 0.25)
    g_r = math.sin((pan + 1.0) * math.pi * 0.25)
    for i in range(i0, i1):
        t = (i - i0) / SR
        att = min(1.0, t / 0.008)
        env = att * math.exp(-decay * t)
        val = math.sin(2.0 * math.pi * freq * t)
        if harmonics:
            val += 0.22 * math.sin(2.0 * math.pi * freq * 2.0 * t) * math.exp(-decay * 1.4 * t)
            val += 0.07 * math.sin(2.0 * math.pi * freq * 3.0 * t) * math.exp(-decay * 2.2 * t)
        s = val * env * amp
        buf_l[i] += s * g_l
        buf_r[i] += s * g_r


def add_pad(buf_l: list[float], buf_r: list[float], start_s: float, dur_s: float, freqs: list[float], amp: float) -> None:
    i0 = max(0, int(start_s * SR))
    i1 = min(N_SAMPLES, int((start_s + dur_s) * SR))
    fade = min(0.8, dur_s * 0.28)
    for i in range(i0, i1):
        t = (i - i0) / SR
        env = min(1.0, t / fade) * min(1.0, (dur_s - t) / fade)
        val_l = 0.0
        val_r = 0.0
        for idx, f in enumerate(freqs):
            detune = 1.0 + (0.0018 if idx % 2 == 0 else -0.0018)
            val_l += math.sin(2.0 * math.pi * f * t)
            val_r += math.sin(2.0 * math.pi * f * detune * t)
        s = env * amp / max(1, len(freqs))
        buf_l[i] += val_l * s
        buf_r[i] += val_r * s


def add_kick(buf_l: list[float], buf_r: list[float], start_s: float, amp: float = 0.34) -> None:
    dur_s = 0.22
    i0 = max(0, int(start_s * SR))
    i1 = min(N_SAMPLES, int((start_s + dur_s) * SR))
    phase = 0.0
    for i in range(i0, i1):
        t = (i - i0) / SR
        f = 48.0 + 95.0 * math.exp(-32.0 * t)
        phase += 2.0 * math.pi * f / SR
        env = min(1.0, t / 0.003) * math.exp(-13.0 * t)
        s = math.sin(phase) * env * amp
        buf_l[i] += s
        buf_r[i] += s


def add_click(buf_l: list[float], buf_r: list[float], start_s: float, amp: float = 0.16, freq: float = 1650.0, pan: float = 0.0) -> None:
    add_tone(buf_l, buf_r, start_s, 0.06, freq, amp, pan=pan, decay=55.0, harmonics=False)


def add_whoosh(buf_l: list[float], buf_r: list[float], start_s: float, dur_s: float = 0.45, amp: float = 0.11) -> None:
    rng = random.Random(int(start_s * 1000))
    i0 = max(0, int(start_s * SR))
    i1 = min(N_SAMPLES, int((start_s + dur_s) * SR))
    lp = 0.0
    for i in range(i0, i1):
        t = (i - i0) / SR
        u = t / dur_s
        env = math.sin(math.pi * u) ** 1.6
        alpha = 0.04 + 0.18 * math.sin(math.pi * u)
        noise = rng.uniform(-1.0, 1.0)
        lp = lp + alpha * (noise - lp)
        s = lp * env * amp
        buf_l[i] += s
        buf_r[i] += s


def main() -> None:
    buf_l = [0.0] * N_SAMPLES
    buf_r = [0.0] * N_SAMPLES

    # 1. Warm Apple Keynote chord pads across the 6 scenes
    # Scene 1 (0.0-4.5s): Moody minimalist dark drone (C3 + G3)
    add_pad(buf_l, buf_r, 0.0, 4.6, [130.81, 196.00], amp=0.14)
    # Scene 2 (4.5-9.0s): Bright Cmaj9 studio reveal
    add_pad(buf_l, buf_r, 4.4, 4.8, [130.81, 261.63, 329.63, 392.00, 493.88], amp=0.22)
    # Scene 3 (9.0-15.5s): Fmaj7 -> G6 tech showcase
    add_pad(buf_l, buf_r, 9.0, 3.4, [174.61, 261.63, 329.63, 440.00], amp=0.19)
    add_pad(buf_l, buf_r, 12.2, 3.5, [196.00, 293.66, 392.00, 493.88], amp=0.20)
    # Scene 4 (15.5-20.5s): Am9 -> Fmaj7 clean focus
    add_pad(buf_l, buf_r, 15.4, 2.7, [220.00, 261.63, 329.63, 493.88], amp=0.20)
    add_pad(buf_l, buf_r, 17.9, 2.8, [174.61, 261.63, 329.63, 440.00], amp=0.20)
    # Scene 5 (20.5-26.0s): Driving Cmaj7 -> G6 Bento Grid finale
    add_pad(buf_l, buf_r, 20.4, 3.0, [130.81, 261.63, 329.63, 392.00], amp=0.22)
    add_pad(buf_l, buf_r, 23.2, 3.0, [196.00, 293.66, 392.00, 493.88], amp=0.22)
    # Scene 6 (26.0-30.0s): Iconic warm Cmaj9 closing swell
    add_pad(buf_l, buf_r, 25.9, 4.1, [130.81, 196.00, 261.63, 329.63, 392.00, 587.33], amp=0.25)

    # 2. Clean 120 BPM minimalist pulse (beat = 0.5s) from Scene 2 (4.5s) to 25.5s
    motif = [523.25, 659.25, 783.99, 659.25, 880.00, 783.99, 659.25, 587.33]  # C5 E5 G5 E5 A5 G5 E5 D5
    beat_idx = 0
    t = 4.5
    while t <= 25.5:
        if beat_idx % 2 == 0:
            add_kick(buf_l, buf_r, t, amp=0.30)
        else:
            add_click(buf_l, buf_r, t, amp=0.07, freq=2600.0, pan=0.15)
        # Glassy marimba arpeggio pluck on every half-beat in energetic sections
        note = motif[beat_idx % len(motif)]
        pan = -0.25 if (beat_idx % 2 == 0) else 0.25
        add_tone(buf_l, buf_r, t, 0.45, note, amp=0.11, pan=pan, decay=7.5)
        if beat_idx % 4 == 2:
            add_tone(buf_l, buf_r, t + 0.25, 0.35, note * 1.5, amp=0.06, pan=-pan, decay=9.0)
        t += 0.5
        beat_idx += 1

    # 3. Frame-synced micro-SFX for visual choreography
    # Scene 1 beats: f48 (1.6s), f96 (3.2s), bloom transition (4.2s)
    add_click(buf_l, buf_r, 1.60, amp=0.14, freq=1200.0)
    add_tone(buf_l, buf_r, 3.20, 0.65, 523.25, amp=0.16, decay=4.5)
    add_whoosh(buf_l, buf_r, 4.10, dur_s=0.55, amp=0.14)

    # Scene 2 Hero Reveal chime (4.5s)
    add_tone(buf_l, buf_r, 4.50, 1.1, 1046.50, amp=0.14, decay=3.5)

    # Scene 3 Ribbon Morph whoosh (frame 270+48 = 318 -> 10.6s)
    add_whoosh(buf_l, buf_r, 10.55, dur_s=0.55, amp=0.15)
    # Alt + = tactile keycap double-click (frame 270+112 = 382 -> 12.73s)
    add_click(buf_l, buf_r, 12.70, amp=0.22, freq=1800.0, pan=-0.1)
    add_click(buf_l, buf_r, 12.82, amp=0.24, freq=2200.0, pan=0.1)
    # Rp 4.350.000 resolve chime (frame 270+152 = 422 -> 14.07s)
    add_tone(buf_l, buf_r, 14.07, 0.7, 783.99, amp=0.15, decay=5.0)
    add_tone(buf_l, buf_r, 14.17, 0.9, 1046.50, amp=0.16, decay=4.2)

    # Scene 4 Font Lock snap (frame 465+44 = 509 -> 16.97s)
    add_whoosh(buf_l, buf_r, 16.85, dur_s=0.40, amp=0.11)
    add_tone(buf_l, buf_r, 17.30, 0.6, 880.00, amp=0.12, decay=6.0)

    # Scene 5 Bento Grid 6 staggered tile pops (frames 615 + 12,20,28,36,44,52)
    for idx, off in enumerate((12, 20, 28, 36, 44, 52)):
        ts = (615 + off) / 30.0
        add_click(buf_l, buf_r, ts, amp=0.14, freq=1400.0 + idx * 180.0, pan=(idx - 2.5) * 0.15)

    # Scene 6 Final Apple resolution shimmer (26.0s)
    add_whoosh(buf_l, buf_r, 25.70, dur_s=0.55, amp=0.12)
    add_tone(buf_l, buf_r, 26.00, 2.8, 523.25, amp=0.14, decay=1.4)
    add_tone(buf_l, buf_r, 26.08, 2.8, 783.99, amp=0.12, decay=1.5)
    add_tone(buf_l, buf_r, 26.16, 2.8, 1046.50, amp=0.11, decay=1.6)

    # Soft master limiter + final 0.6s fade-out
    OUT_WAV.parent.mkdir(parents=True, exist_ok=True)
    pcm = array.array("h")
    fade_samples = int(0.6 * SR)
    for i in range(N_SAMPLES):
        end_gain = 1.0 if i < N_SAMPLES - fade_samples else (N_SAMPLES - i) / fade_samples
        l = math.tanh(buf_l[i] * 1.15) * 0.92 * end_gain
        r = math.tanh(buf_r[i] * 1.15) * 0.92 * end_gain
        pcm.append(int(max(-32767, min(32767, l * 32767))))
        pcm.append(int(max(-32767, min(32767, r * 32767))))

    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print(f"[OK] Generated {OUT_WAV} ({OUT_WAV.stat().st_size // 1024} KB, {DURATION}s stereo 44.1kHz)")


if __name__ == "__main__":
    main()
