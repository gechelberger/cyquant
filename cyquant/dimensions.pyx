# cython: language_level=3, embedsignature=True
"""Exact dimension vectors over the seven SI base quantities.

The module also provides named dimensions (``distance_t``, ``force_t``,
``pressure_t`` ...) for use with :meth:`cyquant.Quantity.is_of`.  Several
names can share one dimension (``energy_t`` and ``torque_t``, ``angle_t`` and
``ratio_t``); they are interchangeable.
"""

cimport cython

from fractions import Fraction
from numbers import Rational

from libc.math cimport fabs, round as c_round
from libc.stdint cimport int8_t

cimport cyquant.ctypes as c

cdef tuple SYMBOLS = ("kg", "m", "s", "K", "A", "mol", "cd")
cdef tuple KEYWORDS = ("kg", "m", "s", "k", "a", "mol", "cd")


cdef object exponent_to_py(int8_t twelfths):
    """An int for whole exponents, otherwise a reduced Fraction."""
    cdef int value = twelfths
    if value % c.DENOM == 0:
        return value // c.DENOM
    return Fraction(value, c.DENOM)


cdef int exponent_from_py(object value) except? -128:
    """Convert a python number to a count of twelfths, refusing to round."""
    cdef double scaled, nearest
    cdef object count

    if isinstance(value, Rational):
        count = value.numerator * c.DENOM
        if count % value.denominator != 0:
            raise ValueError(
                "dimension exponent %s is not a multiple of 1/12" % (value,)
            )
        count = count // value.denominator
    else:
        scaled = (<double>value) * c.DENOM
        nearest = c_round(scaled)
        if not (fabs(scaled - nearest) <= c.snap_tol()):
            raise ValueError(
                "dimension exponent %r is not a multiple of 1/12" % (value,)
            )
        count = int(nearest)

    if count > c.EXP_MAX or count < -c.EXP_MAX:
        raise OverflowError(
            "dimension exponent %s is out of range (the limit is +/-127/12)" % (value,)
        )
    return <int>count


cdef str format_exponent(int8_t twelfths):
    cdef object value = exponent_to_py(twelfths)
    if type(value) is int:
        return str(value)
    return "%d/%d" % (value.numerator, value.denominator)


cdef str format_ddata(const c.DData& data):
    cdef list parts = []
    cdef int i
    for i in range(c.N_BASE):
        if data.exponents[i] == 0:
            continue
        if data.exponents[i] == c.DENOM:
            parts.append(SYMBOLS[i])
        else:
            parts.append("%s^%s" % (SYMBOLS[i], format_exponent(data.exponents[i])))
    if not parts:
        return "1"
    return "·".join(parts)


@cython.final
cdef class Dimensions:
    """The dimension of a quantity: one exponent per SI base quantity.

    Exponents may be given as ints, :class:`fractions.Fraction` or floats::

        >>> Dimensions(kg=1, m=1, s=-2)
        Dimensions(kg=1, m=1, s=-2)
        >>> Dimensions(s=-0.5)
        Dimensions(s=-1/2)

    They are stored exactly, as a count of twelfths, so halves, thirds,
    quarters and sixths (and their multiples) are representable and anything
    else is refused with :class:`ValueError` rather than rounded.  A float is
    accepted when it is within floating point error of a multiple of 1/12.
    The magnitude of an exponent is limited to 127/12 (a little over 10);
    going past it raises :class:`OverflowError`.

    Instances are immutable and hashable.  ``*`` and ``/`` combine
    dimensions, and ``**`` raises one to a real power.
    """

    @property
    def kg(self):
        """Mass exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[0])

    @property
    def m(self):
        """Length exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[1])

    @property
    def s(self):
        """Time exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[2])

    @property
    def k(self):
        """Temperature exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[3])

    @property
    def a(self):
        """Electric current exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[4])

    @property
    def mol(self):
        """Amount of substance exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[5])

    @property
    def cd(self):
        """Luminous intensity exponent, an int or a Fraction."""
        return exponent_to_py(self.data.exponents[6])

    @property
    def exponents(self):
        """All seven exponents as a tuple ``(kg, m, s, k, a, mol, cd)``."""
        cdef int i
        return tuple([exponent_to_py(self.data.exponents[i]) for i in range(c.N_BASE)])

    @property
    def dimensionless(self):
        """True if every exponent is zero."""
        return c.is_dimensionless(self.data)

    def __init__(Dimensions self, kg=0, m=0, s=0, k=0, a=0, mol=0, cd=0):
        self.data.exponents[0] = exponent_from_py(kg)
        self.data.exponents[1] = exponent_from_py(m)
        self.data.exponents[2] = exponent_from_py(s)
        self.data.exponents[3] = exponent_from_py(k)
        self.data.exponents[4] = exponent_from_py(a)
        self.data.exponents[5] = exponent_from_py(mol)
        self.data.exponents[6] = exponent_from_py(cd)

    def __mul__(Dimensions self, other):
        if type(other) is not Dimensions:
            return NotImplemented
        cdef Dimensions ret = Dimensions.__new__(Dimensions)
        c.check(c.mul_ddata(ret.data, self.data, (<Dimensions>other).data))
        return ret

    def __truediv__(Dimensions self, other):
        if type(other) is not Dimensions:
            return NotImplemented
        cdef Dimensions ret = Dimensions.__new__(Dimensions)
        c.check(c.div_ddata(ret.data, self.data, (<Dimensions>other).data))
        return ret

    def __invert__(Dimensions self):
        cdef Dimensions ret = Dimensions.__new__(Dimensions)
        c.check(c.inv_ddata(ret.data, self.data))
        return ret

    def __pow__(Dimensions self, power, modulo):
        if modulo is not None:
            return NotImplemented
        return self.exp(power)

    cpdef Dimensions exp(Dimensions self, double power):
        """Raise to a real power; the same as ``self ** power``.

        Raises :class:`ValueError` if a resulting exponent is not a multiple
        of 1/12 and :class:`OverflowError` if one leaves the range.
        """
        cdef Dimensions ret = Dimensions.__new__(Dimensions)
        c.check(c.pow_ddata(ret.data, self.data, power))
        return ret

    def __eq__(Dimensions self, other):
        if type(other) is not Dimensions:
            return NotImplemented
        return c.eq_ddata(self.data, (<Dimensions>other).data)

    def __ne__(Dimensions self, other):
        if type(other) is not Dimensions:
            return NotImplemented
        return not c.eq_ddata(self.data, (<Dimensions>other).data)

    def __hash__(Dimensions self):
        cdef int i
        return hash(tuple([self.data.exponents[i] for i in range(c.N_BASE)]))

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return (Dimensions, self.exponents)

    def __str__(Dimensions self):
        return format_ddata(self.data)

    def __repr__(Dimensions self):
        cdef list parts = []
        cdef int i
        for i in range(c.N_BASE):
            if self.data.exponents[i] != 0:
                parts.append(
                    "%s=%s" % (KEYWORDS[i], format_exponent(self.data.exponents[i]))
                )
        return "Dimensions(%s)" % ", ".join(parts)


#:
dimensionless_t = Dimensions()

#:
angle_t = Dimensions()

#:
solid_angle_t = Dimensions()

#:
strain_t = Dimensions()

#:
ratio_t = Dimensions()

#:
mass_t = Dimensions(kg=1)

#:
distance_t = Dimensions(m=1)

#:
length_t = distance_t

#:
time_t = Dimensions(s=1)

#:
temperature_t = Dimensions(k=1)

#:
current_t = Dimensions(a=1)

#:
amount_t = Dimensions(mol=1)

#:
luminosity_t = Dimensions(cd=1)

#:
frequency_t = Dimensions(s=-1)

#:
speed_t = distance_t / time_t

#:
velocity_t = speed_t

#:
acceleration_t = speed_t / time_t

#:
jerk_t = acceleration_t / time_t

#:
jounce_t = jerk_t / time_t

#:
area_t = distance_t ** 2

#:
volume_t = distance_t ** 3

#:
density_t = mass_t / volume_t

#:
volumetric_flow_t = volume_t / time_t

#:
mass_flow_t = mass_t / time_t

#:
force_t = mass_t * acceleration_t

#:
moment_t = force_t * distance_t

#:
torque_t = moment_t

#:
impulse_t = force_t * time_t

#:
momentum_t = impulse_t

#:
stress_t = force_t / area_t

#:
pressure_t = stress_t

#:
hydrostatic_pressure_t = density_t * acceleration_t * distance_t

#:
stiffness_t = force_t / distance_t

#:
surface_tension_t = stiffness_t

#:
energy_t = force_t * distance_t

#:
work_t = energy_t

#:
heat_t = energy_t

#:
power_t = energy_t / time_t

#:
charge_t = current_t * time_t

#:
potential_t = power_t / current_t

#:
capacitance_t = charge_t / potential_t

#:
resistance_t = potential_t / current_t

#:
impedance_t = resistance_t

#:
reactance_t = resistance_t

#:
conductance_t = current_t / potential_t

#:
magnetic_flux_t = potential_t * time_t

#:
magnetic_flux_density_t = magnetic_flux_t / area_t

#:
inductance_t = impedance_t * time_t

#:
luminous_flux_t = luminosity_t * solid_angle_t

#:
illuminance_t = luminous_flux_t / area_t

#:
molarity_t = amount_t / volume_t

#:
molality_t = amount_t / mass_t

#:
molar_mass_t = mass_t / amount_t

#:
entropy_t = energy_t / temperature_t

#:
heat_capacity_t = entropy_t

#:
specific_entropy_t = entropy_t / mass_t

#:
specific_heat_capacity_t = specific_entropy_t

#:
temperature_gradient_t = temperature_t / distance_t
