# cython: language_level=3, embedsignature=True
"""Units and quantities."""

import copy

cimport cython

from cpython.object cimport (
    Py_EQ, Py_GE, Py_GT, Py_LE, Py_LT, Py_NE, PyObject_RichCompare
)
from libc.math cimport fabs, floor, fmax, pow as c_pow

cimport cyquant.ctypes as c
cimport cyquant.dimensions as d
import cyquant.dimensions as d


# begin value helpers
#
# A quantity keeps its value in one of two places.  Plain python floats and
# ints are held as a C double (`c_value`, with `py_value` set to None) so the
# common case never touches the interpreter.  Anything else (numpy arrays,
# complex numbers, mpmath numbers ...) is held as a python object in
# `py_value`.

cdef inline int as_double(object value, double* out) except -1:
    """True if `value` is exactly a float or an int that fits in a double."""
    cdef type value_type = type(value)
    if value_type is float:
        out[0] = <double>value
        return 1
    if value_type is int:
        try:
            out[0] = <double>value
        except OverflowError:
            return 0
        return 1
    return 0

cdef inline int set_value(Quantity out, object value) except -1:
    if value is None:
        raise TypeError("quantity value can not be None")
    if as_double(value, &out.c_value):
        out.py_value = None
    else:
        out.py_value = value
    return 0

cdef inline int q_norm(Quantity out) except -1:
    """Move a python float or int result back into the C representation."""
    if as_double(out.py_value, &out.c_value):
        out.py_value = None
    return 0

cdef inline object q_value(Quantity self):
    if self.py_value is None:
        return self.c_value
    return self.py_value

cdef inline Quantity new_quantity(const c.UData& udata, object value):
    cdef Quantity ret = Quantity.__new__(Quantity)
    ret.udata = udata
    set_value(ret, value)
    return ret

cdef inline SIUnit new_unit(const c.UData& udata):
    cdef SIUnit ret = SIUnit.__new__(SIUnit)
    ret.data = udata
    return ret

cdef inline tuple dims_key(const c.DData& data):
    cdef int i
    return tuple([data.exponents[i] for i in range(c.N_BASE)])


# begin multiplication and division helpers

cdef int parse_q(Quantity out, object py_obj) except -1:
    """Initialize `out` from a quantity, a unit or a bare value."""
    cdef type value_type = type(py_obj)

    if value_type is Quantity:
        out.py_value = (<Quantity>py_obj).py_value
        out.c_value = (<Quantity>py_obj).c_value
        out.udata = (<Quantity>py_obj).udata
        return 0

    if value_type is SIUnit:
        out.py_value = None
        out.c_value = 1.0
        out.udata = (<SIUnit>py_obj).data
        return 0

    out.udata.scale = 1.0
    c.clear_ddata(out.udata.dimensions)
    return set_value(out, py_obj)

cdef int q_assign_mul(Quantity out, object rhs) except -1:
    cdef type value_type = type(rhs)
    cdef Quantity other
    cdef double factor

    if value_type is Quantity:
        other = <Quantity>rhs
        c.check(c.mul_udata(out.udata, out.udata, other.udata))

        if out.py_value is None and other.py_value is None:
            out.c_value = out.c_value * other.c_value
            return 0

        out.py_value = q_value(out) * q_value(other)
        return q_norm(out)

    if value_type is SIUnit:
        return c.check(c.mul_udata(out.udata, out.udata, (<SIUnit>rhs).data))

    if out.py_value is None and as_double(rhs, &factor):
        out.c_value = out.c_value * factor
        return 0

    out.py_value = q_value(out) * rhs
    return q_norm(out)

cdef int q_assign_div(Quantity out, object rhs) except -1:
    cdef type value_type = type(rhs)
    cdef Quantity other
    cdef double divisor

    if value_type is Quantity:
        other = <Quantity>rhs
        c.check(c.div_udata(out.udata, out.udata, other.udata))

        if out.py_value is None and other.py_value is None:
            if other.c_value == 0:
                raise ZeroDivisionError("quantity division by zero")
            out.c_value = out.c_value / other.c_value
            return 0

        out.py_value = q_value(out) / q_value(other)
        return q_norm(out)

    if value_type is SIUnit:
        return c.check(c.div_udata(out.udata, out.udata, (<SIUnit>rhs).data))

    if out.py_value is None and as_double(rhs, &divisor):
        if divisor == 0:
            raise ZeroDivisionError("quantity division by zero")
        out.c_value = out.c_value / divisor
        return 0

    out.py_value = q_value(out) / rhs
    return q_norm(out)

cdef object q_mul(object lhs, object rhs):
    if lhs is None or rhs is None:
        return NotImplemented
    cdef Quantity ret = Quantity.__new__(Quantity)
    parse_q(ret, lhs)
    q_assign_mul(ret, rhs)
    return ret

cdef object q_div(object lhs, object rhs):
    if lhs is None or rhs is None:
        return NotImplemented
    cdef Quantity ret = Quantity.__new__(Quantity)
    parse_q(ret, lhs)
    q_assign_div(ret, rhs)
    return ret

cdef Quantity q_add(Quantity lhs, Quantity rhs, bint subtract):
    """lhs + rhs or lhs - rhs, expressed in the finer of the two units."""
    cdef Quantity ret = Quantity.__new__(Quantity)
    cdef double scale_l, scale_r, value_l, value_r
    cdef object py_l, py_r

    c.check(c.min_udata(ret.udata, lhs.udata, rhs.udata))
    scale_l = lhs.udata.scale / ret.udata.scale
    scale_r = rhs.udata.scale / ret.udata.scale

    if lhs.py_value is None and rhs.py_value is None:
        value_l = lhs.c_value * scale_l
        value_r = rhs.c_value * scale_r
        ret.py_value = None
        ret.c_value = value_l - value_r if subtract else value_l + value_r
        return ret

    py_l = q_value(lhs) * scale_l
    py_r = q_value(rhs) * scale_r
    ret.py_value = py_l - py_r if subtract else py_l + py_r
    q_norm(ret)
    return ret

cdef object q_richcmp(Quantity lhs, Quantity rhs, int op):
    cdef double value_l, value_r

    if not c.eq_ddata(lhs.udata.dimensions, rhs.udata.dimensions):
        if op == Py_EQ:
            return False
        if op == Py_NE:
            return True
        raise ValueError("incompatible dimensions")

    if lhs.py_value is None and rhs.py_value is None:
        value_l = lhs.c_value * lhs.udata.scale
        value_r = rhs.c_value * rhs.udata.scale
        if op == Py_EQ:
            return value_l == value_r
        if op == Py_NE:
            return value_l != value_r
        if op == Py_LT:
            return value_l < value_r
        if op == Py_LE:
            return value_l <= value_r
        if op == Py_GT:
            return value_l > value_r
        return value_l >= value_r

    return PyObject_RichCompare(
        q_value(lhs) * lhs.udata.scale, q_value(rhs) * rhs.udata.scale, op
    )


def _iterate(Quantity self):
    for value in self.py_value:
        yield new_quantity(self.udata, value)


@cython.final
cdef class SIUnit:
    """A unit of measure: ``scale`` coherent SI units of some dimension.

    ``SIUnit(0.001, Dimensions(m=1))`` is the millimeter.  Units are immutable
    and hashable, and are normally built from the constants in
    :mod:`cyquant.si`::

        >>> from cyquant import si, SIUnit
        >>> knots = SIUnit(1852 / 3600) * si.meters / si.seconds
        >>> speed = 12 * knots
        >>> round(speed.get_as(si.kilometers / si.hours), 3)
        22.224

    * ``unit * unit``, ``unit / unit``, ``~unit`` and ``unit ** power`` give
      units.
    * ``value * unit`` and ``value / unit`` wrap any other value in a
      :class:`Quantity`.
    * ``==`` is exact, on both scale and dimensions; see :meth:`approx` for a
      tolerant comparison.  The ordering operators compare scales and raise
      :class:`ValueError` across dimensions.

    The scale must be positive and finite.
    """

    # numpy must defer to our reflected operators: without this
    # ``array * unit`` is broadcast into an object array of quantities.
    __array_ufunc__ = None

    @staticmethod
    def Unit(scale=1, kg=0, m=0, s=0, k=0, a=0, mol=0, cd=0):
        """Build a unit directly from a scale and base unit exponents."""
        return SIUnit(scale, d.Dimensions(kg, m, s, k, a, mol, cd))

    @property
    def scale(self):
        """Size of this unit in coherent SI units."""
        return self.data.scale

    @property
    def dimensions(self):
        """The :class:`~cyquant.Dimensions` this unit measures."""
        cdef d.Dimensions dims = d.Dimensions.__new__(d.Dimensions)
        dims.data = self.data.dimensions
        return dims

    @property
    def kg(self):
        """Mass exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[0])

    @property
    def m(self):
        """Length exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[1])

    @property
    def s(self):
        """Time exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[2])

    @property
    def k(self):
        """Temperature exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[3])

    @property
    def a(self):
        """Electric current exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[4])

    @property
    def mol(self):
        """Amount of substance exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[5])

    @property
    def cd(self):
        """Luminous intensity exponent."""
        return d.exponent_to_py(self.data.dimensions.exponents[6])

    def __init__(SIUnit self, double scale=1.0, d.Dimensions dims=None):
        if not c.valid_scale(scale):
            raise ValueError("arg 'scale' must be positive and finite")
        self.data.scale = scale
        if dims is None:
            c.clear_ddata(self.data.dimensions)
        else:
            self.data.dimensions = dims.data

    # Wrapping Methods

    def pack(SIUnit self, *args):
        """Wrap each positional argument; see :meth:`quantities`."""
        return self.quantities(args)

    def unpack(SIUnit self, *args):
        """Unwrap each positional argument; see :meth:`values`."""
        return self.values(args)

    def quantities(SIUnit self, iterable):
        """Lazily :meth:`promote` every value of ``iterable``."""
        for value in iterable:
            yield self.promote(value)

    def values(SIUnit self, iterable):
        """Lazily :meth:`demote` every quantity of ``iterable``."""
        for quantity in iterable:
            yield self.demote(quantity)

    cpdef promote(SIUnit self, object value):
        """Wrap a bare value as a :class:`Quantity` measured in this unit.

        Unlike ``value * unit`` this never treats ``value`` as a quantity or
        unit, which makes it the right tool for arbitrary payloads.
        """
        return new_quantity(self.data, value)

    cpdef demote(SIUnit self, Quantity value):
        """The bare value of a quantity, expressed in this unit.

        The same as ``value.get_as(self)``.
        """
        if value is None:
            raise TypeError("Expected Quantity")
        return value.get_as(self)

    def __call__(SIUnit self, iterable):
        return self.quantities(iterable)

    # Comparison Methods

    cpdef is_of(SIUnit self, d.Dimensions dims):
        """True if this unit measures ``dims``."""
        if dims is None:
            raise TypeError("Expected Dimensions")
        return c.eq_ddata(self.data.dimensions, dims.data)

    def __eq__(SIUnit self, other):
        if type(other) is not SIUnit:
            return NotImplemented
        return c.eq_udata(self.data, (<SIUnit>other).data)

    def __ne__(SIUnit self, other):
        if type(other) is not SIUnit:
            return NotImplemented
        return not c.eq_udata(self.data, (<SIUnit>other).data)

    def __lt__(SIUnit self, other):
        if type(other) is not SIUnit:
            return NotImplemented
        return self.cmp(other) < 0

    def __le__(SIUnit self, other):
        if type(other) is not SIUnit:
            return NotImplemented
        return self.cmp(other) <= 0

    def __gt__(SIUnit self, other):
        if type(other) is not SIUnit:
            return NotImplemented
        return self.cmp(other) > 0

    def __ge__(SIUnit self, other):
        if type(other) is not SIUnit:
            return NotImplemented
        return self.cmp(other) >= 0

    cpdef cmp(SIUnit self, SIUnit other):
        """-1, 0 or 1 as this unit is smaller than, equal to or larger than
        ``other``.  Raises :class:`ValueError` across dimensions."""
        cdef int signum = 0
        if other is None:
            raise TypeError("Expected SIUnit")
        c.check(c.cmp_udata(signum, self.data, other.data))
        return signum

    cpdef approx(SIUnit self, SIUnit other, double rtol=1e-9, double atol=0.0):
        """True if the scales agree to within ``rtol`` (relative to the
        larger) or ``atol``.  Raises :class:`ValueError` across dimensions."""
        if other is None:
            raise TypeError("Expected SIUnit")
        if not c.eq_ddata(self.data.dimensions, other.data.dimensions):
            raise ValueError("incompatible dimensions")
        return c.fapprox(self.data.scale, other.data.scale, rtol, atol)

    cpdef bint compatible(SIUnit self, SIUnit other) except -1:
        """True if both units measure the same dimensions."""
        if other is None:
            raise TypeError("Expected SIUnit")
        return c.eq_ddata(self.data.dimensions, other.data.dimensions)

    # Arithmetic Methods

    def __mul__(SIUnit self, other):
        cdef type other_type = type(other)
        cdef SIUnit ret
        if other_type is SIUnit:
            ret = SIUnit.__new__(SIUnit)
            c.check(c.mul_udata(ret.data, self.data, (<SIUnit>other).data))
            return ret
        if other is None or other_type is Quantity:
            return NotImplemented
        return new_quantity(self.data, other)

    def __rmul__(SIUnit self, other):
        if other is None or type(other) is Quantity:
            return NotImplemented
        return new_quantity(self.data, other)

    def __truediv__(SIUnit self, other):
        cdef type other_type = type(other)
        cdef SIUnit ret
        if other_type is SIUnit:
            ret = SIUnit.__new__(SIUnit)
            c.check(c.div_udata(ret.data, self.data, (<SIUnit>other).data))
            return ret
        if other is None or other_type is Quantity:
            return NotImplemented
        return new_quantity(self.data, 1 / other)

    def __rtruediv__(SIUnit self, other):
        if other is None or type(other) is Quantity:
            return NotImplemented
        cdef c.UData inverse
        c.check(c.inv_udata(inverse, self.data))
        return new_quantity(inverse, other)

    def __invert__(SIUnit self):
        cdef SIUnit ret = SIUnit.__new__(SIUnit)
        c.check(c.inv_udata(ret.data, self.data))
        return ret

    def __pow__(SIUnit self, power, modulo):
        if modulo is not None:
            return NotImplemented
        return self.exp(power)

    cpdef SIUnit exp(SIUnit self, double power):
        """Raise to a real power; the same as ``self ** power``.

        Raises :class:`ValueError` if a resulting dimension exponent is not a
        multiple of 1/12 and :class:`OverflowError` if one leaves the range.
        """
        cdef SIUnit ret = SIUnit.__new__(SIUnit)
        c.check(c.pow_udata(ret.data, self.data, power))
        return ret

    def __copy__(SIUnit self):
        return self

    def __deepcopy__(SIUnit self, memo):
        return self

    def __reduce__(SIUnit self):
        return (SIUnit, (self.data.scale, self.dimensions))

    def __hash__(SIUnit self):
        return hash((self.data.scale, dims_key(self.data.dimensions)))

    def __str__(SIUnit self):
        if c.is_dimensionless(self.data.dimensions):
            return repr(self.data.scale)
        if self.data.scale == 1.0:
            return d.format_ddata(self.data.dimensions)
        return "%r·%s" % (self.data.scale, d.format_ddata(self.data.dimensions))

    def __repr__(SIUnit self):
        return "SIUnit(%r, %r)" % (self.data.scale, self.dimensions)


@cython.final
cdef class Quantity:
    """A value together with the unit it is measured in.

    Quantities are usually made by multiplying a value by a unit::

        >>> from cyquant import si
        >>> force = 10 * si.kilonewtons
        >>> area = 100 * si.millimeters ** 2
        >>> stress = force / area
        >>> stress.get_as(si.megapascals)
        100.0

    The value can be any object that supports the arithmetic you use: a
    float, a complex number, a numpy array, an mpmath number.  Plain floats
    and ints are stored as a C double and take a fast path.

    * ``*`` and ``/`` accept quantities, units and bare values.
    * ``+`` and ``-`` need a quantity of the same dimensions on both sides and
      raise :class:`ValueError` otherwise.  The result is expressed in the
      finer of the two units.
    * ``**`` takes a real power.
    * ``==`` and ``!=`` compare the physical amount, so ``1 * si.meters ==
      1000 * si.millimeters``, and quantities of different dimensions are
      simply unequal.  The comparison is exact; see :meth:`r_approx`,
      :meth:`a_approx` and :meth:`q_approx` for tolerances.
    * ``<``, ``<=``, ``>`` and ``>=`` raise :class:`ValueError` across
      dimensions.
    * ``~q`` is the reciprocal.

    Quantities whose value is a float or an int are hashable; equal
    quantities hash alike whatever their unit.
    """

    __array_ufunc__ = None

    @property
    def q(self):
        """The bare value, in :attr:`units`.  Short for :attr:`quantity`."""
        return q_value(self)

    @property
    def quantity(self):
        """The bare value, in :attr:`units`."""
        return q_value(self)

    @property
    def units(self):
        """The :class:`SIUnit` the value is measured in."""
        return new_unit(self.udata)

    @property
    def dimensions(self):
        """The :class:`~cyquant.Dimensions` of this quantity."""
        cdef d.Dimensions dims = d.Dimensions.__new__(d.Dimensions)
        dims.data = self.udata.dimensions
        return dims

    def __init__(Quantity self, object value, SIUnit units not None):
        self.udata = units.data
        set_value(self, value)

    cdef double rescale(Quantity self, const c.UData& units) except -1.0:
        """The factor that converts this quantity's value to `units`."""
        if not c.eq_ddata(self.udata.dimensions, units.dimensions):
            raise ValueError("incompatible dimensions")
        return self.udata.scale / units.scale

    cpdef is_of(Quantity self, d.Dimensions dims):
        """True if this quantity has dimensions ``dims``."""
        if dims is None:
            raise TypeError("Expected Dimensions")
        return c.eq_ddata(self.udata.dimensions, dims.data)

    cpdef get_as(Quantity self, SIUnit units):
        """The bare value expressed in ``units``.

        Raises :class:`ValueError` if ``units`` has different dimensions.
        """
        if units is None:
            raise TypeError("Expected SIUnit")

        if self.py_value is None:
            return self.c_value * self.rescale(units.data)
        return self.py_value * self.rescale(units.data)

    cpdef round_as(Quantity self, SIUnit units, int places=0):
        """Like :meth:`get_as`, rounded to ``places`` decimal places."""
        return round(self.get_as(units), places)

    cpdef Quantity cvt_to(Quantity self, SIUnit units):
        """The same quantity expressed in ``units``.

        Raises :class:`ValueError` if ``units`` has different dimensions.
        """
        if units is None:
            raise TypeError("Expected SIUnit")

        if c.eq_udata(self.udata, units.data):
            return self

        return new_quantity(units.data, self.get_as(units))

    cpdef Quantity round_to(Quantity self, SIUnit units, int places=0):
        """Like :meth:`cvt_to`, with the value rounded to ``places`` decimal
        places."""
        return new_quantity(units.data, round(self.get_as(units), places))

    # Comparison Methods

    def __eq__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_richcmp(self, other, Py_EQ)

    def __ne__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_richcmp(self, other, Py_NE)

    def __lt__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_richcmp(self, other, Py_LT)

    def __le__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_richcmp(self, other, Py_LE)

    def __gt__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_richcmp(self, other, Py_GT)

    def __ge__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_richcmp(self, other, Py_GE)

    def equiv(Quantity self, Quantity other not None):
        """The same as ``self == other`` for two quantities."""
        return q_richcmp(self, other, Py_EQ)

    cpdef bint compatible(Quantity self, Quantity other) except -1:
        """True if both quantities have the same dimensions."""
        if other is None:
            raise TypeError("Expected Quantity")
        return c.eq_ddata(self.udata.dimensions, other.udata.dimensions)

    cpdef r_approx(Quantity self, Quantity other, double rtol=1e-9):
        """True if the two quantities agree to within ``rtol``, relative to
        the larger magnitude: ``|a - b| <= rtol * max(|a|, |b|)``.

        The result does not depend on the units either quantity is expressed
        in.  Like :func:`math.isclose` with no absolute tolerance, nothing but
        zero is close to zero.  Raises :class:`ValueError` across dimensions.
        """
        cdef c.UData u_min
        cdef double scale_l, scale_r, value_l, value_r
        cdef object py_l, py_r, delta, tol

        if other is None:
            raise TypeError("Expected Quantity")

        c.check(c.min_udata(u_min, self.udata, other.udata))
        scale_l = self.udata.scale / u_min.scale
        scale_r = other.udata.scale / u_min.scale

        if self.py_value is None and other.py_value is None:
            value_l = self.c_value * scale_l
            value_r = other.c_value * scale_r
            return fabs(value_l - value_r) <= fabs(rtol) * fmax(fabs(value_l), fabs(value_r))

        py_l = q_value(self) * scale_l
        py_r = q_value(other) * scale_r
        delta = abs(py_l - py_r)
        tol = fabs(rtol)
        # written without max() so that array values compare elementwise
        return (delta <= tol * abs(py_l)) | (delta <= tol * abs(py_r))

    cpdef a_approx(Quantity self, Quantity other, double atol=1e-6):
        """True if the two quantities differ by no more than ``atol``.

        ``atol`` is a bare number measured in the *finer* of the two
        quantities' units, so its meaning depends on the operands.  Prefer
        :meth:`q_approx`, which takes the tolerance as a quantity.  Raises
        :class:`ValueError` across dimensions.
        """
        cdef c.UData u_min
        cdef double scale_l, scale_r

        if other is None:
            raise TypeError("Expected Quantity")

        c.check(c.min_udata(u_min, self.udata, other.udata))
        scale_l = self.udata.scale / u_min.scale
        scale_r = other.udata.scale / u_min.scale

        if self.py_value is None and other.py_value is None:
            return fabs(self.c_value * scale_l - other.c_value * scale_r) <= fabs(atol)

        return abs(q_value(self) * scale_l - q_value(other) * scale_r) <= fabs(atol)

    cpdef q_approx(Quantity self, Quantity other, Quantity qtol):
        """True if the two quantities differ by no more than the quantity
        ``qtol``::

            >>> from cyquant import si
            >>> a = 1 * si.kilometers
            >>> b = 1000001 * si.millimeters
            >>> a.q_approx(b, 2 * si.millimeters)
            True

        Raises :class:`ValueError` unless all three share dimensions.
        """
        cdef double scale_l, scale_r

        if other is None or qtol is None:
            raise TypeError("Expected Quantity")

        scale_l = self.rescale(qtol.udata)
        scale_r = other.rescale(qtol.udata)

        if self.py_value is None and other.py_value is None and qtol.py_value is None:
            return fabs(self.c_value * scale_l - other.c_value * scale_r) <= fabs(qtol.c_value)

        return abs(q_value(self) * scale_l - q_value(other) * scale_r) <= abs(q_value(qtol))

    # Arithmetic Methods

    def __add__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_add(self, other, False)

    def __sub__(Quantity self, other):
        if type(other) is not Quantity:
            return NotImplemented
        return q_add(self, other, True)

    def __mul__(Quantity self, other):
        return q_mul(self, other)

    def __rmul__(Quantity self, other):
        return q_mul(other, self)

    def __truediv__(Quantity self, other):
        return q_div(self, other)

    def __rtruediv__(Quantity self, other):
        return q_div(other, self)

    def __pow__(Quantity self, power, modulo):
        if modulo is not None:
            return NotImplemented
        return self.exp(power)

    def __neg__(Quantity self):
        cdef Quantity ret = Quantity.__new__(Quantity)
        ret.udata = self.udata
        if self.py_value is None:
            ret.py_value = None
            ret.c_value = -self.c_value
        else:
            ret.py_value = -self.py_value
        return ret

    def __pos__(Quantity self):
        return self

    def __invert__(Quantity self):
        cdef Quantity ret = Quantity.__new__(Quantity)
        c.check(c.inv_udata(ret.udata, self.udata))

        if self.py_value is None:
            if self.c_value == 0:
                raise ZeroDivisionError("quantity division by zero")
            ret.py_value = None
            ret.c_value = 1.0 / self.c_value
        else:
            ret.py_value = 1.0 / self.py_value
            q_norm(ret)
        return ret

    def __abs__(Quantity self):
        cdef Quantity ret = Quantity.__new__(Quantity)
        ret.udata = self.udata

        if self.py_value is None:
            ret.py_value = None
            ret.c_value = fabs(self.c_value)
        else:
            ret.py_value = abs(self.py_value)
            q_norm(ret)
        return ret

    cpdef Quantity exp(Quantity self, object power):
        """Raise to a real power; the same as ``self ** power``.

        The power applies to the value, the unit's scale and its dimensions.
        Raises :class:`ValueError` if a resulting dimension exponent is not a
        multiple of 1/12 (``meters ** 0.2``) and :class:`OverflowError` if one
        leaves the range.  Dimensionless quantities accept any power.
        """
        cdef double c_power = power
        cdef Quantity ret = Quantity.__new__(Quantity)

        c.check(c.pow_udata(ret.udata, self.udata, c_power))

        if self.py_value is not None:
            ret.py_value = self.py_value ** power
            q_norm(ret)
        elif (self.c_value < 0 and c_power != floor(c_power)) or (self.c_value == 0 and c_power < 0):
            # defer to python: a complex result or ZeroDivisionError
            set_value(ret, (<object>self.c_value) ** power)
        else:
            ret.py_value = None
            ret.c_value = c_pow(self.c_value, c_power)

        return ret

    def __copy__(Quantity self):
        if self.py_value is None:
            return self

        cdef Quantity ret = Quantity.__new__(Quantity)
        ret.py_value = copy.copy(self.py_value)
        ret.udata = self.udata
        return ret

    def __deepcopy__(Quantity self, memo):
        if self.py_value is None:
            return self

        cdef Quantity ret = Quantity.__new__(Quantity)
        ret.py_value = copy.deepcopy(self.py_value, memo)
        ret.udata = self.udata
        return ret

    def __reduce__(Quantity self):
        return (Quantity, (q_value(self), self.units))

    def __bool__(Quantity self):
        if self.py_value is None:
            return self.c_value != 0
        return bool(self.py_value)

    def __float__(Quantity self):
        """The bare value as a float, in whatever :attr:`units` it has."""
        if self.py_value is None:
            return self.c_value
        return float(self.py_value)

    def __int__(Quantity self):
        """The bare value as an int, in whatever :attr:`units` it has."""
        if self.py_value is None:
            return int(self.c_value)
        return int(self.py_value)

    def __hash__(Quantity self):
        cdef tuple dims = dims_key(self.udata.dimensions)
        if self.py_value is None:
            return hash((self.c_value * self.udata.scale, dims))
        return hash((self.py_value * self.udata.scale, dims))

    def __repr__(Quantity self):
        return "Quantity(%r, %r)" % (q_value(self), self.units)

    def __iter__(Quantity self):
        if self.py_value is None:
            raise TypeError("scalar quantity is not iterable")

        return _iterate(self)

    def __getitem__(Quantity self, idx):
        if self.py_value is None:
            raise TypeError("scalar quantity does not support indexing")
        return new_quantity(self.udata, self.py_value[idx])

    def __len__(Quantity self):
        if self.py_value is None:
            raise TypeError("scalar quantity does not support len")
        return len(self.py_value)

    @staticmethod
    def multiplier(fcn):
        """Lift a product-like function of two bare values to quantities.

        The wrapped function is called with the two bare values and the
        result is given the product of their units::

            >>> import numpy as np
            >>> from cyquant import si, Quantity
            >>> qdot = Quantity.multiplier(np.dot)
            >>> a = si.meters.promote(np.array([1, 2, 3]))
            >>> b = si.millimeters.promote(np.array([1000, 2000, 3000]))
            >>> float(qdot(a, b).get_as(si.meters ** 2))
            14.0
        """
        def wrapper(Quantity lhs not None, Quantity rhs not None):
            cdef c.UData udata
            c.check(c.mul_udata(udata, lhs.udata, rhs.udata))
            return new_quantity(udata, fcn(q_value(lhs), q_value(rhs)))
        return wrapper
