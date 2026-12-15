# Changelog

## 2.0.0 (2026-12-15)

2.0 replaces the floating point dimension exponents with exact ones, fixes
the bugs found in an audit of 1.0, and modernizes the packaging. It is a
breaking release.

### Exact dimension exponents

Dimension exponents were 32 bit floats compared with a tolerance. They are
now stored as a signed 8 bit count of twelfths.

* Whole, half, third, quarter, sixth and twelfth exponents are exact, and
  dimension equality is an integer comparison with no tolerance.
  `(x ** (1 / 3)) ** 3` has exactly the dimensions of `x`.
* **Breaking:** `Dimensions.kg`, `SIUnit.m` and the other exponent accessors
  return an `int`, or a `fractions.Fraction` for fractional exponents, rather
  than a `float`.
* **Breaking:** an exponent that is not a multiple of 1/12 raises `ValueError`
  instead of being stored approximately (`si.meters ** 0.2`,
  `Dimensions(m=0.3)`). Floats within rounding error of a multiple of 1/12 are
  accepted, so `x ** (1 / 3)` works. Dimensionless values still accept any
  power.
* **Breaking:** the magnitude of an exponent is limited to 127/12 (about
  10.58). Exceeding it raises `OverflowError`.
* **Breaking:** `Dimensions.approx`, `Dimensions.SetEqRelTol`,
  `Dimensions.GetEqRelTol`, `SIUnit.SetEqRelTol` and `SIUnit.GetEqRelTol` are
  removed. There is no longer a process-wide equality tolerance.
* `Dimensions` constructor arguments may be ints, `Fraction`s or floats.
* `Quantity` and `SIUnit` objects are each 24 bytes smaller (72 and 40 bytes
  on a 64 bit build).

### Other breaking changes

* `SIUnit.__eq__` is exact on the scale. It used a relative tolerance of
  1e-12 while `__hash__` was exact, so equal units could hash differently.
  `SIUnit.approx` remains for tolerant comparison.
* `Quantity.r_approx` is purely relative: `|a - b| <= rtol * max(|a|, |b|)`.
  It previously put a floor of one (in the finer unit) under the magnitude,
  so the answer for the same two lengths depended on the units they were
  expressed in.
* `numpy_array * quantity`, `numpy_array * unit` and the matching divisions
  return a single `Quantity` holding an array. numpy used to broadcast these
  into an object array of scalar quantities. As part of this, numpy ufuncs
  (`np.sqrt(q)`) raise `TypeError` rather than operating on the object.
* `Quantity(None, unit)` raises `TypeError`. It used to produce a quantity of
  `0.0`.
* `SIUnit` rejects `nan` and infinite scales, and unit arithmetic that
  overflows or underflows the scale raises `OverflowError`.
* `Dimensions(m="1")` and other non-numeric exponents raise `TypeError`.
* `repr()` output has changed (see below).
* `dimensions.potential_t` was defined as energy per current, which is
  magnetic flux, not electric potential. It and the dimensions derived from
  it (`capacitance_t`, `resistance_t`, `impedance_t`, `reactance_t`,
  `conductance_t`, `inductance_t`, `magnetic_flux_density_t`) now have the
  correct values. `magnetic_flux_t` is unchanged.
* `si.liters`, `si.milliliters` and `si.microliters` have exact scales (1e-3,
  1e-6, 1e-9). They were off by one unit in the last place.
* Python 3.10 or newer is required, and building from source needs Cython 3.
  Generated C++ is no longer checked in or shipped in the sdist.

### Fixed

* The package works when built with Cython 3. Under Cython 3 every reflected
  operation (`2.0 * si.meters`, `1 / quantity`, `array * quantity`) raised
  `TypeError` and `cyquant.qmath` could not be imported.
* `Quantity.cvt_to` compared unit scales with an absolute tolerance of 1e-9
  and returned the quantity unconverted when the two scales were both small:
  converting nanometers to picometers was a no-op.
* `!=` on array-valued quantities raised `ValueError`; it now compares
  elementwise like `==`.
* `Quantity.__truediv__` returned (rather than raised) a `RuntimeError` on an
  internal error.
* `r_approx`, `a_approx` and `q_approx` work elementwise on array-valued
  quantities, and with `compatible`, `SIUnit.approx`, `SIUnit.cmp` and the
  `qmath` functions raise `TypeError` when passed `None`.
* `iter()` of a scalar quantity raises `TypeError` immediately instead of on
  the first `next()`.
* `repr(SIUnit)` formatted the scale with `%f`, so every unit smaller than a
  micro-unit printed a scale of `0.000000`.
* `show_quantity` raised `ValueError` for units whose scale is a power of ten
  without an SI prefix (`si.bar`) and for masses not a power of ten from the
  gram (pounds); attached prefixes to inverted and squared units
  (`1.0 k[1]/[s]`); and truncated fractional exponents.
* `**` on float quantities follows Python: `0 ** -1` raises
  `ZeroDivisionError` and a negative value to a fractional power gives a
  complex value, rather than `inf` and `nan`.
* Very large Python ints (beyond the range of a double) are kept as ints
  rather than raising `OverflowError`.
* `copy.deepcopy` of an object-valued quantity honours the memo dictionary.

### Added

* `Quantity`, `SIUnit` and `Dimensions` can be pickled.
* `repr()` of all three types round-trips through `eval`:
  `Quantity(1.5, SIUnit(0.001, Dimensions(m=1)))`.
* `str()` of `Dimensions` and `SIUnit` gives SI base units:
  `kg·m·s^-2`, `0.001·m`, `s^-1/2`.
* `Dimensions.exponents`, `Dimensions.dimensionless`, `~dimensions`,
  `Quantity.dimensions`, unary `+` on quantities.
* `qmath.sqrt` and `qmath.cbrt`.
* Units: `pico`, `hecto`, `hectometers`, `kilohertz`, `megahertz`,
  `gigahertz`, `square_meters`, `square_millimeters`, `cubic_meters`, `bar`,
  `microvolts`, `milliamperes`, `kilohms`, `microfarads`,
  `kilometers_per_hour`, `meters_per_second_squared`,
  `kilograms_per_cubic_meter`, `cubic_meters_per_second`,
  `liters_per_minute`, `kilograms_per_second`, `kilograms_per_mol`,
  `grams_per_mol`. `hecta` and `hectameters` remain as aliases.
* Dimensions: `length_t`, `velocity_t`, `mass_flow_t`.
* Type stubs (`py.typed`), docstrings and embedded signatures throughout.
* `cyquant.__version__`.

### Packaging and releases

* Packaging metadata lives in `pyproject.toml`; `setup.cfg` and the
  `release.sh` / `clean.sh` scripts are gone.
* Wheels for Linux (x86-64 and arm64), macOS and Windows are built by
  cibuildwheel and tested in CI. 1.x shipped a source distribution only.
* Releases are published from GitHub Actions through PyPI trusted
  publishing when a version tag is pushed. No API token is involved.

## 1.0.0

Initial stable release.
