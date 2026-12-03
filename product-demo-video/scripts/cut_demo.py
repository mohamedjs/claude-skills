#!/usr/bin/env python3
"""Cuts a before/after pair from two simultaneous recordings of the same looped input.
python3 cut_demo.py ref.wav before.full.wav after.full.wav vo/demo_before.wav vo/demo_after.wav [seconds=8.4]

ref.wav is the file you looped into the demo device. It finds where a loop starts in the
"before" recording (cross-correlation), cuts the same span from both, fades the edges and
prints the levels so you can see the product's effect in numbers (noise-only part first)."""
import sys, wave
import numpy as np

def rd(f):
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
    return a, w.getframerate()

def wr(f, a, sr):
    w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()

ref, sr = rd(sys.argv[1]); before, _ = rd(sys.argv[2]); after, _ = rd(sys.argv[3])
secs = float(sys.argv[6]) if len(sys.argv) > 6 else 8.4
seg = ref[: sr * 3]; best = (0, -1e9)
for off in range(0, min(len(before) - len(seg), sr * 12), 240):
    c = float(np.dot(before[off:off + len(seg)], seg))
    if c > best[1]: best = (off, c)
s0 = best[0] + int(sr * .6); n = int(sr * secs)
b, a = before[s0:s0 + n], after[s0:s0 + n]
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print(f'loop at {best[0] / sr:.2f}s | before {db(b):.1f} dB, after {db(a):.1f} dB | '
      f'first 0.5 s: before {db(b[:sr // 2]):.1f} dB, after {db(a[:sr // 2]):.1f} dB | peak after {20 * np.log10(np.abs(a).max() + 1e-9):.1f} dBFS')
fade = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (sr * .08))
wr(sys.argv[4], b * fade, sr); wr(sys.argv[5], a * fade, sr)
