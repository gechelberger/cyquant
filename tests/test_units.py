import pytest

from cyquant import si, SIUnit

def test_create_units():
    x = SIUnit.Unit(m=1)

    assert x.scale == 1
    assert x.m == 1

    x = SIUnit.Unit(0.001, m=1)
    assert x.scale == 0.001
    assert x.m == 1

    with pytest.raises(ValueError):
        x = SIUnit.Unit(0, m=1)

    with pytest.raises(ValueError):
        x = SIUnit.Unit(-1, m=1)

def test_hash_units():
    h1 = hash(si.meters)
    h2 = hash(si.millimeters)
    h3 = hash(SIUnit.Unit(m=1))
    h4 = hash(SIUnit.Unit(kg=1))
    assert h1 != h2
    assert h1 == h3
    assert h1 != h4
    assert h2 != h4

def test_cmp_units():

    assert si.meters == si.meters
    assert si.meters != si.millimeters
    assert si.meters != si.kilonewtons

    assert si.millimeters < si.meters
    assert si.millimeters <= si.meters
    assert si.meters <= si.meters

    assert si.kilometers > si.meters
    assert si.kilometers >= si.meters
    assert si.meters >= si.meters

    assert not si.meters > si.meters
    assert not si.meters < si.meters

    with pytest.raises(ValueError):
        si.meters > si.micrograms

    with pytest.raises(ValueError):
        si.meters >= si.micrograms

    with pytest.raises(ValueError):
        si.meters < si.tonnes

    with pytest.raises(ValueError):
        si.meters <= si.tonnes

    with pytest.raises(TypeError):
        si.millimeters > None

    with pytest.raises(TypeError):
        si.meters < 1


def test_pack_units():
    a, b, c = si.millimeters.pack(1, 2, 3)

    assert a.quantity == 1
    assert a.units == si.millimeters

    assert b.quantity == 2
    assert b.units == si.millimeters

    assert c.quantity == 3
    assert c.units == si.millimeters


def test_unpack_units():
    a, b, c = si.meters.pack(1, 2, 3)

    aa, bb, cc = si.millimeters.unpack(a, b, c)

    assert aa == 1000
    assert bb == 2000
    assert cc == 3000

def test_mul_units():
    moment = si.newtons * si.meters

    assert moment.scale == 1
    assert moment.kg == 1
    assert moment.m == 2
    assert moment.s == -2

    moment = si.millinewtons * si.millimeters

    assert moment.scale == 1e-6
    assert moment.kg == 1
    assert moment.m == 2
    assert moment.s == -2

    with pytest.raises(TypeError):
        moment * None

    with pytest.raises(TypeError):
        None * moment

def test_div_units():
    linear_density = si.kilograms / si.meters

    assert linear_density.scale == 1
    assert linear_density.kg == 1
    assert linear_density.m == -1


def test_pow_units():
    volume = si.millimeters ** 3
    assert volume.scale == 1e-9
    assert volume.dimensions == si.millimeters.dimensions ** 3

def test_approx_units():

    x1 = SIUnit.Unit(1000.0000001)
    x2 = SIUnit.Unit(1000)

    #assert x1 != x2
    assert x1.approx(x2, rtol=1e-9, atol=0)
    assert x2.approx(x1, rtol=1e-9, atol=0)

    assert not x1.approx(x2, rtol=1e-12, atol=0)
    assert not x2.approx(x1, rtol=1e-12, atol=0)

    assert x1.approx(x2, rtol=0, atol=1e-6)
    assert x2.approx(x1, rtol=0, atol=1e-6)

    assert not x1.approx(x2, rtol=0, atol=1e-9)
    assert not x2.approx(x1, rtol=0, atol=1e-9)


def test_invert_units():
    x = ~si.millimeters

    assert x.scale == 1000
    assert x.m == -1


def test_compatible_units():
    assert si.meters.compatible(si.millimeters)
    assert not si.meters.compatible(si.kilograms)

# ---- 2.0 -------------------------------------------------------------------

import copy
import pickle
from fractions import Fraction

import numpy as np

from cyquant import Dimensions, Quantity, dimensions


@pytest.mark.parametrize("scale", [float("nan"), float("inf"), -float("inf"), 0.0, -0.0])
def test_bad_scale_is_refused(scale):
    with pytest.raises(ValueError):
        SIUnit(scale)


def test_create_units_defaults():
    assert SIUnit() == si.unity
    assert SIUnit(2.0, None) == SIUnit.Unit(2.0)
    assert SIUnit(1, Dimensions(m=1)) == si.meters

    with pytest.raises(TypeError):
        SIUnit(1, "m")


def test_unit_exponents_are_exact():
    assert type(si.newtons.s) is int
    assert si.newtons.dimensions.exponents == (1, 1, -2, 0, 0, 0, 0)
    root = si.hertz ** 0.5
    assert root.s == Fraction(-1, 2)
    assert root * root == si.hertz


def test_eq_units_is_exact_and_hashable():
    assert si.kilo * si.meters == si.kilometers
    assert hash(si.kilo * si.meters) == hash(si.kilometers)

    almost = SIUnit.Unit(1000.0000000000001, m=1)
    assert almost != si.kilometers
    assert almost.approx(si.kilometers)
    assert len({si.kilometers, si.kilo * si.meters, almost}) == 2

    assert si.meters != 1
    assert si.meters != None
    assert not si.meters == si.meters.dimensions


def test_reflected_unit_operators():
    q = 2.5 * si.meters
    assert type(q) is Quantity
    assert q.quantity == 2.5
    assert q.units == si.meters

    q = 2.5 / si.seconds
    assert q.quantity == 2.5
    assert q.units == si.hertz

    q = si.meters / 4
    assert q.quantity == 0.25
    assert q.units == si.meters

    with pytest.raises(ZeroDivisionError):
        si.meters / 0

    with pytest.raises(TypeError):
        si.meters / None

    with pytest.raises(TypeError):
        None / si.meters

    with pytest.raises(TypeError):
        si.meters + si.meters


def test_units_wrap_arrays():
    values = np.array([1.0, 2.0, 3.0])

    for q in (values * si.meters, si.meters * values):
        assert type(q) is Quantity
        assert q.units == si.meters
        assert np.all(q.quantity == values)

    q = values / si.seconds
    assert type(q) is Quantity
    assert q.units == si.hertz
    assert np.all(q.quantity == values)

    q = si.meters / values
    assert q.units == si.meters
    assert np.all(q.quantity == 1 / values)


def test_pow_units_fractional():
    area = si.millimeters ** 2
    assert area ** 0.5 == si.millimeters

    assert (si.liters ** (1 / 3)).m == 1
    assert (si.liters ** (1 / 3)).scale == pytest.approx(0.1)

    with pytest.raises(ValueError):
        si.meters ** 0.2

    with pytest.raises(OverflowError):
        si.meters ** 11

    with pytest.raises(OverflowError):
        SIUnit.Unit(1e200, m=1) ** 2

    with pytest.raises(OverflowError):
        SIUnit.Unit(1e200, m=1) * SIUnit.Unit(1e200, m=1)

    with pytest.raises(OverflowError):
        SIUnit.Unit(1e-200, m=1) / SIUnit.Unit(1e200, m=1)

    with pytest.raises(TypeError):
        pow(si.meters, 2, 3)

    # dimensionless units take any power
    assert (si.kilo ** 0.2).scale == pytest.approx(1000 ** 0.2)


def test_none_arguments_raise():
    with pytest.raises(TypeError):
        si.meters.approx(None)
    with pytest.raises(TypeError):
        si.meters.compatible(None)
    with pytest.raises(TypeError):
        si.meters.cmp(None)
    with pytest.raises(TypeError):
        si.meters.is_of(None)
    with pytest.raises(TypeError):
        si.meters.demote(None)
    with pytest.raises(TypeError):
        si.meters.promote(None)


def test_approx_units_mismatch():
    with pytest.raises(ValueError):
        si.meters.approx(si.seconds)


def test_demote_units():
    assert si.millimeters.demote(2 * si.meters) == 2000
    with pytest.raises(ValueError):
        si.millimeters.demote(2 * si.seconds)
    assert list(si.millimeters([1, 2]))[1] == 2 * si.millimeters


def test_repr_units():
    assert repr(si.meters) == "SIUnit(1.0, Dimensions(m=1))"
    assert repr(si.nanometers) == "SIUnit(1e-09, Dimensions(m=1))"
    assert repr(si.unity) == "SIUnit(1.0, Dimensions())"

    for unit in (si.nanometers, si.degrees, si.kilonewtons, si.hertz ** 0.5):
        assert eval(repr(unit)) == unit


def test_str_units():
    assert str(si.meters) == "m"
    assert str(si.newtons) == "kg·m·s^-2"
    assert str(si.millimeters) == "0.001·m"
    assert str(si.kilo) == "1000.0"


def test_copy_and_pickle_units():
    unit = si.kilonewtons / si.millimeters ** 2
    assert copy.copy(unit) is unit
    assert copy.deepcopy(unit) is unit
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        assert pickle.loads(pickle.dumps(unit, protocol)) == unit


def test_si_table():
    assert si.liters.scale == 1e-3
    assert si.milliliters.scale == 1e-6
    assert si.microliters.scale == 1e-9
    assert si.liters.is_of(dimensions.volume_t)
    assert (1 * si.liters).get_as(si.cubic_meters) == 1e-3
    assert (1000 * si.liters) == 1 * si.cubic_meters

    assert si.hecto is si.hecta
    assert si.hectometers is si.hectameters
    assert si.hectometers.scale == 100

    assert si.bar == SIUnit(1e5) * si.pascals
    assert (36 * si.kilometers_per_hour).get_as(si.meters_per_second) == pytest.approx(10)

    assert si.volts.is_of(dimensions.potential_t)
    assert si.ohms.is_of(dimensions.resistance_t)
    assert si.siemens.is_of(dimensions.conductance_t)
    assert si.farads.is_of(dimensions.capacitance_t)
    assert si.henrys.is_of(dimensions.inductance_t)
    assert si.webers.is_of(dimensions.magnetic_flux_t)
    assert si.teslas.is_of(dimensions.magnetic_flux_density_t)
    assert si.newtons.is_of(dimensions.force_t)
    assert si.pascals.is_of(dimensions.pressure_t)
    assert si.joules.is_of(dimensions.energy_t)
    assert si.watts.is_of(dimensions.power_t)
    assert si.coulombs.is_of(dimensions.charge_t)
    assert si.lux.is_of(dimensions.illuminance_t)
    assert si.degrees.is_of(dimensions.angle_t)


def test_si_prefixed_scales_are_exact():
    # every prefixed unit should carry the correctly rounded decimal scale
    for name, value in vars(si).items():
        if not isinstance(value, SIUnit):
            continue
        for prefix, scale in (("nano", 1e-9), ("micro", 1e-6), ("milli", 1e-3), ("kilo", 1e3),
                              ("mega", 1e6), ("giga", 1e9), ("tera", 1e12)):
            base = getattr(si, name[len(prefix):], None)
            if name.startswith(prefix) and len(name) > len(prefix) and isinstance(base, SIUnit):
                assert value.scale == float("%.15g" % (scale * base.scale)), name
