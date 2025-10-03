"""
Particle

A particle for particle transport
"""

import random
import math

class Particle:
	"""A neutral transportable particle, isotropic in lab frame
	
	Parameters:
	-----------
	number: int
		The number of the particle that this is
	
	x: float, cm
		Initial x-coordinate
	
	phi: float, radians, optional
		Initial azimuthal angle
		[Default: randomly sampled on (0, 2*pi)]
	
	theta: float, radians, optional
		Initial polar angle
		[Default: randomly sampled on (0, pi)]
	"""
	def __init__(
			self,
			number: int,
			x: float,
			phi: float=None,
			theta: float=None,
	):
		self._number = number
		self.x = x
		if phi is None: phi = self.sample_phi()
		self.phi = phi
		if theta is None: theta = self.sample_theta()
		self.theta = theta
	
	@property
	def number(self) -> int:
		return self._number
	
	@staticmethod
	def sample_phi() -> float:
		"""Randomly sample an azimuthal angle"""
		xi = random.random()
		phi = 2*math.pi*xi
		return phi
	
	@staticmethod
	def sample_theta() -> float:
		"""Randomly sample a polar angle"""
		xi = random.random()
		theta = math.acos(2*xi - 1)
		return theta
	
	def scatter(self):
		"""Scatter isotropically in a random direction"""
		self.phi = self.sample_phi()
		self.theta = self.sample_theta()
	
	def walk(self, distance: float):
		"""Transport the particle in its current direction.
		
		Parameters:
		-----------
		distance: float, cm
			The distance to travel along the current vector
		"""
		dx = math.cos(self.phi)*math.cos(self.theta)*distance
		self.x += dx
