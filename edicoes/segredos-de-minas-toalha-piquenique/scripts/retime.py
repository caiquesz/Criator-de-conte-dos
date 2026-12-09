"""Map an OUTPUT time of the previous cut (edl_old.py) to the same spoken moment in the new cut (edl.py).
Used after a cut point moves, so captions, highlights and SFX stay on their words."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl, edl_old
_OLD = edl_old.build(); _NEW = edl.build()
assert len(_OLD) == len(_NEW)
def W(t):
    for o, n in zip(_OLD, _NEW):
        if o["out_start"] - 1e-6 <= t < o["out_end"] - 1e-6:
            return round(n["out_start"] + (t - o["out_start"]), 3)
    return round(t + (_NEW[-1]["out_end"] - _OLD[-1]["out_end"]), 3)   # past the end (DUR + 1 sentinels)
if __name__ == "__main__":
    for t in map(float, sys.argv[1:]): print(t, "->", W(t))
