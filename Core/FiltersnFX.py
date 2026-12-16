import numpy as np
from Config import SR, BPM, STEP, BAR, rng

def Hpf(x):
    # High-pass filter shrimple as possible
    return np.diff(x, prepend=0.0)

def SawTooth(freq, t, phase = 0.0):
    """Sawtooth by summing harmonics without aliasing"""
    wave = np.zeros_like(t)
    for n in range(1, int(min(40, SR / 2 / freq)) + 1):
        wave += np.sin(2 * np.pi * n * (freq * t* + phase)) / n
    return wave * 2 / np.pi

def Lpf(x, cutoff, q = 1.0):
    """Ressonant low-pass filter"""
    f = 2 * np.sin(np.pi * np.minimum(cutoff / SR, 7) / SR)
    low = band = 0.0
    output = np.empty_like(x)
    for i in range(x.size):
        low += f[i] * band
        high = x[i] - low - band / q
        band += f[i] * high
        output[i] = low
    return output

def envelope(t, attack, release):
    """Exponential envelope"""
    return np.clip(t / attack, 0, 1) * np.exp(-t / release, 0, 1)

def Chorus(x, rate = 0.06, base_ms = 16, prof_ms=4, mix =0.5):
    """Shrimple Chorus FX"""
    n = np.arange(x.size)
    channels = []
    for phase in (0, np.pi / 2):
        lfo = np.sin(2 * np.pi * rate * n / SR + phase)
        delay = (base_ms + prof_ms * lfo) * SR / 1000
        wet = np.interp(n - delay, n, x, left = 0)
        channels.append((1 - mix) * x + mix * wet)
    return np.stack(channels, axis = 1)
