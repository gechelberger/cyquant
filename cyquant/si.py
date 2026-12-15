"""SI units and prefixes.

Prefixes are dimensionless units, so they compose by multiplication::

    >>> from cyquant import si
    >>> si.kilo * si.watts == si.kilowatts
    True

Angles are dimensionless (``radians`` is the same unit as ``unity``) and
temperature has no offset units: there is kelvin, but no celsius.

Unit names are plural.  A unit that is not here is one line away::

    >>> from cyquant import SIUnit
    >>> inches = SIUnit(0.0254) * si.meters
    >>> (100 * inches).get_as(si.meters)
    2.54
"""

import math

from cyquant.quantities import SIUnit

#:
pico = SIUnit.Unit(1e-12)

#:
nano = SIUnit.Unit(1 / 1e9)

#:
micro = SIUnit.Unit(1 / 1e6)

#:
milli = SIUnit.Unit(1 / 1000)

#:
centi = SIUnit.Unit(1 / 100)

#:
deci = SIUnit.Unit(1 / 10)

#:
unity = SIUnit.Unit(1)

#:
deca = SIUnit.Unit(10)

#:
hecto = SIUnit.Unit(100)

#: deprecated spelling of :data:`hecto`
hecta = hecto

#:
kilo = SIUnit.Unit(1000)

#:
mega = SIUnit.Unit(1e6)

#:
giga = SIUnit.Unit(1e9)

#:
tera = SIUnit.Unit(1e12)

#:
meters = SIUnit.Unit(m=1)

#:
kilograms = SIUnit.Unit(kg=1)

#:
seconds = SIUnit.Unit(s=1)

#:
kelvin = SIUnit.Unit(k=1)

#:
amperes = SIUnit.Unit(a=1)

#:
mols = SIUnit.Unit(mol=1)

#:
candelas = SIUnit.Unit(cd=1)

#:
radians = SIUnit.Unit(1)

#:
steradians = SIUnit.Unit(1)

#:
degrees = SIUnit.Unit(math.pi / 180) * radians

#:
hertz = unity / seconds

#:
kilohertz = kilo * hertz

#:
megahertz = mega * hertz

#:
gigahertz = giga * hertz

#:
newtons = kilograms * meters / seconds ** 2

#:
pascals = newtons / meters ** 2

#:
joules = newtons * meters

#:
watts = joules / seconds

#:
coulombs = amperes * seconds

#:
volts = watts / amperes

#:
farads = coulombs / volts

#:
ohms = volts / amperes

#:
siemens = ~ohms

#:
webers = volts * seconds

#:
teslas = webers / meters ** 2

#:
henrys = webers / amperes

#:
lumens = candelas * steradians

#:
lux = lumens / meters ** 2

#:
becquerels = ~seconds

#:
sieverts = grays = joules / kilograms

#:
katals = mols / seconds

#:
nanometers = nano * meters

#:
micrometers = micro * meters

#:
millimeters = milli * meters

#:
centimeters = centi * meters

#:
decimeters = deci * meters

#:
decameters = deca * meters

#:
hectometers = hecto * meters

#: deprecated spelling of :data:`hectometers`
hectameters = hectometers

#:
kilometers = kilo * meters

#:
square_meters = meters ** 2

#:
square_millimeters = millimeters ** 2

#:
cubic_meters = meters ** 3

# Literal scales: 0.1 ** 3 and its multiples are not exactly 1e-3, 1e-6 and
# 1e-9 in floating point.

#:
liters = SIUnit.Unit(1e-3, m=3)

#:
milliliters = SIUnit.Unit(1e-6, m=3)

#:
microliters = SIUnit.Unit(1e-9, m=3)

#:
grams = kilograms / kilo

#:
milligrams = milli * grams

#:
micrograms = micro * grams

#:
tonnes = SIUnit.Unit(1000) * kilograms

#:
kilotonnes = kilo * tonnes

#:
nanoseconds = nano * seconds

#:
microseconds = micro * seconds

#:
milliseconds = milli * seconds

#:
minutes = SIUnit.Unit(60) * seconds

#:
hours = SIUnit.Unit(60) * minutes

#:
days = SIUnit.Unit(24) * hours

#:
weeks = SIUnit.Unit(7) * days

#: a 365 day year
years = SIUnit.Unit(365) * days

#:
gals = centimeters / seconds ** 2

#: standard gravity
g_0 = SIUnit.Unit(9.80665) * meters / seconds ** 2

#:
micropascals = micro * pascals

#:
millipascals = milli * pascals

#:
kilopascals = kilo * pascals

#:
megapascals = mega * pascals

#:
gigapascals = giga * pascals

#:
bar = SIUnit.Unit(1e5) * pascals

#:
millijoules = milli * joules

#:
kilojoules = kilo * joules

#:
megajoules = mega * joules

#:
gigajoules = giga * joules

#:
terajoules = tera * joules

#:
milliwatts = milli * watts

#:
kilowatts = kilo * watts

#:
megawatts = mega * watts

#:
gigawatts = giga * watts

#:
terawatts = tera * watts

#:
microvolts = micro * volts

#:
millivolts = milli * volts

#:
kilovolts = kilo * volts

#:
megavolts = mega * volts

#:
gigavolts = giga * volts

#:
teravolts = tera * volts

#:
micronewtons = micro * newtons

#:
millinewtons = milli * newtons

#:
kilonewtons = kilo * newtons

#:
newton_meters = newtons * meters

#:
kilonewton_meters = kilo * newton_meters

#:
meters_per_second = meters / seconds

#:
kilometers_per_hour = kilometers / hours

#:
meters_per_second_squared = meters / seconds ** 2

#:
milliamperes = milli * amperes

#:
kilohms = kilo * ohms

#:
microfarads = micro * farads

#:
kilograms_per_cubic_meter = kilograms / cubic_meters

#:
cubic_meters_per_second = cubic_meters / seconds

#:
liters_per_minute = liters / minutes

#:
kilograms_per_second = kilograms / seconds

#:
kilograms_per_mol = kilograms / mols

#:
grams_per_mol = grams / mols
