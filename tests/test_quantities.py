import pytest
import copy

import numpy as np

from mpmath import mp

from cyquant import si, Quantity, SIUnit, dimensions

def test_create_c_quantity():
    q1 = Quantity(1, SIUnit.Unit(1, m=1))

    assert q1.quantity == 1
    units = q1.units
    assert units.scale == 1
    dimensions = units.dimensions
    assert dimensions.m == 1
    assert dimensions.kg == 0
    assert dimensions.s == 0
    assert dimensions.k == 0
    assert dimensions.a == 0
    assert dimensions.mol == 0
    assert dimensions.cd == 0

def test_create_py_quantity():
    q1 = si.meters.promote(np.array([1, 2]))

    assert q1.q[0] == 1
    assert q1.q[1] == 2
    assert q1.units == si.meters

def test_creat_mul_quantity():
    x = 10 * si.meters
    assert x.quantity == pytest.approx(10)
    assert x.units == si.meters

    x = si.meters * 10
    assert x.quantity == pytest.approx(10)
    assert x.units == si.meters

def test_create_div_quantity():
    x = 1000 / si.meters
    assert x.quantity == pytest.approx(1000)
    assert x.units == ~si.meters

    x = si.meters / 1000
    assert x.quantity == pytest.approx(1/1000)
    assert x.units == si.meters

def test_copy_c_quantity():
    in_m = 1000 * si.meters

    copied = copy.copy(in_m)
    assert copied.quantity == 1000
    assert copied.units == si.meters
    assert copied is in_m

    copied = copy.deepcopy(in_m)
    assert copied.quantity == 1000
    assert copied.units == si.meters
    assert copied is in_m

def test_copy_py_quantity():
    value = np.array([1, 2])
    in_m = si.meters.promote(value)

    copied = copy.copy(in_m)
    assert np.all(copied.quantity == value)
    assert copied.units == si.meters
    assert copied is not in_m
    assert copied.quantity is not value

    copied = copy.deepcopy(in_m)
    assert np.all(copied.quantity == value)
    assert copied.units == si.meters
    assert copied is not in_m
    assert copied.quantity is not value


def test_extract_c_quantity():
    in_m = 1000 * si.meters

    assert in_m.get_as(si.kilometers) == 1
    assert in_m.get_as(si.millimeters) == 1000000

    with pytest.raises(ValueError):
        in_m.get_as(si.volts)

    with pytest.raises(TypeError):
        in_m.get_as(in_m)

def test_extract_py_quantity():
    value = np.array([1000, 2000, 3000])
    in_m = si.meters.promote(value)

    assert np.all(in_m.get_as(si.kilometers) == value / 1000)
    assert np.all(in_m.get_as(si.millimeters) == value * 1000)

    with pytest.raises(ValueError):
        in_m.get_as(si.volts)

    with pytest.raises(TypeError):
        in_m.get_as(None)

def test_extract_rounded_c_quantity():
    in_m = 1125 * si.meters

    assert in_m.round_as(si.kilometers) == 1
    assert in_m.round_as(si.kilometers, 0) == round(1.125, 0)
    assert in_m.round_as(si.kilometers, 1) == round(1.125, 1)
    assert in_m.round_as(si.kilometers, 2) == round(1.125, 2)
    assert in_m.round_as(si.kilometers, 3) == round(1.125, 3)
    assert in_m.round_as(si.kilometers, 4) == round(1.125, 4)

    with pytest.raises(ValueError):
        in_m.round_as(si.grams)

def test_extract_rounded_py_quantity():
    in_m = mp.mpf(1025) * si.meters

    assert in_m.round_as(si.kilometers) == 1

def test_cvt_c_quantity():
    in_m = 1000 * si.meters

    in_mm = in_m.cvt_to(si.millimeters)
    assert in_mm.quantity == 1000000

    in_km = in_m.cvt_to(si.kilometers)
    assert in_km.quantity == 1

    in_m = 1.123456789 * si.meters

    assert in_m.round_to(si.millimeters) == 1123 * si.millimeters
    assert in_m.round_to(si.millimeters, 0) == 1123 * si.millimeters
    assert in_m.round_to(si.millimeters, 1) == 1123.5 * si.millimeters
    assert in_m.round_to(si.millimeters, 2) == 1123.46 * si.millimeters
    assert in_m.round_to(si.millimeters, 3) == 1123.457 * si.millimeters

    with pytest.raises(ValueError):
        in_m.cvt_to(si.volts)

    with pytest.raises(TypeError):
        in_m.cvt_to(1)

def test_cvt_py_quantity():
    in_m = si.meters.promote(np.array([1, 2, 3]))

    in_mm = in_m.cvt_to(si.millimeters)
    assert np.all(in_mm.quantity == np.array([1000, 2000, 3000]))
    assert in_mm.units == si.millimeters

    in_km = in_m.cvt_to(si.kilometers)
    assert np.all(in_km.quantity == np.array([0.001, 0.002, 0.003]))
    assert in_km.units == si.kilometers

    with pytest.raises(ValueError):
        in_m.cvt_to(si.volts)

    with pytest.raises(TypeError):
        in_m.cvt_to(1)

def test_round_c_quantity():
    in_m = 1001 * si.meters

    in_mm = in_m.round_to(si.millimeters)
    assert in_mm.quantity == 1001000

    in_km = in_m.round_to(si.kilometers)
    assert in_km.quantity == 1

    with pytest.raises(ValueError):
        in_m.round_to(si.milligrams)

    with pytest.raises(TypeError):
        in_m.round_to(1000)

def test_round_py_quantity():
    in_m = mp.mpf(1001) * si.meters

    in_mm = in_m.round_to(si.millimeters)
    assert in_mm.quantity == mp.mpf(1001000)
    assert in_mm.units == si.millimeters

    in_km = in_m.round_to(si.kilometers)
    assert in_km.quantity == mp.mpf(1)

    with pytest.raises(ValueError):
        in_m.round_to(si.grams)

    with pytest.raises(TypeError):
        in_m.round_to(1000)


def test_r_approx_quantity():
    in_gpa = 210 * si.gigapascals
    in_kpa = 210000002 * si.kilopascals
    in_pa = 210000000002 * si.pascals

    assert in_gpa.r_approx(in_pa)
    assert in_pa.r_approx(in_gpa)

    assert not in_gpa.r_approx(in_kpa)
    assert not in_kpa.r_approx(in_gpa)

    assert in_gpa.r_approx(in_kpa, 1e-8)
    assert in_kpa.r_approx(in_gpa, 1e-8)

def test_r_approx_py_quantity():

    in_gpa = 210j * si.gigapascals
    in_kpa = 210000002j * si.kilopascals
    in_pa = 210000000002j * si.pascals

    assert in_gpa.r_approx(in_pa)
    assert in_pa.r_approx(in_gpa)

    assert not in_gpa.r_approx(in_kpa)
    assert not in_kpa.r_approx(in_gpa)

    assert in_gpa.r_approx(in_kpa, 1e-8)
    assert in_kpa.r_approx(in_gpa, 1e-8)

def test_a_approx_quantity():
    in_gpa = 210 * si.gigapascals
    in_kpa = 210000001 * si.kilopascals
    in_pa  = 210000000001 * si.pascals

    assert in_gpa.a_approx(in_pa, atol=1)
    assert in_pa.a_approx(in_gpa, atol=1)

    assert not in_gpa.a_approx(in_pa)
    assert not in_pa.a_approx(in_gpa)

    other = 210 * si.gigawatts

    with pytest.raises(ValueError):
        other.a_approx(in_gpa)

    with pytest.raises(ValueError):
        in_gpa.a_approx(other)

def test_a_approx_py_quantity():

    in_gpa = 210j * si.gigapascals
    in_kpa = 210000001j * si.kilopascals
    in_pa  = 210000000001j * si.pascals

    assert in_gpa.a_approx(in_pa, atol=1)
    assert in_pa.a_approx(in_gpa, atol=1)

    assert not in_gpa.a_approx(in_pa)
    assert not in_pa.a_approx(in_gpa)

    other = 210j * si.gigawatts

    with pytest.raises(ValueError):
        other.a_approx(in_gpa)

    with pytest.raises(ValueError):
        in_gpa.a_approx(other)

def test_q_approx_quantity():
    in_mm = 1000001 * si.millimeters
    in_km = 1 * si.kilometers

    assert in_mm.q_approx(in_km, 2 * si.millimeters)
    assert in_km.q_approx(in_mm, 2 * si.millimeters)

    assert not in_mm.q_approx(in_km, 1 * si.micrometers)
    assert not in_km.q_approx(in_mm, 1 * si.micrometers)

    with pytest.raises(ValueError):
        in_km.q_approx(in_mm, 1 * si.millivolts)

    with pytest.raises(ValueError):
        in_km.q_approx(1000 * si.volts, 1 * si.millimeters)

def test_q_approx_py_quantity():
    x = si.millimeters.promote(1001 + 1001j)
    y = si.meters.promote(1 + 1j)

    assert x.q_approx(y, qtol=2*si.millimeters)
    assert x.q_approx(y, qtol=si.millimeters.promote(1 + 1j))


def test_is_of_quantity():
    in_m = 1 * si.meters
    in_mm = 1000 * si.millimeters

    assert in_m.is_of(dimensions.distance_t)
    assert in_mm.is_of(dimensions.distance_t)
    assert not in_m.is_of(dimensions.mass_t)

    in_u = 1000 * si.unity
    with pytest.raises(TypeError):
        assert in_u.is_of(None)

    with pytest.raises(TypeError):
        in_m.is_of(1)

    x = si.meters.promote(np.array([1, 2]))
    assert x.is_of(dimensions.distance_t)

def test_hash_quantity():
    in_m = 1 * si.meters
    in_mm = 1000 * si.millimeters

    m_hash = hash(in_m)
    mm_hash = hash(in_mm)

    assert m_hash == mm_hash

def test_hash_py_quantity():

    in_m =  (1 + 1j) * si.meters
    in_mm = (1000 + 1000j) * si.millimeters

    assert hash(in_m) == hash(in_mm)

def test_eq_quantity():
    q1 = 1 * si.meters
    q2 = 1000 * si.millimeters
    q3 = 2 * si.meters
    q4 = 2000 * si.millimeters
    q5 = 1 * si.kilograms

    assert q1 == q2
    assert q3 == q4

    assert q1 != q3
    assert q2 != q4

    assert q1 != q4
    assert q3 != q2

    assert q1 != q5

def test_eq_py_quantity():
    in_m = 1j * si.meters
    in_mm = 1000j * si.millimeters

    assert in_m == in_mm

    assert in_m != 1 * si.meters

    assert in_m != 1j * si.volts

    assert in_m != None

    assert in_m == in_m

def test_order_quantity():
    q1 = 1 * si.meters
    q2 = 2 * si.meters
    q3 = 2000 * si.millimeters
    q4 = 2 * si.volts

    assert q1 < q2
    assert q1 < q3
    assert not q2 < q3

    assert q1 <= q2
    assert q2 <= q3

    assert q2 > q1
    assert q3 > q1
    assert not q3 > q2

    assert q2 >= q1
    assert q3 >= q2

    with pytest.raises(ValueError):
        q1 < q4

    with pytest.raises(ValueError):
        q1 <= q4

    with pytest.raises(ValueError):
        q1 > q4

    with pytest.raises(ValueError):
        q1 >= q4

    with pytest.raises(TypeError):
        q1 < None

    with pytest.raises(TypeError):
        q1 > None

    with pytest.raises(TypeError):
        q1 >= None

    with pytest.raises(TypeError):
        q1 <= None

    with pytest.raises(TypeError):
        q1 < 1

    with pytest.raises(TypeError):
        q1 > 1

    with pytest.raises(TypeError):
        q1 <= 1

    with pytest.raises(TypeError):
        q1 >= 1

def test_ordered_py_quantity():
    x = si.meters.promote(np.array([1, 2, 3]))
    y = si.millimeters.promote(np.array([1001, 2001, 3001]))
    z = si.millimeters.promote(np.array([1000, 2000, 3000]))

    assert np.all(x == z)
    assert np.all(x <= z)
    assert np.all(x >= z)

    assert np.all(x < y)
    assert np.all(x <= y)

    assert not np.any(x > y)
    assert not np.any(x >= y)


def test_float_quantity():
    q1 = 1 * si.meters
    q2 = 1 * si.volts
    q3 = 1000 * si.millimeters

    assert float(q1) == 1
    assert float(q2) == 1
    assert float(q3) == 1000

def test_float_py_quantity():
    x = si.meters.promote(np.array(10))
    assert float(x) == 10.0

    x = si.millimeters.promote(np.array(10))
    assert float(x) == 10.0

def test_int_quantity():
    q1 = 1 * si.meters
    q2 = 1 * si.volts
    q3 = 1000 * si.millimeters

    assert int(q1) == 1
    assert int(q2) == 1
    assert int(q3) == 1000


def test_int_py_quantity():
    x = si.meters.promote(np.array(10))
    assert int(x) == 10

    x = si.millimeters.promote(np.array(10))
    assert int(x) == 10

def test_truth_quantity():
    q0 = 0 * si.meters
    q1 = 1 * si.meters
    q2 = 1 * si.volts
    q3 = 1000 * si.millimeters

    assert not q0
    assert q1
    assert q2
    assert q3


def test_truth_py_quantity():
    assert bool(1j * si.meters)
    assert not bool(0j * si.meters)
    assert not bool(si.meters.promote([]))
    assert bool(si.meters.promote([0]))

def test_abs_quantity():
    q0 = 0 * si.meters
    q1 = 1 * si.meters
    q2 = -1 * si.meters

    assert q0 == abs(q0)
    assert q1 == abs(q1)
    assert q1 == abs(q2)

def test_abs_py_quantity():
    x = abs(100j * si.meters)
    assert x.quantity == 100
    assert x.units == si.meters

    x = abs(-100j * si.meters)
    assert x.quantity == 100
    assert x.units == si.meters

    x = abs(si.meters.promote(100 + 100j))
    assert x.quantity == pytest.approx(141.4213562373095)
    assert x.units == si.meters

def test_invert_quantity():
    q0 = 0 * si.meters

    q1 = 0.5 * si.meters
    q11 = 2 / si.meters

    q2 = 1 * si.meters
    q22 = 1 / si.meters

    q3 = 2 * si.meters
    q33 = 0.5 / si.meters

    with pytest.raises(ZeroDivisionError):
        q0 = ~q0

    assert q11 == ~q1
    assert q22 == ~q2
    assert q33 == ~q3

def test_invert_py_quantity():
    q0 = 0j * si.meters

    with pytest.raises(ZeroDivisionError):
        ~q0

    x = 2j * si.seconds

    x = ~x

    assert x.quantity == -0.5j
    assert x.units == si.hertz

    x = ~x
    assert x.quantity == 2j
    assert x.units == si.seconds

def test_neg_quantity():
    q0 = 0 * si.meters
    qp = 1 * si.meters
    qn = -1 * si.meters

    assert q0 == -q0
    assert qp == -qn
    assert -qp == qn

def test_neg_py_quantity():
    x = si.meters.promote(np.array([1, 2, 3]))

    x = -x

    assert np.all(x.quantity == np.array([-1, -2, -3]))
    assert x.units == si.meters

def test_pow_quantity():
    in_m = 1 * si.meters

    in_m3 = in_m ** 3
    assert in_m3.quantity == 1
    assert in_m3.units.scale == 1
    assert in_m3.units.m == 3

    in_mm = 1000 * si.millimeters

    in_mm3 = in_mm ** 3
    assert in_mm3.quantity == 1e9
    assert in_mm3.units.scale == 1e-9
    assert in_mm3.units.m == 3

    assert in_m3 == in_mm3

def test_pow_py_quantity():
    x = si.meters.promote(np.array([1, 2, 3]))

    x = x ** 2

    assert np.all(x.quantity == np.array([1, 4, 9]))
    assert x.units == si.meters ** 2

def test_mul_quantity():
    stress = 0.1 * si.gigapascals
    area = 100 * si.millimeters ** 2
    force = stress * area

    assert force.quantity == 10
    assert force.units.scale == 1e3

    assert force.get_as(si.newtons) == 10000

def test_mul_quantity_scalar():
    x = 10 * si.meters

    assert x.quantity == pytest.approx(10)
    assert x.units == si.meters

    y = x * 10
    assert y.quantity == pytest.approx(100)
    assert y.units == si.meters

    y = 10 * x
    assert y.quantity == pytest.approx(100)
    assert y.units == si.meters


def test_mul_quantity_units():
    x = 10 * si.meters
    assert x.quantity == pytest.approx(10)
    assert x.units == si.meters

    x = si.meters * 10
    assert x.quantity == pytest.approx(10)
    assert x.units == si.meters

    y = x * si.meters
    assert y.quantity == pytest.approx(10)
    assert y.units == si.meters ** 2


    y = si.meters * x
    assert y.quantity == pytest.approx(10)
    assert y.units == si.meters ** 2


def test_mul_py_quantity():
    x = 1j * si.meters

    assert x.quantity == 1j
    assert x.units == si.meters

    x = x * 10
    assert x.quantity == 10j
    assert x.units == si.meters

    x = x * x
    assert x.quantity == -100
    assert x.units == si.meters ** 2

def test_div_quantity():
    force = 10 * si.kilonewtons
    area = 100 * si.millimeters ** 2
    stress = force / area

    assert stress.quantity == 0.1
    assert stress.units.scale == 1e9

    assert stress.get_as(si.pascals) == 1e8

    zero_area = 0 * si.millimeters ** 2
    with pytest.raises(ZeroDivisionError):
        force / zero_area

def test_div_quantity_scalar():
    x = 10 * si.meters
    assert x.quantity == pytest.approx(10)
    assert x.units == si.meters

    y = x / 10
    assert y.quantity == 1
    assert y.units == si.meters

    y = 10 / x
    assert y.quantity == 1
    assert y.units == ~si.meters


def test_div_quantity_units():
    x = 10 * si.meters

    y = x / si.meters
    assert y.quantity == pytest.approx(10)
    assert y.units == si.unity

    y = si.meters / x

    assert y.quantity == pytest.approx(1 / 10)
    assert y.units == si.unity

def test_div_py_quantity():
    x = 1j / si.seconds

    assert x.quantity == 1j
    assert x.units == si.hertz

    x = x / (2 * si.hertz)
    assert x.quantity == 0.5j
    assert x.units == si.unity

    with pytest.raises(ZeroDivisionError):
        x / (0 * si.meters)

def test_add_quantity():
    in_m = 1 * si.meters
    in_mm = 1000 * si.millimeters

    out = in_m + in_mm

    assert out.quantity == 2000
    assert out.units.scale == 0.001
    assert out.units.dimensions == in_m.units.dimensions

    out = in_mm + in_m

    assert out.quantity == 2000
    assert out.units.scale == 0.001
    assert out.units.dimensions == in_m.units.dimensions


    with pytest.raises(ValueError):
        in_m + 10 * si.kilograms

    with pytest.raises(ValueError):
        10 * si.kilograms + in_mm

    with pytest.raises(TypeError):
        in_m + None

    with pytest.raises(TypeError):
        None + in_m

    with pytest.raises(TypeError):
        in_m + 1

    with pytest.raises(TypeError):
        1 + in_mm

def test_add_py_quantity():
    in_m = 1j * si.meters
    in_mm = 1000j * si.millimeters

    out = in_m + in_mm
    assert out.quantity == 2000j
    assert out.units == si.millimeters

    out = in_mm + in_m
    assert out.quantity == 2000j
    assert out.units == si.millimeters

    with pytest.raises(ValueError):
        in_m + 10 * si.kilograms

    with pytest.raises(TypeError):
        in_m + None


def test_sub_quantity():
    in_m = 1 * si.meters
    in_mm = 1000 * si.millimeters

    out = in_m - in_mm

    assert out.quantity == 0
    assert out.units.scale == 0.001
    assert out.units.dimensions == in_m.units.dimensions

    out = in_mm - in_m

    assert out.quantity == 0
    assert out.units.scale == 0.001
    assert out.units.dimensions == in_m.units.dimensions

    with pytest.raises(ValueError):
        in_m + 10 * si.kilograms

    with pytest.raises(ValueError):
        10 * si.kilograms + in_mm

    with pytest.raises(TypeError):
        in_m + None

    with pytest.raises(TypeError):
        None + in_m

    with pytest.raises(TypeError):
        in_m + 1

    with pytest.raises(TypeError):
        1 + in_mm

def test_sub_py_quantity():

    in_m = si.meters.promote(1 + 1j)
    in_mm = si.millimeters.promote(1000 + 1000j)

    out = in_m - in_mm
    assert out.quantity == 0
    assert out.units == si.millimeters

    out = in_mm - in_m
    assert out.quantity == 0
    assert out.units == si.millimeters

    out = in_m - 1 * si.meters
    assert out.quantity.real == 0
    assert out.quantity.imag == 1

    with pytest.raises(ValueError):
        in_m - si.volts.promote(1 + 1j)

def test_q_multiplier():

    qdot = Quantity.multiplier(np.dot)

    a = si.meters.promote(np.array([1, 2, 3]))
    b = si.millimeters.promote(np.array([1000, 2000, 3000]))

    c = qdot(a, b)

    assert c.get_as(si.meters ** 2) == pytest.approx(1 + 4 + 9)


# ---- 2.0 -------------------------------------------------------------------

import pickle
from fractions import Fraction

from cyquant import Dimensions


def test_create_quantity_rejects_none():
    with pytest.raises(TypeError):
        Quantity(None, si.meters)

    with pytest.raises(TypeError):
        Quantity(1, None)

    with pytest.raises(TypeError):
        si.meters.promote(None)


def test_quantity_dimensions_property():
    assert (1 * si.newtons).dimensions == dimensions.force_t
    assert (1 * si.kilonewtons).dimensions == dimensions.force_t


def test_huge_int_quantity():
    q = 10 ** 400 * si.meters
    assert q.quantity == 10 ** 400
    assert (q / 10 ** 399).quantity == 10


def test_reflected_quantity_operators():
    x = 10 * si.meters

    y = 2.5 * x
    assert y.quantity == 25
    assert y.units == si.meters

    y = 5 / x
    assert y.quantity == 0.5
    assert y.units == ~si.meters

    y = si.seconds * x
    assert y.quantity == 10
    assert y.units == si.meters * si.seconds

    y = si.seconds / x
    assert y.quantity == pytest.approx(0.1)
    assert y.units == si.seconds / si.meters

    with pytest.raises(ZeroDivisionError):
        1 / (0 * si.meters)

    with pytest.raises(ZeroDivisionError):
        x / 0

    with pytest.raises(TypeError):
        x * None

    with pytest.raises(TypeError):
        None * x

    with pytest.raises(TypeError):
        x / None

    with pytest.raises(TypeError):
        None / x

    with pytest.raises(TypeError):
        x * "a"

    with pytest.raises(TypeError):
        x - 1

    with pytest.raises(TypeError):
        1 - x

    with pytest.raises(TypeError):
        x + si.meters


def test_array_times_quantity_defers_to_quantity():
    values = np.array([1.0, 2.0, 3.0])
    x = 2 * si.meters

    for y in (values * x, x * values):
        assert type(y) is Quantity
        assert y.units == si.meters
        assert np.all(y.quantity == values * 2)

    y = values / x
    assert type(y) is Quantity
    assert y.units == ~si.meters
    assert np.all(y.quantity == values / 2)

    y = x / values
    assert type(y) is Quantity
    assert np.all(y.quantity == 2 / values)

    a = si.meters.promote(values)
    y = a * a
    assert y.units == si.meters ** 2
    assert np.all(y.quantity == values ** 2)

    y = a + (1 * si.kilometers)
    assert y.units == si.meters
    assert np.all(y.quantity == values + 1000)


def test_ne_py_quantity():
    x = si.meters.promote(np.array([1, 2, 3]))
    y = si.millimeters.promote(np.array([1000, 2000, 3001]))

    assert list(x != y) == [False, False, True]
    assert list(x == y) == [True, True, False]

    # across dimensions quantities are just unequal
    z = si.seconds.promote(np.array([1, 2, 3]))
    assert (x == z) is False
    assert (x != z) is True

    assert (1 * si.meters != 1 * si.seconds) is True
    assert (1 * si.meters == 1) is False
    assert (1 * si.meters != 1) is True
    assert (1 * si.unity == 1) is False


def test_cvt_between_small_units():
    # regression: 1.x compared unit scales with an absolute tolerance of 1e-9
    # and returned such quantities unconverted
    picometers = SIUnit.Unit(1e-12, m=1)
    q = (1 * si.nanometers).cvt_to(picometers)
    assert q.units == picometers
    assert q.quantity == pytest.approx(1000)

    q = 1 * si.meters
    assert q.cvt_to(si.meters) is q


def test_r_approx_is_unit_independent():
    # regression: 1.x applied a floor of one unit to the magnitude, so the
    # answer depended on the units of the operands
    a = 0.5 * si.nanometers
    b = 1.0 * si.nanometers
    assert not a.r_approx(b)
    assert not a.cvt_to(si.meters).r_approx(b.cvt_to(si.meters))
    assert not a.cvt_to(si.meters).r_approx(b)

    assert (1 * si.meters).r_approx((1 + 1e-10) * si.meters)
    assert not (1 * si.meters).r_approx((1 + 1e-8) * si.meters)
    assert (1 * si.meters).r_approx(1.1 * si.meters, rtol=0.1)

    zero = 0 * si.meters
    assert zero.r_approx(zero)
    assert not zero.r_approx(1e-300 * si.meters)

    with pytest.raises(ValueError):
        a.r_approx(1 * si.seconds)

    with pytest.raises(TypeError):
        a.r_approx(None)

    with pytest.raises(TypeError):
        a.r_approx(1)


def test_approx_array_quantity():
    x = si.meters.promote(np.array([1.0, 2.0, 3.0]))
    y = si.millimeters.promote(np.array([1000.0, 2000.0, 3001.0]))

    assert list(x.r_approx(y)) == [True, True, False]
    assert list(x.r_approx(y, rtol=1e-3)) == [True, True, True]
    assert list(x.a_approx(y, atol=0.5)) == [True, True, False]
    assert list(x.q_approx(y, 2 * si.millimeters)) == [True, True, True]
    assert list(x.q_approx(y, 0.5 * si.millimeters)) == [True, True, False]


def test_approx_none_arguments_raise():
    x = 1 * si.meters
    with pytest.raises(TypeError):
        x.a_approx(None)
    with pytest.raises(TypeError):
        x.q_approx(None, x)
    with pytest.raises(TypeError):
        x.q_approx(x, None)
    with pytest.raises(TypeError):
        x.compatible(None)
    with pytest.raises(TypeError):
        x.equiv(None)
    assert x.compatible(2 * si.kilometers)
    assert not x.compatible(2 * si.seconds)
    assert x.equiv(1000 * si.millimeters)


def test_pow_fractional_quantity():
    area = 4 * si.meters ** 2

    side = area ** 0.5
    assert side.quantity == 2
    assert side.units == si.meters

    side = (4e6 * si.millimeters ** 2) ** 0.5
    assert side == 2 * si.meters
    assert side.units == si.millimeters

    volume = 8 * si.meters ** 3
    for power in (1 / 3, Fraction(1, 3)):
        edge = volume ** power
        assert edge.quantity == pytest.approx(2)
        assert edge.units == si.meters

    asd = (4 * si.volts ** 2 / si.hertz) ** 0.5
    assert asd.units.s == Fraction(-5, 2)
    assert (asd * asd).is_of((si.volts ** 2 / si.hertz).dimensions)

    with pytest.raises(ValueError):
        area ** 0.2

    with pytest.raises(ValueError):
        (1 * si.meters) ** 0.3333

    with pytest.raises(OverflowError):
        (1 * si.meters) ** 11

    with pytest.raises(TypeError):
        area ** None

    with pytest.raises(TypeError):
        area ** "2"

    with pytest.raises(TypeError):
        2 ** area

    with pytest.raises(TypeError):
        pow(area, 2, 3)

    # dimensionless quantities take any power
    ratio = 32 * si.unity
    assert (ratio ** 0.2).quantity == pytest.approx(2)


def test_pow_quantity_follows_python_semantics():
    with pytest.raises(ZeroDivisionError):
        (0 * si.meters) ** -1

    x = (-4 * si.meters ** 2) ** 0.5
    assert x.units == si.meters
    assert x.quantity == pytest.approx(2j)

    x = (-2 * si.meters) ** 3
    assert x.quantity == -8

    x = (-2 * si.meters) ** -2
    assert x.quantity == 0.25

    # integer payloads keep their type under integer powers
    x = si.meters.promote(np.array([1, 2, 3])) ** 2
    assert x.quantity.dtype.kind == "i"


def test_pos_quantity():
    x = 1 * si.meters
    assert +x == x


def test_invert_normalizes_value():
    x = ~si.seconds.promote(mp.mpf(2))
    assert x.quantity == mp.mpf(0.5)
    assert x.units == si.hertz


def test_hash_matches_eq():
    a = 1 * si.meters
    b = 1000 * si.millimeters
    c = 1 * si.seconds
    assert a == b and hash(a) == hash(b)
    assert len({a, b, c}) == 2
    assert {a: "x"}[b] == "x"

    with pytest.raises(TypeError):
        hash(si.meters.promote(np.array([1, 2])))


def test_repr_quantity():
    assert repr(1.5 * si.millimeters) == "Quantity(1.5, SIUnit(0.001, Dimensions(m=1)))"
    q = 2 * si.kilonewtons
    assert eval(repr(q)) == q
    assert eval(repr(q)).units == q.units


@pytest.mark.parametrize("value", [1.5, 3, 1 + 2j, mp.mpf(2)])
def test_pickle_quantity(value):
    q = value * si.kilonewtons
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        out = pickle.loads(pickle.dumps(q, protocol))
        assert out == q
        assert out.units == q.units
        assert type(out.quantity) is type(q.quantity)


def test_pickle_array_quantity():
    q = si.meters.promote(np.array([1.0, 2.0]))
    out = pickle.loads(pickle.dumps(q))
    assert out.units == si.meters
    assert np.all(out.quantity == q.quantity)


def test_deepcopy_py_quantity_uses_memo():
    payload = [1, 2]
    q = si.meters.promote(payload)
    a, b = copy.deepcopy((q, payload))
    assert a.quantity is b


def test_container_protocol():
    x = si.meters.promote(np.array([1, 2, 3]))
    assert len(x) == 3
    assert x[0] == 1 * si.meters
    assert x[1:].units == si.meters
    assert [q.get_as(si.millimeters) for q in x] == [1000, 2000, 3000]

    scalar = 1 * si.meters
    with pytest.raises(TypeError):
        len(scalar)
    with pytest.raises(TypeError):
        scalar[0]
    with pytest.raises(TypeError):
        iter(scalar)


def test_q_multiplier_checks_arguments():
    qdot = Quantity.multiplier(np.dot)
    with pytest.raises(TypeError):
        qdot(np.array([1]), si.meters.promote(np.array([1])))
    with pytest.raises(TypeError):
        qdot(None, si.meters.promote(np.array([1])))


def test_add_sub_mixed_units_keep_finer_unit():
    out = 1 * si.kilometers - 1 * si.meters
    assert out.units == si.meters
    assert out.quantity == 999

    out = 1 * si.meters + 1 * si.kilometers
    assert out.units == si.meters
    assert out.quantity == 1001
