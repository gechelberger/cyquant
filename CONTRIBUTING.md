# Contributing

## Setup

```
python -m venv venv && . venv/bin/activate
pip install -e ".[dev]"
```

The extension modules are compiled from `cyquant/*.pyx`. After editing a
`.pyx` or `.pxd` file, rebuild in place and run the tests:

```
python setup.py build_ext --inplace
python -m pytest
```

The test run includes the examples in `README.md` as doctests. `tox` runs the
suite against every supported Python that is installed.

## Layout

| file | contents |
| --- | --- |
| `cyquant/ctypes.pxd` | C structs and the inline dimension / unit arithmetic |
| `cyquant/dimensions.pyx` | `Dimensions` and the named dimensions |
| `cyquant/quantities.pyx` | `SIUnit` and `Quantity` |
| `cyquant/qmath.pyx` | unit aware math functions |
| `cyquant/util.pyx` | converters and validators |
| `cyquant/si.py` | the unit table |
| `cyquant/format_quantity.py` | `show_quantity` |
| `cyquant/*.pyi` | type stubs; keep them in step with the `.pyx` files |

Dimension exponents are stored as `int8` twelfths. Anything that produces an
exponent must go through the checked helpers in `ctypes.pxd` so that inexact
or out of range results raise instead of wrapping.

## Releasing

1. Update `CHANGELOG.md`: set the release date on the top entry.
2. Bump the version, which edits `pyproject.toml` and `cyquant/__init__.py`,
   commits and tags:

   ```
   bump-my-version bump patch   # or minor / major
   ```

3. Push the commit and the tag. The `wheels` workflow builds the sdist and
   wheels for Linux, macOS and Windows and attaches them to the run.
4. Download the artifacts, check them and upload:

   ```
   twine check dist/*
   twine upload dist/*
   ```

To build and check locally instead:

```
python -m build
twine check dist/*
```
