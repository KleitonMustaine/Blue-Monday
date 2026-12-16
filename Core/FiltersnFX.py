import numpy as np
from Config import SR, BPM, STEP, BAR, rng

def Hpf(x):
    # High-pass filter shrimple as possible
    return np.diff(x, prepend=0.0)

def SawTooth(freq, t, phase = 0.0):
    """Sawtooth by summing harmonics without aliasing"""
    wave = np.zeros_like(t)
    total = int(min(12000, SR / 2) / freq)    # harmonics up to 12 kHz
    for n in range(1, total + 1):
        # Fade the top harmonics: a sudden stop rings like a small bell
        fade = np.cos(np.pi / 2 * n / (total + 1)) ** 2
        wave += fade * np.sin(2 * np.pi * n * (freq * t + phase)) / n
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
    """Linear attack at the start, linear release at the END of the note"""
    return np.clip(t / attack, 0, 1) * np.clip((t[-1] - t) / release, 0, 1)

def Chorus(x, rate = 0.6, base_ms = 16, depth_ms = 4, mix = 0.5):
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

def crush(x, bits = 8, hold = 2):
    """Old drum machine converter: low sample rate + companded low bit depth"""
    x = np.repeat(x[::hold], hold)[:x.size]
    levels = 2 ** (bits - 1)
    root = np.round(np.sqrt(np.minimum(np.abs(x), 1)) * levels) / levels
    return np.sign(x) * root ** 2

def delay(x, steps = 3, feedback = 0.35, mix = 0.25):
    """Ping-pong echo in sync with the tempo (x is stereo)"""
    gap = round(steps * STEP * SR)
    output = x.copy()
    echo, gain = x, mix
    for i in range(1, 7):
        start = i * gap
        if start >= x.shape[0]:
            break
        echo = echo[:, ::-1]    # swap sides on each repeat
        output[start:] += gain * echo[:-start]
        gain *= feedback
    return output

def reverb(x, seconds = 1.4, mix = 0.2, gate = None):
    """Convolution with decaying noise (x is stereo).
    gate (in seconds) cuts the tail abruptly: the 80s snare."""
    t = np.arange(int((gate or seconds) * SR)) / SR
    noise = np.random.default_rng(7).normal(size = (t.size, 2))
    noise = 0.5 * (noise + np.roll(noise, 1, axis = 0))    # darker tail
    ir = noise * np.exp(-6.9 * t / seconds)[:, None]
    ir /= np.sqrt((ir ** 2).sum(axis = 0))
    size = 2 ** int(np.ceil(np.log2(x.shape[0] + t.size)))
    wet = np.fft.irfft(np.fft.rfft(x, size, axis = 0) * np.fft.rfft(ir, size, axis = 0), size, axis = 0)
    return x + mix * wet[:x.shape[0]]
