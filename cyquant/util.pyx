# cython: language_level=3, embedsignature=True
"""Helpers for validating and converting quantities at API boundaries."""

cimport cyquant.dimensions as d
import cyquant.dimensions as d

cimport cyquant.quantities as q
import cyquant.quantities as q

from functools import partial


def converter(q.SIUnit units not None, bint promotes=False):
    """A function that converts its argument to ``units``.

    The returned callable takes a :class:`~cyquant.Quantity` and returns it
    expressed in ``units``, raising :class:`ValueError` on a dimension
    mismatch.  With ``promotes=True`` it also accepts bare values, which are
    taken to already be in ``units``; otherwise they raise
    :class:`TypeError`.

    Intended for ``attrs`` style field converters::

        mass: Quantity = field(converter=converter(si.kilograms, promotes=True))
    """
    impl = _promiscuous_convert if promotes else _strict_convert
    return partial(impl, units)

def _strict_convert(q.SIUnit units not None, q.Quantity quantity not None):
    return quantity.cvt_to(units)

def _promiscuous_convert(q.SIUnit units not None, object value):
    if type(value) is q.Quantity:
        return (<q.Quantity>value).cvt_to(units)
    return units.promote(value)

def validator(d.Dimensions dims not None):
    """A predicate that is true if every quantity of an iterable has
    dimensions ``dims``."""
    return partial(are_of, dims)

def args_of(d.Dimensions dims not None, *qargs):
    """True if every positional argument is a quantity of dimensions
    ``dims``."""
    return are_of(dims, qargs)

def are_of(d.Dimensions dims not None, qiterable):
    """True if every quantity of ``qiterable`` has dimensions ``dims``."""
    return all(quantity.is_of(dims) for quantity in qiterable)
