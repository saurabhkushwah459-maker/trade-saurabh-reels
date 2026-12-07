#!/usr/bin/env python3
"""Generates original royalty-free background music loops for the news stories (pure code, no samples).
Run once: python3 make_bgm.py  -> bgm/*.mp3 (each ~16 s)."""
import subprocess, wave
from pathlib import Path
import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent / "bgm"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(7)


def note(n):  # MIDI -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def env(n, a=0.01, d=0.3, s=0.6, r=0.3):
    t = np.arange(n) / SR
    e = np.ones(n) * s
    ai = int(a * SR); di = int(d * SR); ri = int(r * SR)
    e[:ai] = np.linspace(0, 1, ai) if ai else e[:ai]
    if di:
        e[ai:ai + di] = np.linspace(1, s, len(e[ai:ai + di]))
    if ri:
        e[-ri:] *= np.linspace(1, 0, ri)
    return e


def keys(freq, dur, bright=1.0):  # soft electric-piano tone
    n = int(dur * SR); t = np.arange(n) / SR
    w = (np.sin(2 * np.pi * freq * t) + 0.35 * bright * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 3)
         + 0.12 * bright * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 6))
    w *= 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
    return w * env(n, 0.005, 0.8, 0.35, min(0.4, dur * 0.4))


def pad(freq, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    w = sum(np.sin(2 * np.pi * freq * (1 + det) * t) for det in (-0.004, 0, 0.004)) / 3
    w += 0.2 * np.sin(2 * np.pi * 2 * freq * t)
    return w * env(n, 0.6, 0.5, 0.8, 0.6)


def pluck(freq, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.sign(np.sin(2 * np.pi * freq * t)) * 0.3 + np.sin(2 * np.pi * freq * t)
    return w * np.exp(-t * 9)


def kick(dur=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 110 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)


def snare(dur=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18)


def hat(dur=0.06):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude high-pass
    return x * np.exp(-np.arange(n) / SR * 60)


def place(buf, sig, t0, gain):
    i = int(t0 * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[: j - i] * gain


def song(bpm, prog, style, total=16.0):
    beat = 60 / bpm
    bar = beat * 4
    music = np.zeros(int(total * SR) + SR)
    drums = np.zeros_like(music)
    t = 0.0; k = 0
    while t < total:
        root, chord = prog[k % len(prog)]
        for iv in chord:
            place(music, pad(note(root + iv), bar), t, 0.10)
        if style == "lofi":
            for b in (0, 1.5, 2.5):
                for iv in chord:
                    place(music, keys(note(root + 12 + iv), beat * 1.4, 0.8), t + b * beat + rng.uniform(0, 0.02), 0.08)
            place(music, keys(note(root - 12), bar * 0.9, 0.3), t, 0.22)
            for b in range(4):
                if b in (0, 2): place(drums, kick(), t + b * beat, 0.55)
                if b in (1, 3): place(drums, snare(), t + b * beat, 0.16)
                for h in (0, 0.5):
                    place(drums, hat(), t + (b + h) * beat + (0.03 if h else 0), 0.05)
        elif style == "pulse":
            arp = [chord[0], chord[1], chord[2], chord[1] + 12, chord[2], chord[1], chord[0] + 12, chord[2]]
            for i, iv in enumerate(arp):
                place(music, pluck(note(root + 12 + iv), beat * 0.5), t + i * beat / 2, 0.09)
            place(music, keys(note(root - 12), bar * 0.95, 0.2), t, 0.25)
            for b in range(4):
                place(drums, kick(0.3), t + b * beat, 0.45)
                place(drums, hat(), t + (b + 0.5) * beat, 0.07)
                if b in (1, 3): place(drums, snare(0.2), t + b * beat, 0.10)
        else:  # bright
            for i, iv in enumerate([chord[0], chord[2], chord[1] + 12, chord[2]]):
                place(music, keys(note(root + 12 + iv), beat * 1.2, 1.2), t + i * beat, 0.09)
            place(music, keys(note(root - 12), bar * 0.95, 0.3), t, 0.22)
            for b in range(4):
                if b in (0, 2): place(drums, kick(0.35), t + b * beat, 0.45)
                if b in (1, 3): place(drums, snare(0.22), t + b * beat, 0.12)
                for h in (0, 0.5): place(drums, hat(), t + (b + h) * beat, 0.05)
        t += bar; k += 1
    # gentle sidechain on music from kick positions
    mix = music + drums
    mix += rng.standard_normal(len(mix)) * 0.004  # soft vinyl noise
    mix = mix[: int(total * SR)]
    fade = int(1.2 * SR)
    mix[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(mix * 1.6) / np.tanh(1.6)
    mix /= np.max(np.abs(mix)) + 1e-9
    return (mix * 0.85 * 32767).astype(np.int16)


TRACKS = {
    "lofi-chill": (82, [(57, [0, 3, 7, 10]), (53, [0, 4, 7, 11]), (48, [0, 4, 7, 11]), (55, [0, 4, 7, 10])], "lofi"),
    "news-pulse": (112, [(50, [0, 3, 7]), (46, [0, 4, 7]), (53, [0, 4, 7]), (48, [0, 4, 7])], "pulse"),
    "bright-morning": (96, [(48, [0, 4, 7]), (55, [0, 4, 7]), (57, [0, 3, 7]), (53, [0, 4, 7])], "bright"),
}

for name, (bpm, prog, style) in TRACKS.items():
    pcm = song(bpm, prog, style)
    wav = OUT / f"{name}.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-ac", "2", "-b:a", "160k", str(OUT / f"{name}.mp3")], check=True)
    wav.unlink()
    print("made", name)
