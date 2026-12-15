"""Fast dimensional analysis and unit tracking.

>>> from cyquant import si
>>> force = 10 * si.kilonewtons
>>> area = 100 * si.millimeters ** 2
>>> (force / area).get_as(si.megapascals)
100.0

* :class:`Dimensions` - exact exponents over the seven SI base quantities
* :class:`SIUnit` - a scale factor and its dimensions
* :class:`Quantity` - a value and the unit it is measured in
* :mod:`cyquant.si` - SI units and prefixes
* :mod:`cyquant.dimensions` - named dimensions (``force_t``, ``pressure_t`` ...)
* :mod:`cyquant.qmath` - unit aware trigonometry and roots
* :mod:`cyquant.format_quantity` - human readable output
"""

from .dimensions import Dimensions
from .quantities import Quantity, SIUnit
from .util import converter
from . import si

__version__ = "2.0.0"

__all__ = (
    "Dimensions",
    "SIUnit",
    "Quantity",
    "si",
    "converter",
)
