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

Releases are published by the `wheels` workflow using PyPI
[trusted publishing](https://docs.pypi.org/trusted-publishers/). No API token
is stored anywhere: PyPI is told to trust `.github/workflows/wheels.yml` in
this repository, and the workflow proves its identity when it uploads.

### One-time setup

1. On PyPI, open the `cyquant` project, then *Settings > Publishing*, and add
   a GitHub trusted publisher with:

   | field | value |
   | --- | --- |
   | Owner | `gechelberger` |
   | Repository name | `cyquant` |
   | Workflow name | `wheels.yml` |
   | Environment name | `pypi` |

2. On GitHub, under *Settings > Environments*, create an environment named
   `pypi`, restrict its deployment tags to `v*`, and add yourself as a
   required reviewer. Every upload then waits for an approval click.

Renaming the workflow file or the environment breaks the trust relationship
until the publisher is updated on PyPI.

### Cutting a release

1. Update `CHANGELOG.md`: set the release date on the top entry.
2. Set the version and tag it. `bump-my-version` edits `pyproject.toml` and
   `cyquant/__init__.py`, commits and tags:

   ```
   bump-my-version bump patch   # or minor / major
   ```

   If the version in the tree is already the one to release, tag it instead:
   `git tag v2.0.0`. Tags are the version number prefixed with `v`, which is
   what the workflow trigger and the `pypi` environment's deployment rule
   (`v*`) both expect.

3. Push the commit and the tag:

   ```
   git push origin master --tags
   ```

4. The `wheels` workflow builds the sdist and the wheels for Linux, macOS and
   Windows, running the test suite against each wheel. When they all pass,
   the `publish` job checks that the tag matches the built version and waits
   for approval; approve it under the run in the *Actions* tab.

A release can not be replaced once it is on PyPI, only yanked. To rehearse,
run the workflow by hand (*Actions > wheels > Run workflow*): a manual run
builds and tests everything and attaches the files to the run, but does not
publish.

### Building locally

```
python -m build
twine check dist/*
```
