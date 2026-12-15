import copy
import pickle
from fractions import Fraction

import pytest

from cyquant import Dimensions, dimensions

# an exponent for every base, small enough to be squared within the range
EXPONENTS = dict(kg=1, m=2, s=3, k=4, a=5, mol=-2, cd=-1)


def test_create_dimensions():
    dims = Dimensions(**EXPONENTS)
    assert dims.kg == 1
    assert dims.m == 2
    assert dims.s == 3
    assert dims.k == 4
    assert dims.a == 5
    assert dims.mol == -2
    assert dims.cd == -1
    assert dims.exponents == (1, 2, 3, 4, 5, -2, -1)
    assert all(type(e) is int for e in dims.exponents)

    assert Dimensions().exponents == (0,) * 7
    assert Dimensions().dimensionless
    assert not dims.dimensionless


def test_create_fractional_dimensions():
    half = Dimensions(s=Fraction(-1, 2))
    assert half.s == Fraction(-1, 2)
    assert type(half.s) is Fraction
    assert half == Dimensions(s=-0.5)

    # floats within rounding error of a twelfth are accepted
    assert Dimensions(m=1 / 3).m == Fraction(1, 3)
    assert Dimensions(m=2 / 3).m == Fraction(2, 3)
    assert Dimensions(m=0.25).m == Fraction(1, 4)
    assert Dimensions(m=1 / 6).m == Fraction(1, 6)
    assert Dimensions(m=1 / 12).m == Fraction(1, 12)
    assert Dimensions(m=2.0).m == 2
    assert type(Dimensions(m=2.0).m) is int


@pytest.mark.parametrize("value", [0.2, 1 / 7, Fraction(1, 5), 0.3333, float("nan"), float("inf")])
def test_inexact_exponent_is_refused(value):
    with pytest.raises(ValueError):
        Dimensions(m=value)


@pytest.mark.parametrize("value", [11, -11, 10.75, Fraction(128, 12), 10 ** 30])
def test_out_of_range_exponent_is_refused(value):
    with pytest.raises(OverflowError):
        Dimensions(m=value)


def test_exponent_range_limits():
    assert Dimensions(m=Fraction(127, 12)).m == Fraction(127, 12)
    assert Dimensions(m=Fraction(-127, 12)).m == Fraction(-127, 12)
    assert Dimensions(m=10).m == 10

    with pytest.raises(TypeError):
        Dimensions(m="1")

    with pytest.raises(TypeError):
        Dimensions(m=None)


def test_cmp_dimensions():
    dims1 = Dimensions(**EXPONENTS)
    dims2 = Dimensions(**EXPONENTS)
    dims3 = Dimensions(**dict(EXPONENTS, cd=0))

    assert dims1 == dims1
    assert dims1 == dims2
    assert dims2 == dims1
    assert not dims1 != dims2

    assert dims1 != dims3
    assert dims3 != dims1
    assert not dims1 == dims3

    assert dims1 != None
    assert dims1 != EXPONENTS

    with pytest.raises(TypeError):
        dims1 > dims2


def test_mul_dimensions():
    dims = Dimensions(**EXPONENTS)

    new_dims = dims * dims

    assert new_dims.exponents == (2, 4, 6, 8, 10, -4, -2)

    with pytest.raises(TypeError):
        new_dims * 2

    with pytest.raises(TypeError):
        2 * new_dims

    with pytest.raises(OverflowError):
        new_dims * new_dims


def test_div_dimensions():
    dims = Dimensions(**EXPONENTS)

    new_dims = dims / dims

    assert new_dims.exponents == (0,) * 7
    assert new_dims == dimensions.dimensionless_t

    with pytest.raises(TypeError):
        new_dims / 2

    with pytest.raises(TypeError):
        2 / new_dims

    with pytest.raises(OverflowError):
        Dimensions(m=-10) / Dimensions(m=1)


def test_invert_dimensions():
    dims = Dimensions(**EXPONENTS)
    assert (~dims).exponents == (-1, -2, -3, -4, -5, 2, 1)
    assert ~~dims == dims
    assert dims * ~dims == Dimensions()


def test_pow_dimensions():
    dims = Dimensions(**EXPONENTS)

    new_dims = dims ** 2

    assert new_dims.exponents == (2, 4, 6, 8, 10, -4, -2)
    assert dims.exp(2) == new_dims
    assert dims ** 0 == Dimensions()
    assert dims ** -1 == ~dims

    with pytest.raises(TypeError):
        3 ** dims

    with pytest.raises(TypeError):
        dims ** None

    with pytest.raises(TypeError):
        pow(dims, 2, 3)

    with pytest.raises(OverflowError):
        dims ** 3


def test_fractional_pow_is_exact():
    length = dimensions.distance_t

    root_hz = dimensions.frequency_t ** 0.5
    assert root_hz.s == Fraction(-1, 2)
    assert root_hz * root_hz == dimensions.frequency_t

    assert dimensions.area_t ** 0.5 == length
    assert dimensions.volume_t ** (1 / 3) == length
    assert dimensions.volume_t ** Fraction(1, 3) == length
    assert (length ** (1 / 3)) ** 3 == length
    assert (length ** (1 / 3)).m == Fraction(1, 3)
    assert (length ** 0.75).m == Fraction(3, 4)
    assert length ** 0.5 * length ** (1 / 3) == length ** (5 / 6)

    # round trips land on identical, equal hashing values
    assert hash((length ** (1 / 3)) ** 3) == hash(length)


@pytest.mark.parametrize("power", [0.2, 1 / 24, 0.3333, float("nan"), float("inf")])
def test_unrepresentable_pow_is_refused(power):
    with pytest.raises(ValueError):
        dimensions.distance_t ** power


def test_pow_of_dimensionless_is_unrestricted():
    assert Dimensions() ** 0.2 == Dimensions()
    assert Dimensions() ** 1000 == Dimensions()


def test_hash_dimensions():
    dims1 = Dimensions()
    dims2 = Dimensions()

    dims3 = Dimensions(**EXPONENTS)
    dims4 = Dimensions(**EXPONENTS)

    assert hash(dims1) == hash(dims2)
    assert hash(dims3) == hash(dims4)

    assert hash(dims1) != hash(dims3)
    assert hash(dims2) != hash(dims4)

    assert len({dims1, dims2, dims3, dims4}) == 2


def test_repr_dimensions():
    assert repr(Dimensions()) == "Dimensions()"
    assert repr(dimensions.force_t) == "Dimensions(kg=1, m=1, s=-2)"
    assert repr(Dimensions(s=-0.5)) == "Dimensions(s=-1/2)"

    for dims in (Dimensions(), Dimensions(**EXPONENTS), Dimensions(m=1 / 3, s=-0.5)):
        assert eval(repr(dims)) == dims


def test_str_dimensions():
    assert str(Dimensions()) == "1"
    assert str(dimensions.force_t) == "kg·m·s^-2"
    assert str(dimensions.power_t) == "kg·m^2·s^-3"
    assert str(Dimensions(s=-0.5)) == "s^-1/2"
    assert str(Dimensions(**EXPONENTS)) == "kg·m^2·s^3·K^4·A^5·mol^-2·cd^-1"


def test_copy_and_pickle_dimensions():
    dims = Dimensions(kg=1, m=Fraction(1, 2), s=-2)
    assert copy.copy(dims) is dims
    assert copy.deepcopy(dims) is dims

    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        assert pickle.loads(pickle.dumps(dims, protocol)) == dims


def test_named_dimensions():
    d = dimensions
    assert d.force_t == Dimensions(kg=1, m=1, s=-2)
    assert d.pressure_t == Dimensions(kg=1, m=-1, s=-2)
    assert d.pressure_t == d.hydrostatic_pressure_t
    assert d.energy_t == Dimensions(kg=1, m=2, s=-2)
    assert d.power_t == Dimensions(kg=1, m=2, s=-3)
    assert d.charge_t == Dimensions(s=1, a=1)
    assert d.potential_t == Dimensions(kg=1, m=2, s=-3, a=-1)
    assert d.resistance_t == Dimensions(kg=1, m=2, s=-3, a=-2)
    assert d.conductance_t == ~d.resistance_t
    assert d.capacitance_t == Dimensions(kg=-1, m=-2, s=4, a=2)
    assert d.inductance_t == Dimensions(kg=1, m=2, s=-2, a=-2)
    assert d.magnetic_flux_t == Dimensions(kg=1, m=2, s=-2, a=-1)
    assert d.magnetic_flux_density_t == Dimensions(kg=1, s=-2, a=-1)
    assert d.entropy_t == Dimensions(kg=1, m=2, s=-2, k=-1)
