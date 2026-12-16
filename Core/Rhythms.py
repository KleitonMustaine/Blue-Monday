def beat(low, high):
    """1 beat: eighth + two sixteenths (sequenced octave bass)"""
    return [(low, 2), (high, 1), (high, 1)]

def four(note, last):
    """2 beats: four eighths, the last one can change"""
    return [(note, 2)] * 3 + [(last, 2)]

def eighths(note):
    """1 bar: eight eighths of the same note"""
    return [(note, 2)] * 8

def ending(a, b, c):
    """1 bar: two quarters + one half note"""
    return [(a, 4), (b, 4), (c, 8)]