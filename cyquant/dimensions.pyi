from fractions import Fraction
from typing import SupportsFloat, Tuple, Union, final

Exponent = Union[int, Fraction]
_ExponentArg = Union[int, Fraction, SupportsFloat]

@final
class Dimensions:
    def __init__(
        self,
        kg: _ExponentArg = 0,
        m: _ExponentArg = 0,
        s: _ExponentArg = 0,
        k: _ExponentArg = 0,
        a: _ExponentArg = 0,
        mol: _ExponentArg = 0,
        cd: _ExponentArg = 0,
    ) -> None: ...
    @property
    def kg(self) -> Exponent: ...
    @property
    def m(self) -> Exponent: ...
    @property
    def s(self) -> Exponent: ...
    @property
    def k(self) -> Exponent: ...
    @property
    def a(self) -> Exponent: ...
    @property
    def mol(self) -> Exponent: ...
    @property
    def cd(self) -> Exponent: ...
    @property
    def exponents(
        self,
    ) -> Tuple[Exponent, Exponent, Exponent, Exponent, Exponent, Exponent, Exponent]: ...
    @property
    def dimensionless(self) -> bool: ...
    def exp(self, power: SupportsFloat) -> Dimensions: ...
    def __mul__(self, other: Dimensions) -> Dimensions: ...
    def __truediv__(self, other: Dimensions) -> Dimensions: ...
    def __invert__(self) -> Dimensions: ...
    def __pow__(self, power: SupportsFloat) -> Dimensions: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...
    def __copy__(self) -> Dimensions: ...
    def __deepcopy__(self, memo: object) -> Dimensions: ...

dimensionless_t: Dimensions
angle_t: Dimensions
solid_angle_t: Dimensions
strain_t: Dimensions
ratio_t: Dimensions
mass_t: Dimensions
distance_t: Dimensions
length_t: Dimensions
time_t: Dimensions
temperature_t: Dimensions
current_t: Dimensions
amount_t: Dimensions
luminosity_t: Dimensions
frequency_t: Dimensions
speed_t: Dimensions
velocity_t: Dimensions
acceleration_t: Dimensions
jerk_t: Dimensions
jounce_t: Dimensions
area_t: Dimensions
volume_t: Dimensions
density_t: Dimensions
volumetric_flow_t: Dimensions
mass_flow_t: Dimensions
force_t: Dimensions
moment_t: Dimensions
torque_t: Dimensions
impulse_t: Dimensions
momentum_t: Dimensions
stress_t: Dimensions
pressure_t: Dimensions
hydrostatic_pressure_t: Dimensions
stiffness_t: Dimensions
surface_tension_t: Dimensions
energy_t: Dimensions
work_t: Dimensions
heat_t: Dimensions
power_t: Dimensions
charge_t: Dimensions
potential_t: Dimensions
capacitance_t: Dimensions
resistance_t: Dimensions
impedance_t: Dimensions
reactance_t: Dimensions
conductance_t: Dimensions
magnetic_flux_t: Dimensions
magnetic_flux_density_t: Dimensions
inductance_t: Dimensions
luminous_flux_t: Dimensions
illuminance_t: Dimensions
molarity_t: Dimensions
molality_t: Dimensions
molar_mass_t: Dimensions
entropy_t: Dimensions
heat_capacity_t: Dimensions
specific_entropy_t: Dimensions
specific_heat_capacity_t: Dimensions
temperature_gradient_t: Dimensions
