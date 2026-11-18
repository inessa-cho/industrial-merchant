"""Deterministic random streams (ECONOMIC_ALGORITHM §8.1, OP-ECON-13).

Generator: PCG64, i.e. PCG XSL-RR 128/64 (128-bit LCG state, 64-bit output), the same algorithm as
``numpy.random.PCG64``. Implemented in pure Python so the engine has no third-party dependency (Termux).

Stream derivation ``im-rng-1`` (fixed; any change needs a new RNG_VERSION):

    digest = SHA-256( b"industrial-merchant/rng/v1/" + ascii(master_seed in decimal) + b"/" + ascii(stream_id) )
    initstate = int.from_bytes(digest[0:16], "big")
    initseq   = int.from_bytes(digest[16:32], "big")
    PCG reference seeding (pcg_setseq_128_srandom_r):
        inc = (initseq << 1) | 1 (mod 2^128); state = 0; step; state += initstate; step

Python's built-in ``hash()`` is never used. Each stream is independent: drawing from one never moves another.

Draw methods and how many raw 64-bit outputs each consumes (fixed, documented so call sites stay stable):
    next64()             1
    random()             1   (next64 >> 11) * 2^-53, in [0, 1)
    open_random()        1   ((next64 >> 11) + 0.5) * 2^-53, in (0, 1)
    uniform(a, b)        1   a + (b - a) * random()
    normal(mu, sd)       1   mu + sd * Phi^-1(open_random())            (inverse-CDF, portable_math.inv_cdf)
    truncated_normal()   1   inverse-CDF restricted to [Phi(lo), Phi(hi)] (portable_math.cdf, cached)

All variates use portable_math (no C-library or C-accelerated statistics code), so a seed gives bit-identical
results on every CPU, OS and Python version (tested arm64 vs x86_64).
    below(n)             >=1 unbiased integer in [0, n) by rejection
    shuffle(list)        len-1 calls of below()
"""
import hashlib

from .portable_math import cdf as _cdf, inv_cdf as _inv_cdf

RNG_IMPLEMENTATION = "PCG64 (PCG XSL-RR 128/64), pure Python, industrial_merchant.rng; variates via industrial_merchant.portable_math"
RNG_VERSION = "im-rng-1"
RNG_DERIVATION = ("SHA-256(b'industrial-merchant/rng/v1/' + master_seed decimal + b'/' + stream_id): bytes 0-15 initstate, "
                  "16-31 initseq; PCG reference srandom seeding")

STREAM_IDS = ("news_schedule", "global_price_noise", "country_market_variation", "market_inventory",
              "transport_accidents", "house_resale", "final_house_valuation")

_MASK128 = (1 << 128) - 1
_MASK64 = (1 << 64) - 1
_MULT = 0x2360ED051FC65DA44385DF649FCCF645  # PCG default 128-bit multiplier (same as numpy)
_INV53 = 1.0 / 9007199254740992.0


class PCG64:
    __slots__ = ("state", "inc")

    def __init__(self, state, inc):
        self.state = state & _MASK128
        self.inc = inc & _MASK128 | 1

    @classmethod
    def from_seed(cls, initstate, initseq):
        g = cls(0, (initseq << 1) | 1)
        g._step()
        g.state = (g.state + initstate) & _MASK128
        g._step()
        return g

    def _step(self):
        self.state = (self.state * _MULT + self.inc) & _MASK128

    def next64(self):
        self._step()
        s = self.state
        x = ((s >> 64) ^ s) & _MASK64
        r = s >> 122
        return ((x >> r) | (x << ((-r) & 63))) & _MASK64

    def random(self):
        return (self.next64() >> 11) * _INV53

    def open_random(self):
        return ((self.next64() >> 11) + 0.5) * _INV53

    def uniform(self, a, b):
        return a + (b - a) * self.random()

    def normal(self, mu, sd):
        return mu + sd * _inv_cdf(self.open_random())

    def truncated_normal(self, mu, sd, lo, hi):
        if sd <= 0:
            return min(max(mu, lo), hi)
        pa, pb = _cdf((lo - mu) / sd), _cdf((hi - mu) / sd)
        x = mu + sd * _inv_cdf(pa + (pb - pa) * self.open_random())
        return min(max(x, lo), hi)

    def below(self, n):
        if n <= 0:
            raise ValueError("n must be positive")
        limit = (1 << 64) - ((1 << 64) % n)
        while True:
            x = self.next64()
            if x < limit:
                return x % n

    def shuffle(self, items):
        for i in range(len(items) - 1, 0, -1):
            j = self.below(i + 1)
            items[i], items[j] = items[j], items[i]

    def get_state(self):
        return {"state": format(self.state, "032x"), "inc": format(self.inc, "032x")}

    @classmethod
    def from_state(cls, d):
        return cls(int(d["state"], 16), int(d["inc"], 16))


def derive(master_seed, stream_id):
    if not isinstance(master_seed, int) or isinstance(master_seed, bool) or master_seed < 0:
        raise ValueError("master_seed must be a non-negative integer")
    if stream_id not in STREAM_IDS:
        raise ValueError(f"unknown stream id {stream_id!r}")
    dg = hashlib.sha256(b"industrial-merchant/rng/v1/" + str(master_seed).encode("ascii") + b"/" + stream_id.encode("ascii")).digest()
    return PCG64.from_seed(int.from_bytes(dg[:16], "big"), int.from_bytes(dg[16:], "big"))


class Streams:
    """The seven named engine streams for one game."""

    def __init__(self, master_seed=None, states=None):
        if states is not None:
            if set(states) != set(STREAM_IDS):
                raise ValueError("saved RNG streams do not match the stream identifier set")
            self.g = {k: PCG64.from_state(states[k]) for k in STREAM_IDS}
        else:
            self.g = {k: derive(master_seed, k) for k in STREAM_IDS}

    def __getitem__(self, k):
        return self.g[k]

    def get_state(self):
        return {k: self.g[k].get_state() for k in STREAM_IDS}


def rng_record():
    return {"implementation": RNG_IMPLEMENTATION, "version": RNG_VERSION, "derivation": RNG_DERIVATION, "streams": list(STREAM_IDS)}
