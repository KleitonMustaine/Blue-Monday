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
    t = axis(seg * 0.9)
    cut = 180 + 1900 * np.exp(-t * 18)
    wave = Lpf(SawTooth(Hz(note), t), cut, q = 2.5)
    return np.tanh(1.4 * wave) * envelope(t, 0.003, 0.02)

def synth_melody(note, seg):
    t = axis(seg + 0.12)
    f = Hz(note)
    wave = SawTooth(f * 0.998, t) + SawTooth(f * 1.002, t, 0.3)
    wave = Lpf(0.5 * wave, np.full(t.size, 2600.0), q = 0.8)
    return wave * envelope(t, 0.02, 0.14)
 
