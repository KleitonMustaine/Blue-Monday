import sys
import wave

from Config import SR, BPM, STEP, BAR, rng
from FiltersnFX import Hpf
import numpy as np

Drum = {
    "kick":  "X...X...X...X...  X...X...XxxxXxxx",
    "snare": "....X.......X...  ....X.......X...",
    "hat":   "..X...X...X...X.  ..X...X...X.x.X.",
    "clap":  "................  ............X...",
}

Entrance = {"kick": 0, "hat": 2, "snare": 4, "clap": 4}

def axis(seg):
    return np.arange(int(seg * SR)) / SR

def kick():
    t = axis(0.28)
    freq = 48 + 170 * np.exp(-t * 45)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.tanh(2.2 * np.sin(phase) * np.exp(-t * 11))

def snare():
    t = axis(0.22)
    body = np.sin(2 *np.pi * 185 * t) * np.exp(-t * 28)
    noise = Hpf(rng.uniform(-1, 1, t.size)) * np.exp(-t * 19)
    return 0.6 * body + 0.6 * noise

def hat():
    t = axis(0.06)
    noise = Hpf(Hpf(rng.uniform(-1, 1, t.size)))
    return 0.35 * noise * np.exp(-t * 75)

def clap():
    t = axis(0.25)
    env = 0.6 * np.exp(-t * 16) * (t >= 0.03)
    for delay in (0.0, 0.01, 0.02):
        env += np.where(t >= delay, np.exp(-(t - delay) * 220), 0)
    return 0.5 * Hpf(rng.uniform(-1, 1, t.size)) * env