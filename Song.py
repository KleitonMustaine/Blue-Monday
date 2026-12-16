import sys
import wave
from pathlib import Path
import winsound     

# The modules import each other by name, so Core/ must be on the path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "Core"))

import numpy as np

from Config import SR, BAR
from FiltersnFX import Chorus, flanger
from SynthDrum import kick, snare, hat, clap
from Synths import synth_bass, synth_melody
from Sequencer import play_drums, play_notes
# ---------- Song ----------
BAR = 16
BARS = 16
TOTAL_STEPS = BARS * BAR

# Bar where each instrument comes in
ENTRANCE = {"kick": 0, "hat": 2, "snare": 4, "clap": 4, "bass": 4, "melody": 8}

# X = strong hit, x = soft hit, . = silence (one character per step)
DRUMS = {
    "kick":  "X...X...X...X...  X...X...XxxxXxxx",
    "snare": "....X.......X...  ....X.......X...",
    "hat":   "..X...X...X...X.  ..X...X...X.x.X.",
    "clap":  "................  ............X...",
}

# (note, duration in steps), None = rest
BASS = [
    ("F1", 2), ("F1", 1), ("F2", 1), ("F1", 2), ("F2", 2),
    ("C2", 2), ("C2", 1), ("C3", 1), ("D2", 2), ("D3", 2),
    ("G1", 2), ("G1", 1), ("G2", 1), ("C2", 2), ("C3", 2),
    ("D2", 2), ("D2", 1), ("D3", 1), ("D2", 2), ("D3", 2),
]
MELODY = [
    ("F4", 4), ("C4", 4), ("D4", 4), ("D4", 4),
    ("G3", 4), ("C4", 4), ("D4", 4), ("D4", 4),
]

# ---------- Render ----------
def stereo(x, pan = 0.0):
    ang = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], axis = 1) * np.sqrt(2)

def render():
    melody = play_notes(MELODY, synth_melody, ENTRANCE["melody"], TOTAL_STEPS)
    mix = (
        0.80 * stereo(play_drums(DRUMS["kick"], kick(), ENTRANCE["kick"], TOTAL_STEPS))
        + 0.50 * stereo(play_drums(DRUMS["snare"], snare(), ENTRANCE["snare"], TOTAL_STEPS))
        + 0.35 * stereo(play_drums(DRUMS["hat"], hat(), ENTRANCE["hat"], TOTAL_STEPS), 0.25)
        + 0.40 * stereo(play_drums(DRUMS["clap"], clap(), ENTRANCE["clap"], TOTAL_STEPS), -0.15)
        + 0.34 * stereo(play_notes(BASS, synth_bass, ENTRANCE["bass"], TOTAL_STEPS))
        + 0.95 * flanger(Chorus(melody))
    )
    mix = np.tanh(mix)
    return 0.9 * mix / np.abs(mix).max()

def save(name, audio):
    with wave.open(name, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio * 32767). astype("<i2").tobytes())

if __name__ == "__main__":
    audio = render()
    save("blue_monday.wav", audio)
    print(f"blue_monday.wav: {BARS} bars, {len(audio) / SR:.1f} s")
    if "--play" in sys.argv:        
        winsound.PlaySound("blue_monday.wav", winsound.SND_ASYNC| winsound.SND_FILENAME | winsound.SND_LOOP)
        input("Playing in loop, press enter to stop.")
