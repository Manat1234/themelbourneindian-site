"""Generated ambient audio bed (no third-party music). Usage: bed.py out.wav seconds [seed]"""
import sys, wave, struct, math, random
out, dur = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
random.seed(seed)
SR = 44100; n = int(SR * dur)
roots = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
k0 = seed % 4
chord_len = 4.0
buf = []
for i in range(n):
    t = i / SR
    ci = (int(t / chord_len) + k0) % 4
    pos = (t % chord_len) / chord_len
    env_c = min(1, pos / 0.15) * min(1, (1 - pos) / 0.15 + 0.35)
    s = 0.0
    for j, f in enumerate(roots[ci]):
        s += math.sin(2 * math.pi * f * t + j) * (0.32 - j * 0.06)
        s += math.sin(2 * math.pi * f * 0.5 * t) * 0.10
    # soft pulse on the beat (96 bpm)
    beat = (t * 1.6) % 1.0
    s += math.sin(2 * math.pi * 55 * t) * math.exp(-beat * 9) * 0.35
    trem = 0.85 + 0.15 * math.sin(2 * math.pi * 0.25 * t)
    fade = min(1, t / 0.8, (dur - t) / 1.2)
    buf.append(s * env_c * trem * max(0, fade) * 0.22)
with wave.open(out, 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32767)) for v in buf))
