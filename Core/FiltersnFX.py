import numpy as np
from Config import SR, BPM, STEP, BAR, rng

def Hpf(x):
    # High-pass filter shrimple as possible
    return np.diff(x, prepend=0.0)

def SawTooth(freq, t, phase = 0.0):
    """Sawtooth by summing harmonics without aliasing"""
    wave = np.zeros_like(t)
    for n in range(1, int(min(40, SR / 2 / freq)) + 1):
        wave += np.sin(2 * np.pi * n * (freq * t + phase)) / n
    return wave * 2 / np.pi

def Lpf(x, cutoff, q = 1.0):
    """Resonant low-pass filter"""
    f = 2 * np.sin(np.pi * np.minimum(np.broadcast_to(cutoff, x.shape), SR / 7) / SR)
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
    return np.clip(t / attack, 0, 1) * np.exp(-t / release)

def Chorus(x, rate = 0.06, base_ms = 16, depth_ms = 4, mix = 0.5):
    """Shrimple Chorus FX"""
    n = np.arange(x.size)
    channels = []
    for phase in (0, np.pi / 2):
        lfo = np.sin(2 * np.pi * rate * n / SR + phase)
        delay = (base_ms + depth_ms * lfo) * SR / 1000
        wet = np.interp(n - delay, n, x, left = 0)
        channels.append((1 - mix) * x + mix * wet)
    return np.stack(channels, axis = 1)

def flanger(x, rate = 0.18, base_ms = 3.0, depth_ms = 2.4, feedback = 0.55, mix = 0.4):
    n = np.arange(x.shape[0])
    output = np.empty_like(x)
    for channel, phase in enumerate((0, np.pi / 2)):
        lfo = np.sin(2 * np.pi * rate * n / SR + phase)
        delay = ((base_ms + depth_ms * lfo)* SR / 1000).tolist()
        dry = x[:, channel].tolist()
        length = 1024
        buffer = [0.0] * length
        wet = [0.0] * len(dry)
        for i, sample in enumerate(dry):
            pos = i - delay[i]
            i0 = int(pos // 1)
            frac = pos - i0                         
            d = (1 - frac) * buffer[i0 % length] + frac * buffer[(i0 + 1) % length]
            buffer[i % length] = sample + feedback * d
            wet[i] = d
        output[:, channel] = (1 - mix) * x[:, channel] + mix * np.array(wet)
    return output
