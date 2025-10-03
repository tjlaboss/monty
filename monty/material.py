"""
Material

A material with macroscopic cross sections
"""
import random
import math
from monty import keys

class Material:
	"""A 1GXS Material"""
	def __init__(
			self,
			name: str,
			sigma_a: float,
			sigma_s: float,
			nu_sigma_f: float,
	):
		self.name = name
		self._sigma_a = sigma_a
		self._sigma_s = sigma_s
		self._nu_sigma_f = nu_sigma_f
		self._kinf = nu_sigma_f/sigma_a
		self._sigma_t = sigma_a + sigma_s
	
	@property
	def sigma_a(self):
		return self._sigma_a
	
	@property
	def sigma_s(self):
		return self._sigma_s
	
	@property
	def sigma_t(self):
		return self._sigma_t
	
	@property
	def nu_sigma_f(self):
		return self._nu_sigma_f
	
	@property
	def kinf(self):
		return self._kinf
	
	def sample_interaction(self) -> str:
		"""Sample the interaction type when a collision occurs"""
		sig = random.random()*self._sigma_t
		if sig < self._sigma_a:
			return keys.RX_A
		else:
			return keys.RX_S
	
	def sample_distance(self) -> float:
		"""Sample the distance to the next interaction in this material"""
		xi = random.random()
		return -math.log(xi)/self._sigma_t
