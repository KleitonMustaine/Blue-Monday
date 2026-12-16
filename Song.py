import argparse
import sys
import tempfile
import wave
from pathlib import Path

# The modules import each other by name, so Core/ must be on the path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "Core"))

import numpy as np

from Config import SR, BAR, STEP
from FiltersnFX import Chorus, flanger, delay, reverb
from SynthDrum import kick, snare, hat, clap
from Synths import synth_bass, synth_melody, synth_saw
from Sequencer import play_drums, play_notes, fade_in
from Rhythms import beat, four

# ---------- Song ----------
BARS = 32
TOTAL_STEPS = BARS * BAR

# Bar where each instrument comes in
ENTRANCE = {"kick": 0, "saw": 8, "hat": 16, "snare": 16, "clap": 16, "bass": 16, "melody": 24}

# X = strong hit, x = soft hit, . = silence (one character per step)
DRUMS = {
    "kick":  "X...X...XXXXXXXX  X...X...X...X...",
    "snare": "....X.......X...",
    "hat":   "X.XXX.XXX.XXX.XX",
    "clap":  "....X.......X...",
}
# (note, duration in steps), None = rest
BASS = (
    beat("F1", "F2") * 2 + beat("C1", "C2") * 2    # Bar 17
    + beat("D1", "D2") * 4                         # Bar 18
    + beat("G1", "G2") * 2 + beat("C1", "C2") * 2  # Bar 19
    + beat("D1", "D2") * 4                         # Bar 20
)
assert sum(steps for _, steps in BASS) == 64

SAW = (
    four("F4", "G4") + four("C4", "D4")      # Bar 17
    + four("D4", "D4") * 2                 # Bar 18
)
assert sum(steps for _, steps in SAW) == 32

MELODY = (
    eighths("G2") + ending("?", "?", "?")      # Bars 43-44
    + eighths("?") + ending("?", "?", "?")    # Bars 45-46
) * 2                                         # Bars 47-50 repeat
assert sum(steps for _, steps in MELODY) == 128
# ---------- Render ----------
def stereo(x, pan = 0.0):
    ang = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], axis = 1) * np.sqrt(2)

def drum(name, sound, pan = 0.0):
    return stereo(play_drums(DRUMS[name], sound, ENTRANCE[name], TOTAL_STEPS), pan)

def render(solo = None, mute = ()):
    """solo: list of track names to hear alone, e.g. ["bass", "melody"]"""
    tracks = {
        "kick":   lambda: 0.85 * drum("kick", kick()),
        "snare":  lambda: 0.70 * reverb(drum("snare", snare()), 0.9, mix = 0.45, gate = 0.16),
        "hat":    lambda: 0.35 * drum("hat", hat(), 0.25),
        "clap":   lambda: 0.35 * reverb(drum("clap", clap(), -0.15), 0.9, mix = 0.35),
        "bass":   lambda: 0.36 * stereo(play_notes(BASS, synth_bass, ENTRANCE["bass"], TOTAL_STEPS)),
        "saw":    lambda: 0.32 * delay(Chorus(fade_in(
            play_notes(SAW, synth_saw, ENTRANCE["saw"], TOTAL_STEPS), ENTRANCE["saw"], bars = 2)), mix = 0.18),
        "melody": lambda: 0.55 * reverb(delay(flanger(Chorus(
            play_notes(MELODY, synth_melody, ENTRANCE["melody"], TOTAL_STEPS)))), 1.6, mix = 0.25),
    }
    names = [name for name in solo or tracks if name not in mute]
    mix = np.tanh(1.3 * sum(tracks[name]() for name in names))
    if solo:    # skip the silence before the first soloed track
        mix = mix[round(min(ENTRANCE[name] for name in names) * BAR * STEP * SR):]
    return 0.9 * mix / np.abs(mix).max()

def save(name, audio):
    with wave.open(name, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--play", action = "store_true", help = "play in loop (Windows)")
    parser.add_argument("--solo", nargs = "+", choices = list(ENTRANCE), help = "render only these tracks")
    parser.add_argument("--mute", nargs = "+", choices = list(ENTRANCE), default = [], help = "leave these tracks out")
    args = parser.parse_args()
    if not set(args.solo or ENTRANCE) - set(args.mute):
        parser.error("every track is muted")

    audio = render(args.solo, args.mute)
    save("blue_monday.wav", audio)
    print(f"blue_monday.wav: {len(audio) / SR:.1f} s")
    if args.play:
        import winsound
        # Windows pauses briefly each time it restarts a file, so play a long one
        # with the loop already repeated (about 3 minutes)
        preview = str(Path(tempfile.gettempdir()) / "blue_monday_loop.wav")
        save(preview, np.tile(audio, (int(np.ceil(180 * SR / len(audio))), 1)))
        winsound.PlaySound(preview, winsound.SND_ASYNC | winsound.SND_FILENAME | winsound.SND_LOOP)
        input("Playing in loop, press enter to stop.")
