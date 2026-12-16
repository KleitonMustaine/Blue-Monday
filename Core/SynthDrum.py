from Config import SR, rng
from FiltersnFX import Hpf, Lpf, crush
import numpy as np

def axis(seg):
    return np.arange(int(seg * SR)) / SR

def noise(t):
    return rng.uniform(-1, 1, t.size)

def kick():
    """Short and dry: pitch drop + beater click"""
    t = axis(0.22)
    freq = 52 + 130 * np.exp(-t * 60)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    body = np.tanh(2.5 * np.sin(phase)) * np.exp(-t * 13)
    click = Lpf(noise(t), 4500) * np.exp(-t * 350)
    fade = np.clip((t[-1] - t) / 0.02, 0, 1)
    return crush((0.85 * body + 0.4 * click) * fade)

def snare():
    """Two shell modes + noise"""
    t = axis(0.20)
    body = np.sin(2 * np.pi * 190 * t) + 0.5 * np.sin(2 * np.pi * 330 * t)
    wires = Lpf(Hpf(noise(t)), 6500, q = 0.7)
    fade = np.clip((t[-1] - t) / 0.02, 0, 1)
    return crush((0.45 * body * np.exp(-t * 32) + 1.1 * wires * np.exp(-t * 20)) * fade)

def hat():
    t = axis(0.06)
    return crush(0.35 * Hpf(Hpf(noise(t))) * np.exp(-t * 75), hold = 1)

def clap():
    t = axis(0.25)
    env = 0.6 * np.exp(-t * 16) * (t >= 0.03)
    for start in (0.0, 0.01, 0.02):
        env += np.where(t >= start, np.exp(-(t - start) * 220), 0)
    return crush(0.5 * Hpf(noise(t)) * env)
