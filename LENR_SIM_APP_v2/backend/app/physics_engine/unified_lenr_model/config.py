"""
SimulationConfig, MaterialProperties, ReactantProperties and related dataclasses
for the Unified LENR Model.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import numpy as np
from scipy import constants as const

from .host_densities import HostDensities, compute_host_densities

H2_WORK_FUNCTION_EV = 4.5
DEFAULT_DELTA_V_FALLBACK_V = 0.1
N_REF_M3 = 1e28


def get_material_work_function(material_name: str) -> float:
    """Work function in eV. Lithium ~2.9 eV. Generic fallback 5.0 eV."""
    key = (material_name or "").strip().lower()
    aliases = {
        "carbon": "graphite",
        "constantan_cu55ni44mn1": "constantan",
        "cu55ni44mn1": "constantan",
    }
    key = aliases.get(key, key)
    lookup = {
        "palladium": 5.12,
        "nickel": 5.15,
        "titanium": 4.33,
        "lithium": 2.9,
        "graphite": 4.6,  # polycrystalline graphite; CRC handbook
        "silicon_carbide": 4.6,  # 4H/3C-SiC typical; model assumption band
        "zirconium": 4.05,
        "iridium": 5.27,
        # Cu55Ni44Mn1 alloy — model assumption mid Cu/Ni Wf (Celani host class).
        "constantan": 4.85,
    }
    return lookup.get(key, 5.0)


def get_double_layer_potential(material, electron_density: float, T: float) -> float:
    """Double-layer potential (V). Uses work function from MaterialProperties or lookup."""
    if hasattr(material, "work_function"):
        phi_M = float(material.work_function)
    else:
        phi_M = get_material_work_function(str(material))  # includes Li, generic fallback
    delta_V = phi_M - H2_WORK_FUNCTION_EV
    try:
        if electron_density > 0 and T > 0 and N_REF_M3 > 0:
            delta_V += (const.k / const.e) * T * np.log(electron_density / N_REF_M3)
    except (ValueError, FloatingPointError):
        pass
    if not np.isfinite(delta_V) or delta_V <= 0:
        delta_V = DEFAULT_DELTA_V_FALLBACK_V
    return float(delta_V)


class MaterialSystem(Enum):
    PALLADIUM_DEUTERIUM = "pd_d"
    NICKEL_HYDROGEN = "ni_h"
    TITANIUM_DEUTERIUM = "ti_d"
    CUSTOM = "custom"


@dataclass
class MaterialProperties:
    """Host entry. ``electron_density`` is the *mobile*-electron density (m⁻³),
    a model input for screening; it never sets the host-site count, which comes
    from ``crystal_structure`` + lattice constants, cross-checked against
    ``mass_density_kg_m3``·N_A/``atomic_mass`` (Review 03 P0-03, see
    ``host_densities``). Mass densities are handbook values near 20 °C (CRC).
    """

    name: str
    atomic_number: int
    atomic_mass: float
    lattice_constant: float
    debye_temperature: float
    work_function: float
    electron_density: float
    crystal_structure: Optional[str] = None
    lattice_constant_c: Optional[float] = None
    mass_density_kg_m3: Optional[float] = None
    electrons_per_formula_unit: Optional[float] = None

    @property
    def mobile_electron_density_m3(self) -> float:
        return float(self.electron_density)

    @property
    def host_site_density_m3(self) -> Optional[float]:
        """Ideal-crystal host formula units per m³ (no loading corrections)."""
        return compute_host_densities(self, loading_ratio=0.0).host_site_density_m3

    @classmethod
    def palladium(cls) -> "MaterialProperties":
        return cls(name="Palladium", atomic_number=46, atomic_mass=106.42,
            lattice_constant=3.89e-10, debye_temperature=274, work_function=5.12,
            electron_density=6.8e28, crystal_structure="fcc",
            mass_density_kg_m3=12023.0)

    @classmethod
    def nickel(cls) -> "MaterialProperties":
        return cls(name="Nickel", atomic_number=28, atomic_mass=58.69,
            lattice_constant=3.52e-10, debye_temperature=450, work_function=5.15,
            electron_density=9.1e28, crystal_structure="fcc",
            mass_density_kg_m3=8908.0)

    @classmethod
    def titanium(cls) -> "MaterialProperties":
        # α-Ti hcp, c = 4.68 Å.
        return cls(name="Titanium", atomic_number=22, atomic_mass=47.87,
            lattice_constant=2.95e-10, debye_temperature=420, work_function=4.33,
            electron_density=5.7e28, crystal_structure="hcp",
            lattice_constant_c=4.68e-10, mass_density_kg_m3=4506.0)

    @classmethod
    def lithium(cls) -> "MaterialProperties":
        return cls(name="Lithium", atomic_number=3, atomic_mass=6.94,
            lattice_constant=3.51e-10, debye_temperature=344, work_function=2.9,
            electron_density=4.7e28, crystal_structure="bcc",
            mass_density_kg_m3=534.0)

    @classmethod
    def graphite(cls) -> "MaterialProperties":
        # In-plane a = 2.46 Å, c = 6.71 Å (AB stacking); n from graphite density
        # 2.26 g cm^-3 (model assumption for π-electron screening, not a
        # metal-like free-electron gas).
        return cls(name="Graphite", atomic_number=6, atomic_mass=12.011,
            lattice_constant=2.46e-10, debye_temperature=413, work_function=4.6,
            electron_density=1.13e29, crystal_structure="graphite_2h",
            lattice_constant_c=6.71e-10, mass_density_kg_m3=2260.0)

    @classmethod
    def silicon_carbide(cls) -> "MaterialProperties":
        # 3C-SiC a = 4.36 Å; Debye ~1200 K. Electron density is a valence estimate
        # (model assumption), labelled cross-regime for LENR rates. Host sites
        # are SiC formula units (20 electrons each), matching atomic_mass.
        return cls(name="Silicon Carbide", atomic_number=14, atomic_mass=40.1,
            lattice_constant=4.36e-10, debye_temperature=1200, work_function=4.6,
            electron_density=9.6e28, crystal_structure="zincblende",
            mass_density_kg_m3=3210.0, electrons_per_formula_unit=20.0)

    @classmethod
    def zirconium(cls) -> "MaterialProperties":
        # α-Zr hcp, c = 5.15 Å.
        return cls(name="Zirconium", atomic_number=40, atomic_mass=91.224,
            lattice_constant=3.23e-10, debye_temperature=291, work_function=4.05,
            electron_density=4.3e28, crystal_structure="hcp",
            lattice_constant_c=5.15e-10, mass_density_kg_m3=6520.0)

    @classmethod
    def constantan(cls) -> "MaterialProperties":
        """Celani-class Cu55Ni44Mn1 constantan wire host (ENG-HS-06).

        Lattice / Debye / n_e are alloy model assumptions between Cu and Ni
        FCC tables — cite-gated metadata host class only; never a discovery σ
        source. See Celani et al. JCMNS 29 (2019) — celani2019.
        """
        return cls(
            name="Constantan",
            atomic_number=29,  # Cu-dominant Z effective (model assumption)
            # Mean molar mass of Cu55Ni44Mn1 (wt %): 1 / Σ(w_i / M_i) (model assumption)
            atomic_mass=61.22,
            lattice_constant=3.58e-10,  # FCC between Cu 3.61 Å and Ni 3.52 Å
            debye_temperature=410.0,  # between Cu ~343 K and Ni ~450 K
            work_function=4.85,
            electron_density=8.4e28,  # between Cu ~8.5e28 and Ni 9.1e28
            crystal_structure="fcc",
            mass_density_kg_m3=8900.0,  # model assumption
            electrons_per_formula_unit=28.50,  # atom-fraction mean of Cu/Ni/Mn Z
        )

    @classmethod
    def from_name(cls, material_name: str) -> "MaterialProperties":
        """Resolve a host key to cited properties; unknown names use generic()."""
        key = (material_name or "palladium").strip().lower()
        aliases = {
            "carbon": "graphite",
            "sic": "silicon_carbide",
            "zr": "zirconium",
            "constantan_cu55ni44mn1": "constantan",
            "cu55ni44mn1": "constantan",
        }
        key = aliases.get(key, key)
        factories = {
            "palladium": cls.palladium,
            "nickel": cls.nickel,
            "titanium": cls.titanium,
            "lithium": cls.lithium,
            "graphite": cls.graphite,
            "silicon_carbide": cls.silicon_carbide,
            "zirconium": cls.zirconium,
            "constantan": cls.constantan,
        }
        factory = factories.get(key)
        if factory is not None:
            return factory()
        return cls.generic(material_name)

    @classmethod
    def generic(cls, material_name: str) -> "MaterialProperties":
        """Generic/custom material using work-function lookup. Unknown materials fallback to 5.0 eV."""
        name = (material_name or "custom").strip()
        if not name:
            name = "custom"
        wf = get_material_work_function(name)
        # Palladium proxy for every non-work-function property (model assumption).
        return cls(name=name.title(), atomic_number=46, atomic_mass=106.42,
            lattice_constant=3.89e-10, debye_temperature=274, work_function=wf,
            electron_density=6.8e28, crystal_structure="fcc",
            mass_density_kg_m3=12023.0)


@dataclass
class ReactantProperties:
    name: str
    atomic_number: int
    atomic_mass: float
    is_isotope: bool = False

    @classmethod
    def deuterium(cls) -> "ReactantProperties":
        return cls(name="Deuterium", atomic_number=1, atomic_mass=2.014, is_isotope=True)

    @classmethod
    def hydrogen(cls) -> "ReactantProperties":
        return cls(name="Hydrogen", atomic_number=1, atomic_mass=1.008, is_isotope=False)

    @classmethod
    def proton(cls) -> "ReactantProperties":
        return cls(name="Proton", atomic_number=1, atomic_mass=1.007, is_isotope=False)


@dataclass
class SimulationConfig:
    host_material: MaterialProperties = field(default_factory=MaterialProperties.palladium)
    reactant: ReactantProperties = field(default_factory=ReactantProperties.deuterium)
    temperature: float = 300.0
    pressure: float = 101325.0
    electric_field: float = 1e6
    loading_ratio: float = 0.9
    defect_density: float = 1e16
    grain_size: float = 50e-9
    surface_roughness: float = 5e-9
    enable_screening: bool = True
    enable_qed: bool = True
    enable_casimir: bool = True
    enable_coherence: bool = True
    enable_bubble_dynamics: bool = True
    enable_rydberg: bool = True
    use_theory_pipeline: bool = False
    enabled_theories: Optional[List[str]] = None
    theory_configs: Optional[Dict[str, Dict[str, Any]]] = None
    time_steps: int = 100
    total_time: float = 10.0
    random_seed: Optional[int] = None
    electrolyte_family: str = "li"
    electrolyte_species: str = "lioh"
    electrolyte_molarity_mol_l: float = 0.3
    # Additive ICCF-27 protocol fields (legacy None / False).
    beam_energy_kev: Optional[float] = None
    molecular_beam_species: Optional[str] = None
    h2_absorb_pressure_pa: Optional[float] = None
    radiant_calorimetry: bool = False
    multilayer_stack: Optional[str] = None
    desorption_heater_voltage_v: Optional[float] = None
    # HIP-01 stimulation / heating-mode gates (additive; default off).
    letts_laser: bool = False
    acoustic_drive: bool = False
    heating_mode: Optional[str] = None
    p_joule_watts: Optional[float] = None
    p_resistive_watts: Optional[float] = None
    p_photonic_watts: Optional[float] = None
    # Review 03 P0-03 sample corrections to the ideal-crystal host-site density
    # (identity defaults; meaning documented in host_densities).
    lattice_expansion_ratio: float = 1.0
    porosity: float = 0.0
    active_fraction: float = 1.0

    def host_densities(self) -> HostDensities:
        """Host-site, mobile/total electron and occupied-interstitial densities."""
        return compute_host_densities(
            self.host_material,
            loading_ratio=self.loading_ratio,
            reactant_z=self.reactant.atomic_number,
            lattice_expansion_ratio=self.lattice_expansion_ratio,
            porosity=self.porosity,
            active_fraction=self.active_fraction,
        )


@dataclass
class EnhancementResult:
    name: str
    value: float
    threshold_met: bool
    equation: str
    parameters: Dict[str, float]
    category: str


@dataclass
class UnifiedSimulationResult:
    total_enhancement: float
    enhancement_breakdown: List[EnhancementResult]
    excess_heat_watts: float
    tunneling_probability: float
    reaction_rate: float
    helium4_rate: float
    neutron_rate: float
    thresholds_met: Dict[str, bool]
    time_points: List[float]
    heat_output: List[float]
    enhancement_history: List[float]
    confidence: float
    uncertainty_interval: Dict[str, float]
    falsification_conditions: List[str]
    observables_bridge: Dict[str, Any]
    config: SimulationConfig
    computation_time: float
    # Model ID, log10 rate and status of ``reaction_rate`` (Review 03 P1-06).
    reaction_rate_model: Dict[str, Any] = field(default_factory=dict)