"""C-level data model shared by the extension modules.

Dimension exponents are stored as a signed 8 bit count of twelfths, so whole
numbers, halves, thirds, quarters and sixths are exact, and equality is an
exact integer comparison.  The representable range is +/-127/12.
"""

from libc.math cimport fabs, fmax, isfinite, pow as c_pow, round as c_round
from libc.stdint cimport int8_t

cdef enum:
    N_BASE = 7
    DENOM = 12
    EXP_MAX = 127

# tolerance, in twelfths, when a float power or exponent is snapped to the grid
cdef inline double snap_tol() noexcept:
    return 1e-9

cdef struct DData:
    int8_t exponents[7]

cdef struct UData:
    double scale
    DData dimensions


cdef enum Error:
    Success = 0
    DimensionMismatch = 1
    ZeroDiv = 2
    ExponentRange = 3
    InexactExponent = 4
    ScaleRange = 5


cdef inline int check(Error code) except -1:
    """Translate an error code into the matching Python exception."""
    if code == Success:
        return 0
    if code == DimensionMismatch:
        raise ValueError("incompatible dimensions")
    if code == ZeroDiv:
        raise ZeroDivisionError("division by zero")
    if code == ExponentRange:
        raise OverflowError(
            "dimension exponent out of range (the limit is +/-127/12)"
        )
    if code == InexactExponent:
        raise ValueError(
            "dimension exponent is not representable (exponents must be multiples of 1/12)"
        )
    if code == ScaleRange:
        raise OverflowError("unit scale must be positive and finite")
    raise RuntimeError("unknown error (%d)" % <int>code)


cdef inline bint fapprox(double a, double b, double rtol, double atol) noexcept:
    cdef double epsilon = fmax(fabs(atol), fabs(rtol) * fmax(fabs(a), fabs(b)))
    return fabs(a - b) <= epsilon

cdef inline bint valid_scale(double scale) noexcept:
    return scale > 0 and isfinite(scale)

# begin ddata functions

cdef inline bint eq_ddata(const DData& lhs, const DData& rhs) noexcept:
    cdef int i
    for i in range(N_BASE):
        if lhs.exponents[i] != rhs.exponents[i]:
            return False
    return True

cdef inline bint is_dimensionless(const DData& src) noexcept:
    cdef int i
    for i in range(N_BASE):
        if src.exponents[i] != 0:
            return False
    return True

cdef inline void clear_ddata(DData& out) noexcept:
    cdef int i
    for i in range(N_BASE):
        out.exponents[i] = 0

#Success
#ExponentRange
cdef inline Error mul_ddata(DData& out, const DData& lhs, const DData& rhs) noexcept:
    cdef int i
    cdef int value
    for i in range(N_BASE):
        value = <int>lhs.exponents[i] + <int>rhs.exponents[i]
        if value > EXP_MAX or value < -EXP_MAX:
            return ExponentRange
        out.exponents[i] = <int8_t>value
    return Success

#Success
#ExponentRange
cdef inline Error div_ddata(DData& out, const DData& lhs, const DData& rhs) noexcept:
    cdef int i
    cdef int value
    for i in range(N_BASE):
        value = <int>lhs.exponents[i] - <int>rhs.exponents[i]
        if value > EXP_MAX or value < -EXP_MAX:
            return ExponentRange
        out.exponents[i] = <int8_t>value
    return Success

#Success
#ExponentRange
#InexactExponent
cdef inline Error pow_ddata(DData& out, const DData& lhs, double power) noexcept:
    cdef int i
    cdef double value, nearest
    for i in range(N_BASE):
        if lhs.exponents[i] == 0:
            out.exponents[i] = 0
            continue
        value = lhs.exponents[i] * power
        nearest = c_round(value)
        # written so that nan and inf fail the test
        if not (fabs(value - nearest) <= snap_tol()):
            return InexactExponent
        if nearest > EXP_MAX or nearest < -EXP_MAX:
            return ExponentRange
        out.exponents[i] = <int8_t>nearest
    return Success

#Success
cdef inline Error inv_ddata(DData& out, const DData& src) noexcept:
    # exponents never hold -128, so negation can not overflow
    cdef int i
    for i in range(N_BASE):
        out.exponents[i] = <int8_t>(-src.exponents[i])
    return Success

# begin udata functions

cdef inline bint eq_udata(const UData& lhs, const UData& rhs) noexcept:
    return lhs.scale == rhs.scale and eq_ddata(lhs.dimensions, rhs.dimensions)

#Success
#ExponentRange
#ScaleRange
cdef inline Error mul_udata(UData& out, const UData& lhs, const UData& rhs) noexcept:
    cdef double scale = lhs.scale * rhs.scale
    if not valid_scale(scale):
        return ScaleRange
    out.scale = scale
    return mul_ddata(out.dimensions, lhs.dimensions, rhs.dimensions)

#Success
#ExponentRange
#ScaleRange
cdef inline Error div_udata(UData& out, const UData& lhs, const UData& rhs) noexcept:
    cdef double scale
    if rhs.scale == 0:
        return ScaleRange
    scale = lhs.scale / rhs.scale
    if not valid_scale(scale):
        return ScaleRange
    out.scale = scale
    return div_ddata(out.dimensions, lhs.dimensions, rhs.dimensions)

#Success
#ExponentRange
#InexactExponent
#ScaleRange
cdef inline Error pow_udata(UData& out, const UData& lhs, double power) noexcept:
    cdef double scale = c_pow(lhs.scale, power)
    if not valid_scale(scale):
        return ScaleRange
    out.scale = scale
    return pow_ddata(out.dimensions, lhs.dimensions, power)

#Success
#ScaleRange
cdef inline Error inv_udata(UData& out, const UData& src) noexcept:
    cdef double scale
    if src.scale == 0:
        return ScaleRange
    scale = 1.0 / src.scale
    if not valid_scale(scale):
        return ScaleRange
    out.scale = scale
    return inv_ddata(out.dimensions, src.dimensions)

#Success
#DimensionMismatch
cdef inline Error cmp_udata(int& out, const UData& lhs, const UData& rhs) noexcept:
    if not eq_ddata(lhs.dimensions, rhs.dimensions):
        return DimensionMismatch

    if lhs.scale > rhs.scale:
        (&out)[0] = 1
    elif lhs.scale < rhs.scale:
        (&out)[0] = -1
    else:
        (&out)[0] = 0

    return Success

#Success
#DimensionMismatch
cdef inline Error min_udata(UData& out, const UData& lhs, const UData& rhs) noexcept:
    if not eq_ddata(lhs.dimensions, rhs.dimensions):
        return DimensionMismatch

    if lhs.scale < rhs.scale:
        (&out)[0] = lhs
    else:
        (&out)[0] = rhs

    return Success
