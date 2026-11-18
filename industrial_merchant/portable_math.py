"""Bit-portable math for random variates.

CPython's C-accelerated ``statistics.NormalDist.inv_cdf`` and the platform ``erf``/``log`` can differ in the
last bits between CPUs and C libraries (for example fused multiply-add on arm64 versus x86_64), which would make
the same seed give different games on a Mac, a PC and Android/Termux. Everything here uses only IEEE-754
operations that Python performs one at a time with correct rounding (+, -, *, /, math.sqrt, math.frexp), or
``decimal`` arithmetic, so results are identical on every platform and Python version.
"""
import math
from decimal import Decimal, localcontext
from functools import lru_cache

_LN2_HI = 6.93147180369123816490e-01   # fdlibm split of ln 2; e * _LN2_HI is exact for |e| < 2^20
_LN2_LO = 1.90821492927058770002e-10
_SQRT_HALF = 0.7071067811865476
_ATANH_COEF = tuple(1.0 / (2 * k + 1) for k in range(14))


def ln(x):
    """Natural log of a positive finite float: exact frexp reduction + atanh series (|z| <= 0.1716, 14 terms)."""
    if not x > 0.0:
        raise ValueError("ln of a non-positive number")
    m, e = math.frexp(x)
    if m < _SQRT_HALF:
        m *= 2.0
        e -= 1
    z = (m - 1.0) / (m + 1.0)
    z2 = z * z
    s = 0.0
    for c in reversed(_ATANH_COEF):
        s = s * z2 + c
    return e * _LN2_HI + (e * _LN2_LO + 2.0 * z * s)


def inv_cdf(p):
    """Standard normal quantile, Wichura AS241 (same rational approximation as CPython), portable ops only."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    q = p - 0.5
    if abs(q) <= 0.425:
        r = 0.180625 - q * q
        num = (((((((2.5090809287301226727e+3 * r + 3.3430575583588128105e+4) * r + 6.7265770927008700853e+4) * r
                   + 4.5921953931549871457e+4) * r + 1.3731693765509461125e+4) * r + 1.9715909503065514427e+3) * r
                + 1.3314166789178437745e+2) * r + 3.3871328727963666080e+0) * q
        den = (((((((5.2264952788528545610e+3 * r + 2.8729085735721942674e+4) * r + 3.9307895800092710610e+4) * r
                   + 2.1213794301586595867e+4) * r + 5.3941960214247511077e+3) * r + 6.8718700749205790830e+2) * r
                + 4.2313330701600911252e+1) * r + 1.0)
        return num / den
    r = p if q <= 0.0 else 1.0 - p
    r = math.sqrt(-ln(r))
    if r <= 5.0:
        r = r - 1.6
        num = (((((((7.74545014278341407640e-4 * r + 2.27238449892691845833e-2) * r + 2.41780725177450611770e-1) * r
                   + 1.27045825245236838258e+0) * r + 3.64784832476320460504e+0) * r + 5.76949722146069140550e+0) * r
                + 4.63033784615654529590e+0) * r + 1.42343711074968357734e+0)
        den = (((((((1.05075007164441684324e-9 * r + 5.47593808499534494600e-4) * r + 1.51986665636164571966e-2) * r
                   + 1.48103976427480074590e-1) * r + 6.89767334985100004550e-1) * r + 1.67638483018380384940e+0) * r
                + 2.05319162663775882187e+0) * r + 1.0)
    else:
        r = r - 5.0
        num = (((((((2.01033439929228813265e-7 * r + 2.71155556874348757815e-5) * r + 1.24266094738807843860e-3) * r
                   + 2.65321895265761230930e-2) * r + 2.96560571828504891230e-1) * r + 1.78482653991729133580e+0) * r
                + 5.46378491116411436990e+0) * r + 6.65790464350110377720e+0)
        den = (((((((2.04426310338993978564e-15 * r + 1.42151175831644588870e-7) * r + 1.84631831751005468180e-5) * r
                   + 7.86869131145613259100e-4) * r + 1.48753612908506148525e-2) * r + 1.36929880922735805310e-1) * r
                + 5.99832206555887937690e-1) * r + 1.0)
    x = num / den
    return -x if q < 0.0 else x


_PI = Decimal("3.14159265358979323846264338327950288419716939937510582097494459")


@lru_cache(maxsize=256)
def cdf(x):
    """Standard normal CDF in 60-digit decimal arithmetic, rounded once to float. Cached (used for fixed bounds)."""
    with localcontext() as ctx:
        ctx.prec = 60
        t = Decimal(x) / Decimal(2).sqrt()       # Phi(x) = erfc(-t) / 2
        u = -t
        if abs(u) <= 3:
            term, total, n = u, u, 0
            u2 = u * u
            while True:
                n += 1
                term = -term * u2 / n
                add = term / (2 * n + 1)
                total += add
                if abs(add) < Decimal("1e-58"):
                    break
            erfc = 1 - 2 / _PI.sqrt() * total
        else:
            a = abs(u)
            f = Decimal(0)
            for k in range(200, 0, -1):          # continued fraction for erfc(a), a > 3
                f = (Decimal(k) / 2) / (a + f)
            erfc_pos = (-(a * a)).exp() / _PI.sqrt() / (a + f)
            erfc = erfc_pos if u > 0 else 2 - erfc_pos
        return float(erfc / 2)
