cyquant
=======

Fast dimensional analysis and unit tracking for Python, written in Cython.

```python
>>> from cyquant import si
>>> force = 10 * si.kilonewtons
>>> area = 100 * si.millimeters ** 2
>>> stress = force / area
>>> stress.get_as(si.megapascals)
100.0
>>> stress + 5 * si.seconds
Traceback (most recent call last):
    ...
ValueError: incompatible dimensions

```

* **Small and fast.** A quantity is a value, a scale factor and seven one-byte
  exponents. Arithmetic on float quantities runs in C and costs tens of
  nanoseconds.
* **Exact dimensions.** Exponents are stored as integers (in twelfths), never
  as floats, so `(x ** (1/3)) ** 3` has exactly the dimensions of `x` and
  dimension checks are plain integer comparisons.
* **Any value type.** Floats take the fast path; complex numbers, numpy
  arrays, mpmath numbers and anything else that supports arithmetic ride
  along as Python objects.
* **No registry, no parser, no globals.** Units are ordinary immutable
  values that you multiply together.

## Installation

```
pip install cyquant
```

cyquant has no runtime dependencies. It requires Python 3.10 or newer.
Installing from the source distribution needs a C++ compiler.

## Units and quantities

A `Quantity` is made by multiplying (or dividing) a value by a unit.

```python
>>> from cyquant import si, SIUnit, Quantity
>>> distance = 26.2 * si.kilometers        # the usual way
>>> rate = 3 / si.seconds                  # 3 Hz
>>> Quantity(26.2, si.kilometers) == distance
True

```

Read the number back out by naming the unit you want. `get_as` returns a bare
value and `cvt_to` returns a `Quantity`; both raise `ValueError` if the
dimensions do not match.

```python
>>> distance.get_as(si.meters)
26200.0
>>> distance.cvt_to(si.meters)
Quantity(26200.0, SIUnit(1.0, Dimensions(m=1)))
>>> distance.quantity, distance.units == si.kilometers
(26.2, True)
>>> distance.get_as(si.seconds)
Traceback (most recent call last):
    ...
ValueError: incompatible dimensions

```

A quantity remembers the unit it was built with. Multiplication and division
combine units without converting anything; addition and subtraction express
the result in the finer of the two units.

```python
>>> (1 * si.kilometers + 1 * si.meters).quantity
1001.0
>>> speed = distance / (2 * si.hours)
>>> round(speed.get_as(si.kilometers_per_hour), 6)
13.1

```

### Defining units

`cyquant.si` has the SI base and derived units and the common prefixed forms.
Anything else is one line: a unit is a positive scale factor times existing
units. Prefixes are themselves dimensionless units.

```python
>>> miles = SIUnit(1609.344) * si.meters
>>> psi = SIUnit(6894.757293168) * si.pascals
>>> gigahertz = si.giga * si.hertz
>>> marathon = 26 * miles
>>> marathon.get_as(si.meters)
41842.944
>>> miles
SIUnit(1609.344, Dimensions(m=1))
>>> print(si.kilonewtons)
1000.0·kg·m·s^-2

```

Angles are dimensionless (`si.radians` is `si.unity`), and temperature has no
offset units: kelvin, but no celsius.

### Dimensions

`cyquant.dimensions` names the common dimensions for use with `is_of`.

```python
>>> from cyquant import Dimensions, dimensions
>>> stress.is_of(dimensions.pressure_t)
True
>>> stress.dimensions
Dimensions(kg=1, m=-1, s=-2)
>>> dimensions.energy_t / dimensions.time_t == dimensions.power_t
True

```

Exponents are exact rationals with a denominator of up to 12, and are returned
as an `int` or a `fractions.Fraction`.

```python
>>> noise = 4e-9 * si.volts / si.hertz ** 0.5      # V/√Hz
>>> noise.units.s
Fraction(-5, 2)
>>> (noise ** 2).is_of((si.volts ** 2 / si.hertz).dimensions)
True
>>> edge = (8 * si.liters) ** (1 / 3)
>>> edge.units.m, round(edge.get_as(si.centimeters), 9)
(1, 20.0)

```

Anything that would need rounding is refused rather than approximated, and
the magnitude of an exponent is limited to 127/12 (a little over 10).

```python
>>> si.meters ** 0.2
Traceback (most recent call last):
    ...
ValueError: dimension exponent is not representable (exponents must be multiples of 1/12)
>>> si.meters ** 11
Traceback (most recent call last):
    ...
OverflowError: dimension exponent out of range (the limit is +/-127/12)

```

## Comparison

`==` compares the physical amount, across units. It is exact, like comparing
floats. Quantities of different dimensions are unequal; ordering them raises
`ValueError`.

```python
>>> 1 * si.meters == 1000 * si.millimeters
True
>>> 1 * si.meters == 1 * si.seconds
False
>>> 1 * si.meters < 1 * si.seconds
Traceback (most recent call last):
    ...
ValueError: incompatible dimensions

```

Three methods compare with a tolerance:

```python
>>> a = 1 * si.kilometers
>>> b = 1000001 * si.millimeters

>>> a.q_approx(b, 2 * si.millimeters)      # tolerance as a quantity
True
>>> a.r_approx(b, rtol=1e-9)               # |a - b| <= rtol * max(|a|, |b|)
False
>>> a.a_approx(b, atol=2)                  # a bare number, in the finer unit (mm)
True

```

Scalar quantities are hashable, and equal quantities hash alike whatever their
units. Units compare (`==`, `<` ...) by scale; `unit.approx(other)` is the
tolerant form.

## Values other than floats

The value can be any object that supports the arithmetic you use.

```python
>>> import numpy as np
>>> samples = np.array([1.0, 2.0, 4.0]) * si.millimeters
>>> samples.get_as(si.meters)
array([0.001, 0.002, 0.004])
>>> (samples * (2 * si.newtons)).get_as(si.millijoules)
array([2., 4., 8.])
>>> len(samples), samples[1:].quantity
(3, array([2., 4.]))
>>> samples > 1.5 * si.millimeters
array([False,  True,  True])

>>> impedance = (3 + 4j) * si.ohms
>>> abs(impedance).get_as(si.ohms)
5.0

```

`unit.promote(value)` wraps a value without inspecting it, and `unit.demote(q)`
is the reverse; `unit.pack(*values)` and `unit.unpack(*quantities)` do the
same for several at once.

```python
>>> width, height = si.millimeters.pack(20, 30)
>>> list(si.meters.unpack(width, height))
[0.02, 0.03]

```

`Quantity.multiplier` lifts a product-like function of two bare values, such
as `np.dot` or `np.cross`, to quantities.

## Math

`cyquant.qmath` has unit aware trigonometry (`sin`, `cos`, `tan`, `sin_cos`,
`asin`, `acos`, `atan`, `atan2`), `hypot`, `sqrt` and `cbrt` for scalar
quantities, and the constants `pi`, `eta` and `tau` in radians.

```python
>>> from cyquant import qmath
>>> round(qmath.sin(30 * si.degrees).quantity, 12)
0.5
>>> rise, run = 1 * si.meters, 1000 * si.millimeters
>>> round(qmath.atan2(rise, run).get_as(si.degrees), 9)
45.0
>>> qmath.hypot(3 * si.meters, 4 * si.meters)
Quantity(5.0, SIUnit(1.0, Dimensions(m=1)))
>>> qmath.sqrt(4 * si.meters ** 2)
Quantity(2.0, SIUnit(1.0, Dimensions(m=1)))

```

## Formatting

`show_quantity` renders a scalar quantity normalized to SI, with a prefix or
derived unit symbol where it knows one.

```python
>>> from cyquant.format_quantity import show_quantity
>>> show_quantity(1.25 * si.millimeters)
'1.25 mm'
>>> show_quantity(marathon)
'4.184e+04 m'
>>> show_quantity(stress)
'1.000e+08 Pa'

```

## With attrs

`converter` builds a field converter that normalizes to a unit and rejects
anything with the wrong dimensions.

```python
from attrs import define, field
from cyquant import si, converter, Quantity

@define
class Tank:
    mass: Quantity = field(converter=converter(si.kilograms, promotes=True))
    size: Quantity = field(converter=converter(si.meters ** 3))

    def liters(self):
        return self.size.get_as(si.liters)

a = Tank(mass=10, size=1 * si.meters ** 3)       # promotes: bare 10 is taken as kg
b = Tank(mass=10000 * si.grams, size=1000 * si.liters)
assert a == b

Tank(mass=10, size=10)                 # TypeError: size must be a Quantity
Tank(mass=10, size=10 * si.seconds)    # ValueError: incompatible dimensions
```

## Things to know

* `float(q)` and `int(q)` return the bare value in whatever unit `q` happens
  to have. Use `q.get_as(unit)` when the unit matters, which is nearly always.
* A value with a physical dimension can not be added to a bare number, even
  zero, so `sum(quantities)` needs a start value: `sum(qs, 0 * si.meters)`.
* `==` on quantities and units is exact. Scale factors are floats, so a
  conversion can be off in the last digit (`0.1 + 0.2 != 0.3` applies here
  too); compare with a tolerance when that matters.
* `Quantity`, `SIUnit` and `Dimensions` are immutable, picklable and can not
  be subclassed.

## Upgrading from 1.x

2.0 is a breaking release; see [CHANGELOG.md](CHANGELOG.md) for the full list.
The changes most likely to need attention:

* Dimension exponents are exact. `unit.m` and friends return an `int` or a
  `Fraction` instead of a float, powers that do not land on a multiple of 1/12
  raise `ValueError`, and exponents beyond ±127/12 raise `OverflowError`.
* `SIUnit` and `Dimensions` equality is exact. The global tolerance setters
  (`SetEqRelTol` / `GetEqRelTol`) and `Dimensions.approx` are gone; use
  `SIUnit.approx` where a tolerance is wanted.
* `Quantity.r_approx` is purely relative, like `math.isclose`.
* numpy arrays on the left of `*` and `/` now give one array-valued
  `Quantity` instead of an object array of quantities.

## Development

```
python -m venv venv && . venv/bin/activate
pip install -e ".[dev]"
python setup.py build_ext --inplace     # rebuild after editing .pyx / .pxd
python -m pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the release process.

## License

MIT
