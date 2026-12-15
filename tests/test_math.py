import pytest

import math

from cyquant import si
from cyquant import qmath

def test_sin():
    expected = math.sin(math.pi / 2)

    actual = qmath.sin(math.pi / 2 * si.radians)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    actual = qmath.sin(90 * si.degrees)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    with pytest.raises(TypeError):
        qmath.sin(math.pi / 2)


def test_cos():
    expected = math.cos(math.pi)

    actual = qmath.cos(math.pi * si.radians)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    actual = qmath.cos(180 * si.degrees)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    with pytest.raises(TypeError):
        qmath.cos(math.pi)


def test_tan():
    expected = math.tan(math.pi / 4)

    actual = qmath.tan(math.pi / 4 * si.radians)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    actual = qmath.tan(45 * si.degrees)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    with pytest.raises(TypeError):
        qmath.tan(math.pi / 4)


def test_asin():

    expected = math.asin(1/2)

    y = 1 * si.meters
    h = 2 * si.meters

    actual = qmath.asin(y / h)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    h = 2000 * si.millimeters

    actual = qmath.asin(y / h)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    with pytest.raises(TypeError):
        qmath.asin(2)

    with pytest.raises(ValueError):
        qmath.asin(2 * si.unity)

def test_acos():
    expected = math.acos(1/2)
    x = 1 * si.meters
    h = 2 * si.meters

    actual = qmath.acos(x / h)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    x = 1000 * si.millimeters
    actual = qmath.acos(x / h)
    assert actual.is_of(si.unity.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    with pytest.raises(TypeError):
        qmath.acos(2)

    with pytest.raises(ValueError):
        qmath.acos(2 * si.unity)

def test_atan():
    pass

def test_atan2():

    xval = 2
    yval = -2

    expected = math.atan2(yval, xval)

    x = xval * si.meters
    y = yval * si.meters

    actual = qmath.atan2(y, x)

    assert actual.is_of(si.radians.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    y = y.cvt_to(si.millimeters)

    actual = qmath.atan2(y, x)

    assert actual.is_of(si.radians.dimensions)
    assert pytest.approx(1) == actual.units.scale
    assert pytest.approx(expected) == actual.quantity

    with pytest.raises(TypeError):
        qmath.atan2(5, 3)

    with pytest.raises(ValueError):
        qmath.atan2(0 * si.meters, 0 * si.meters)

    with pytest.raises(ValueError):
        qmath.atan2(1 * si.meters, 1 * si.kilograms)

def test_hypot():
    x = 1 * si.meters
    y = 2 * si.meters

    expected = (1 ** 2 + 2 ** 2) ** 0.5

    h = qmath.hypot(x, y)
    assert h.units == si.meters
    assert pytest.approx(expected) == h.quantity

    y = 2000 * si.millimeters
    h = qmath.hypot(x, y)
    assert h.units == si.millimeters
    assert pytest.approx(1000 * expected) == h.quantity

# ---- 2.0 -------------------------------------------------------------------

from fractions import Fraction


def test_constants():
    assert qmath.pi.get_as(si.degrees) == pytest.approx(180)
    assert qmath.eta.get_as(si.degrees) == pytest.approx(90)
    assert qmath.tau.get_as(si.degrees) == pytest.approx(360)


def test_atan_value():
    actual = qmath.atan(1 * si.meters / (1000 * si.millimeters))
    assert actual.get_as(si.degrees) == pytest.approx(45)

    with pytest.raises(ValueError):
        qmath.atan(1 * si.meters)


def test_sin_cos():
    s, c = qmath.sin_cos(30 * si.degrees)
    assert s.quantity == pytest.approx(0.5)
    assert c.quantity == pytest.approx(math.sqrt(3) / 2)


def test_trig_requires_an_angle():
    for fn in (qmath.sin, qmath.cos, qmath.tan, qmath.sin_cos):
        with pytest.raises(ValueError):
            fn(1 * si.meters)


@pytest.mark.parametrize("fn", [
    qmath.sin, qmath.cos, qmath.tan, qmath.sin_cos,
    qmath.asin, qmath.acos, qmath.atan, qmath.sqrt, qmath.cbrt,
])
def test_none_is_a_type_error(fn):
    with pytest.raises(TypeError):
        fn(None)


def test_binary_none_is_a_type_error():
    x = 1 * si.meters
    for fn in (qmath.atan2, qmath.hypot):
        with pytest.raises(TypeError):
            fn(None, x)
        with pytest.raises(TypeError):
            fn(x, None)


def test_hypot_mismatch():
    with pytest.raises(ValueError):
        qmath.hypot(1 * si.meters, 1 * si.seconds)


def test_sqrt():
    side = qmath.sqrt(4 * si.meters ** 2)
    assert side == 2 * si.meters

    root = qmath.sqrt(4 * si.hertz)
    assert root.quantity == 2
    assert root.units.s == Fraction(-1, 2)

    with pytest.raises(ValueError):
        qmath.sqrt(1 * si.meters ** (1 / 12))


def test_cbrt():
    edge = qmath.cbrt(27 * si.liters)
    assert edge.get_as(si.decimeters) == pytest.approx(3)
    assert edge.units.m == 1

    edge = qmath.cbrt(-8 * si.meters ** 3)
    assert edge.quantity == pytest.approx(-2)
    assert edge.units == si.meters

    assert qmath.cbrt(1 * si.meters).units.m == Fraction(1, 3)

    with pytest.raises(ValueError):
        qmath.cbrt(1 * si.meters ** (1 / 12))
