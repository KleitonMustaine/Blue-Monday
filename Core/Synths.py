from Config import SR
from FiltersnFX import SawTooth, envelope, Lpf
from SynthDrum import axis
import numpy as np

SEMITONES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

def Hz(note):
    """'A4' -> 440.0 (accepts sharps and flats, e.g. 'C#4', 'Db4')"""
    semi = SEMITONES[note[0]] + note.count("#") - note.count("b")
    midi = semi + 12 * (int(note[-1]) + 1)
    return 440 * 2 ** ((midi -69) / 12)

def synth_bass(note, seg):
    """Analog mono synth: 2 saws, 4-pole filter closing fast, short gate"""
    t = axis(seg * 0.8)
    f = Hz(note)
    cut = 160 + 2600 * np.exp(-t * 22)
    wave = 0.5 * (SawTooth(f, t) + SawTooth(f * 1.004, t, 0.25))
    wave = Lpf(Lpf(wave, cut, q = 2.2), cut * 1.5, q = 0.8)
    return np.tanh(2.2 * wave) * envelope(t, 0.002, 0.025)

def synth_melody(note, seg, sustain = 7.0, pick = 0.2):
    """Electric bass played high on the neck (Karplus-Strong):
    the pluck goes around a delay line one period long and loses treble every lap.
    sustain = seconds to fade 60 dB, pick = pick position along the string."""
    t = axis(seg + 0.08)
    period = SR / Hz(note)
    n = int(period - 0.5)             # the averaging below costs 0.5 sample
    frac = period - 0.5 - n
    loss = 10 ** (-3 * period / SR / sustain)

    # Pluck: the shape of a string pulled at the pick position (a triangle).
    # It has a strong fundamental; a touch of noise is the finger.
    size = int(period)
    phase = np.arange(size) / period
    pluck = np.where(phase < pick, phase / pick, (1 - phase) / (1 - pick))
    pluck += 0.04 * np.random.default_rng(3).uniform(-1, 1, size)
    pluck -= pluck.mean()

    string = [0.0] * (n + 2) + pluck.tolist() + [0.0] * (t.size - size)
    last = 0.0
    for i in range(n + 2, len(string)):
        tap = (1 - frac) * string[i - n] + frac * string[i - n - 1]
        string[i] += loss * 0.5 * (tap + last)
        last = tap
    wave = Lpf(np.array(string[n + 2:]), 2200, q = 0.8)    # pickup + amp
    wave = np.tanh(1.5 * wave / np.abs(wave).max())
    return wave * envelope(t, 0.004, 0.08)

def synth_saw(note, seg):
    """Bright sequencer: 3 detuned saws, quick filter, gap between notes"""
    t = axis(seg * 0.75)
    f = Hz(note)
    wave = sum(SawTooth(f * d, t, p) for d, p in ((0.996, 0.0), (1.0, 0.35), (1.004, 0.7))) / 3
    cut = 1100 + 3200 * np.exp(-t * 14)
    wave = Lpf(wave, cut, q = 1.1)
    return np.tanh(1.5 * wave) * envelope(t, 0.003, 0.03)
