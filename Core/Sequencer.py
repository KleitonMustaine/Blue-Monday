import numpy as np
from Config import SR, STEP, BAR

def empty_track(total_steps):
    return np.zeros(int(total_steps * STEP * SR))

def put(track, sound, step, gain = 1.0):
    """Mix a sound into the track at the given step"""
    start = round(step * STEP * SR)
    end = min(start + sound.size, track.size)
    track[start:end] += gain * sound[: end - start]

def play_drums(pattern, sound, entrance, total_steps):
    """Loop a drum pattern from the entrance bar to the end"""
    track = empty_track(total_steps)
    pattern = pattern.replace(" ", "")
    for step in range(entrance * BAR, total_steps):
        hit = pattern[step % len(pattern)]
        if hit != ".":
            put(track, sound, step, 1.0 if hit == "X" else 0.7)
    return track

def play_notes(notes, synth, entrance, total_steps):
    """Loop a list of (note, steps) from the entrance bar to the end"""
    track = empty_track(total_steps)
    cache = {}
    step, i = entrance * BAR, 0
    while step < total_steps:
        note, duration = notes[i % len(notes)]
        if note:
            if (note, duration) not in cache:
                cache[note, duration] = synth(note, duration * STEP)
            put(track, cache[note, duration], step)
        step += duration
        i += 1
    return track

def fade_in(track, entrance, bars, start = 0.1):
    """Volume rises from start to 1 over some bars, then stays (build up)"""
    position = np.arange(track.size) / (BAR * STEP * SR) - entrance
    return track * np.interp(position, [0, bars], [start, 1.0])
