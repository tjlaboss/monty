"""
Geometry

Simple 1D problem geometry
"""
from monty import Material
from monty import keys
import typing


class Region:
	"""A simple region in space"""
	def __init__(
			self,
			name: str,
			material: Material,
			width: float,
	):
		self.name = name
		self.material = material
		self.width = width
	
	@classmethod
	def fromConfig(cls, config, materials):
		reg = cls(
			name=config[keys.REG_NAME],
			material=materials[config[keys.REG_MAT]],
			width=config[keys.REG_X]
		)
		return reg


class Geometry:
	"""A simple geometry with boundaries and regions
	
	Parameters:
	-----------
	config: dict
		The YAML configuration for the geometry
	
	materials: dict of {int: Material}
		The dictionary of known materials
	"""
	def __init__(
			self,
			config: typing.Mapping,
			materials: typing.Mapping[int, Material],
	):
		self.w = config[keys.BOUND_W]
		self.e = config[keys.BOUND_E]
		self._width = 0
		self.regions: dict[float, Region] = {}  # ordered dict since Python 3.7
		for reg_cfg in config[keys.REGIONS]:
			reg = Region.fromConfig(reg_cfg, materials)
			self._width += reg.width
			self.regions[self._width] = reg
	
	def min(self):
		return 0
	
	def max(self):
		return self._width
	
	def locate_region(
			self,
			x: float
	) -> typing.Union[Region, None]:
		if not self.min() <= x <= self.max():
			return None
		for limit, region in self.regions.items():
			if x <= limit:
				return region
		raise ValueError(f"Could not locate any region at x={x}")
