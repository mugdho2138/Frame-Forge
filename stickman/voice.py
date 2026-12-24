"""Read a voice recording: when each word is spoken and which shape the lips have.

    v = Voice("voice.mp3", ["First line.", "Second line."])
    v.words      [(start, end, word, line number), ...]
    v.lines      [(start, end), ...]
    v.lips(t)    ("a", 0.8), or None while nobody speaks

It needs no model and no internet: punctuation is matched with the pauses, and words share the sound between two
pauses by the length of their letters. Loudness decides how far the mouth opens and closes it in every gap.
"""
import re, subprocess, unicodedata
from functools import lru_cache
import numpy as np

RATE, HOP = 16000, 160  # 10 ms steps

A = set("াআaáàâäåआा")
E = set("িীইঈেৈএঐeiyéèêëíîïिीइईेैएऐ")
O = set("ুূউঊোৌওঔঅouwóòôöúùûüुूउऊोौओऔ")
CLOSED = set("পফবভমpbmपफबभम")
BITE = set("fvফভশষসচছজঝযszcjxशषसचछजझय")


def sounds(word):
    """[(mouth, share of the time), ...] for one word. Works on Bangla, Hindi and Latin letters."""
    out, w = [], [c for c in unicodedata.normalize("NFC", word.lower()) if unicodedata.category(c)[0] in "LM"]
    indic = any("\u0900" <= c <= "\u09ff" for c in w)
    for i, c in enumerate(w):
        after = w[i + 1] if i + 1 < len(w) else ""
        if c in A:
            out.append(("a", 1.25))
        elif c in E:
            out.append(("e", 0.95))
        elif c in O:
            out.append(("o", 1.0))
        elif unicodedata.category(c)[0] == "M":
            continue  # hasanta, nukta and nasal signs do not move the lips
        else:
            out.append(("m", 0.55) if c in CLOSED else ("teeth", 0.60) if c in BITE else ("e", 0.42))
            # A bare Indic consonant carries a short vowel, except at the end of the word or inside a conjunct.
            if indic and after and unicodedata.category(after)[0] == "L" and after not in A | E | O:
                out.append(("o", 0.65))
    return out or [("e", 1.0)]


def load(path):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4")


class Voice:
    def __init__(self, path, lines, gap=0.11):
        x = load(path)
        self.length = len(x) / RATE
        n = len(x) // HOP
        e = np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12)
        e = np.convolve(e, np.ones(3) / 3, "same")
        top = np.percentile(e, 97)
        self.db = 20 * np.log10(e / top + 1e-6)
        on = self.db > -27
        # Short dips inside a word are not pauses; clicks are not speech.
        self.on = _close(_close(on, round(gap * 100), False), 4, True)
        self.said = np.concatenate([[0], np.cumsum(self.on)]) / 100  # seconds of speech so far
        self.place(lines)

    def place(self, lines):
        toks = [(w, i) for i, l in enumerate(lines) for w in l.split() if any(unicodedata.category(c)[0] == "L" for c in w)]
        cost = np.array([sum(k for _, k in sounds(w)) + 0.35 for w, _ in toks])
        edge = np.concatenate([[0], np.cumsum(cost)])
        # Places where a pause is likely: 2 at the end of a line or sentence, 1 at a comma.
        mark = [(k + 1, 3.0 if k + 1 == len(toks) or toks[k + 1][1] != i else 2.0 if re.search(r"[.!?।…]['\"”’]?$", w) else 1.0 if re.search(r"[,;:—-]['\"”’]?$", w) else 0) for k, (w, i) in enumerate(toks)]
        mark = [(k, s) for k, s in mark[:-1] if s]
        d = np.diff(np.concatenate([[0], self.on.astype(int), [0]]))
        a, b = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        if not len(a):
            raise ValueError("no speech was found in the recording")
        rests = [(self.said[y], (z - y) / 100, y, z) for y, z in zip(b, a[1:])]
        total = self.said[-1]
        pace = total / edge[-1]
        # Best pairing of marks with pauses, in order, by dynamic programming.
        M = [(0, 0)] + mark + [(len(toks), 0)]
        R = [(0.0, 0, a[0], a[0])] + rests + [(total, 0, b[-1], b[-1])]
        best = {(0, 0): (0.0, None)}
        for i in range(1, len(M)):
            for j in range(1, len(R)):
                if (i == len(M) - 1) != (j == len(R) - 1):
                    continue
                for (p, q), (c, _) in [(k, v) for k, v in best.items() if k[0] < i and k[1] < j]:
                    want, got = (edge[M[i][0]] - edge[M[p][0]]) * pace, R[j][0] - R[q][0]
                    if got <= 0.02:
                        continue
                    s = c + 4.0 * np.log(got / want) ** 2 * min(1.5, want) + sum(M[u][1] for u in range(p + 1, i)) + sum(min(1.5, 2.5 * R[u][1]) for u in range(q + 1, j)) - min(1.0, 1.5 * R[j][1])
                    if (i, j) not in best or s < best[i, j][0]:
                        best[i, j] = s, (p, q)
        at, path = (len(M) - 1, len(R) - 1), []
        while at is not None:
            path.append(at); at = best[at][1]
        path.reverse()
        self.words, self.moves = [], []
        for (p, q), (i, j) in zip(path, path[1:]):
            w0, w1, s0, s1 = M[p][0], M[i][0], R[q][0], R[j][0]
            f = lambda k: s0 + (edge[k] - edge[w0]) / (edge[w1] - edge[w0]) * (s1 - s0)
            for k in range(w0, w1):
                u, v = self.when(f(k), False), self.when(f(k + 1), True)
                self.words.append((u, v, *toks[k]))
                q_ = sounds(toks[k][0]); z = np.concatenate([[0], np.cumsum([y for _, y in q_])]) / sum(y for _, y in q_)
                g = [self.when(f(k) + r * (f(k + 1) - f(k)), False) for r in z]
                self.moves += [(g[r], max(g[r + 1], g[r] + 0.01), q_[r][0]) for r in range(len(q_))]
        self.starts = np.array([m[0] for m in self.moves])
        self.lines = [(min(w[0] for w in self.words if w[3] == i), max(w[1] for w in self.words if w[3] == i)) for i in range(len(lines))]

    def when(self, s, end):
        """Clock time at which this much speech has been heard. end looks back from the pause, otherwise ahead."""
        i = np.searchsorted(self.said, s - 1e-6 if end else s + 1e-6, "left" if end else "right")
        return float(np.clip(i if end else i - 1, 0, len(self.on))) / 100

    def loud(self, t, r=0.03):
        i = int(t * 100); k = max(1, int(r * 100))
        q = self.db[max(0, i - k):i + k + 1]
        return float(q.max()) if len(q) else -99.0

    def lips(self, t):
        """(shape, openness 0 to 1.25) at this moment. Lips lead the sound by about a thirtieth of a second."""
        t += 0.033
        i = int(np.searchsorted(self.starts, t, "right")) - 1
        if i < 0 or t > self.moves[i][1] + 0.05 or self.loud(t) < -26:
            return None
        s = self.moves[i][2]
        k = float(np.clip((self.loud(t, 0.02) + 26) / 20, 0.25, 1.25))
        return ("m", 1.0) if s == "m" else (s, round(k * 5) / 5)


def _close(on, n, v):
    """Turn runs of v shorter than n into the opposite."""
    on = on.copy()
    d = np.flatnonzero(np.diff(np.concatenate([[not v], on, [not v]]).astype(int)))
    for a, b in zip(d[::2], d[1::2]):
        if b - a < n and (v or (a > 0 and b < len(on))):
            on[a:b] = not v
    return on
