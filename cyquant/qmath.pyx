# cython: language_level=3, embedsignature=True
"""Unit aware counterparts of functions from :mod:`math`.

Trigonometric functions take an angle (a dimensionless quantity, such as
``90 * si.degrees``) and return a ratio; their inverses take a ratio and
return an angle in radians.  All of them work on scalar quantities.
"""

cimport cyquant.ctypes as c

cimport cyquant.quantities as q
import cyquant.quantities as q

from libc cimport math

from cyquant import si

#: pi radians
pi = si.radians.promote(math.pi)
#: a quarter turn, pi / 2 radians
eta = si.radians.promote(math.pi / 2)
#: a full turn, 2 pi radians
tau = si.radians.promote(math.pi * 2)


cdef inline double scalar(q.Quantity value) except? -1.0:
    if value.py_value is None:
        return value.c_value
    return float(value.py_value)

cdef inline double in_radians(q.Quantity value) except? -1.0:
    if value is None:
        raise TypeError("Expected Quantity")
    return value.get_as(si.radians)

cdef inline double in_unity(q.Quantity value) except? -1.0:
    if value is None:
        raise TypeError("Expected Quantity")
    return value.get_as(si.unity)


cpdef sin(q.Quantity value):
    """Sine of an angle, as a dimensionless quantity."""
    return si.unity.promote(math.sin(in_radians(value)))

cpdef cos(q.Quantity value):
    """Cosine of an angle, as a dimensionless quantity."""
    return si.unity.promote(math.cos(in_radians(value)))

cpdef sin_cos(q.Quantity value):
    """``(sin(value), cos(value))``."""
    cdef double rads = in_radians(value)
    return (
        si.unity.promote(math.sin(rads)),
        si.unity.promote(math.cos(rads))
    )

cpdef tan(q.Quantity value):
    """Tangent of an angle, as a dimensionless quantity."""
    return si.unity.promote(math.tan(in_radians(value)))

cpdef acos(q.Quantity value):
    """Arc cosine of a ratio, in radians."""
    cdef double ratio = in_unity(value)
    if ratio < -1 or ratio > 1:
        raise ValueError("math domain error")
    return si.radians.promote(math.acos(ratio))

cpdef asin(q.Quantity value):
    """Arc sine of a ratio, in radians."""
    cdef double ratio = in_unity(value)
    if ratio < -1 or ratio > 1:
        raise ValueError("math domain error")
    return si.radians.promote(math.asin(ratio))

cpdef atan(q.Quantity value):
    """Arc tangent of a ratio, in radians."""
    return si.radians.promote(math.atan(in_unity(value)))

cpdef atan2(q.Quantity y, q.Quantity x):
    """Angle of the point ``(x, y)``, in radians.

    ``x`` and ``y`` may be in different units of the same dimensions.  Raises
    :class:`ValueError` if both are zero or their dimensions differ.
    """
    cdef c.UData norm_udata
    cdef double x_norm, y_norm

    if x is None or y is None:
        raise TypeError("Expected Quantity")

    c.check(c.min_udata(norm_udata, y.udata, x.udata))
    x_norm = x.rescale(norm_udata) * scalar(x)
    y_norm = y.rescale(norm_udata) * scalar(y)

    if x_norm == 0 and y_norm == 0:
        raise ValueError("math domain error")

    return si.radians.promote(math.atan2(y_norm, x_norm))

cpdef hypot(q.Quantity x, q.Quantity y):
    """``sqrt(x ** 2 + y ** 2)`` without intermediate overflow, expressed in
    the finer of the two units."""
    cdef q.Quantity ret = q.Quantity.__new__(q.Quantity)
    cdef double x_norm, y_norm

    if x is None or y is None:
        raise TypeError("Expected Quantity")

    c.check(c.min_udata(ret.udata, y.udata, x.udata))
    x_norm = x.rescale(ret.udata) * scalar(x)
    y_norm = y.rescale(ret.udata) * scalar(y)

    ret.py_value = None
    ret.c_value = math.hypot(x_norm, y_norm)
    return ret

cpdef sqrt(q.Quantity value):
    """Square root, the same as ``value ** 0.5``.

    Raises :class:`ValueError` if the resulting dimensions are not
    representable.
    """
    if value is None:
        raise TypeError("Expected Quantity")
    return value.exp(0.5)

cpdef cbrt(q.Quantity value):
    """Real cube root of a scalar quantity.

    Unlike ``value ** (1 / 3)`` this is defined for negative values.
    """
    cdef q.Quantity ret = q.Quantity.__new__(q.Quantity)

    if value is None:
        raise TypeError("Expected Quantity")

    c.check(c.pow_udata(ret.udata, value.udata, 1.0 / 3.0))
    # cbrt of the scale is more accurate than pow(scale, 1/3)
    ret.udata.scale = math.cbrt(value.udata.scale)
    ret.py_value = None
    ret.c_value = math.cbrt(scalar(value))
    return ret
