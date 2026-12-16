def beat(low, high):
    """1 beat: eighth + two sixteenths (sequenced octave bass)"""
    return [(low, 2), (high, 1), (high, 1)]

def four(note, last):
    """2 beats: four eighths, the last one can change"""
    return [(note, 2)] * 3 + [(last, 2)]
