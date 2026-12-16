SEMITONS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

def Hz(note):
    """'A4' -> 440.0 (accepts sharps and flats, e.g. 'C#4', 'Db4')"""
    semi = SEMITONS[note[0]] + note.count("#") - note.count("b")
    midi = semi + 12 * (int(note[-1]) + 1)
    return 440 * 2 ** ((midi -69) / 12)
