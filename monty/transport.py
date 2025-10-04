"""
Transport

Let's have multiple independent transport workers
that talk to each other every batch.
"""
import typing
import random
import numpy as np
import numpy.random as nprand
from monty import Particle, Geometry, LinearFluxHistogramTally
import monty.keys as K


class TransportResult:
	"""I know this is dumb, but I don't care right now."""
	def __init__(
			self,
			keff: float=0.0,
			leakers: int=0,
			fission_bank=None,
			flux_tally=None,
	):
		self.keff = keff
		self.leakers = leakers
		self.fission_bank = fission_bank
		self.flux_tally = flux_tally


class TransportWorker:
	def __init__(
			self,
			number: int,
			particle_range: typing.Collection[int],
			geo: Geometry,
			flux_tally: LinearFluxHistogramTally,
	):
		"""A single worker that takes a chunk of the whole problem
		
		Parameters:
		-----------
		number: int
			The ID of this transport worker.
			This isn't used for anything yet, but I want to
			put it in logging or error messaging if I get that far.
		
		particle_range: collection of int
			The range of particle IDs that this covers
		
		geo: Geometry
			The problem geometry through which to transport particles
		
		flux_tally: LinearFluxHistogramTally
			A tally to contribute to every active batch
		"""
		self.number = number
		self._particle_range = particle_range
		self._size = len(particle_range)
		self._geo = geo
		self._master_tally = flux_tally
	
	@property
	def size(self):
		return self._size
	
	@property
	def flux_tally(self):
		return self._master_tally
	
	def batch(
			self,
			fission_bank,
			active=True
	) -> TransportResult:
		"""Run a transport batch using the collision operator
		
		Parameters:
		-----------
		fission_bank: iterable of float, cm
			x-coordinates of fission locations to sample from
		
		active: bool, optional
			Whether this batch tallies things.
			If False, it only iterates the fission bank.
			[Default: True]
		
		
		Returns:
		--------
		result: TransportResult
			An object containing the results of this transport batch
		"""
		fission_bank = np.copy(fission_bank)
		bank_size = len(fission_bank)
		all_bank_indices = set(range(bank_size))
		used_bank_indices = set()
		fission_x = nprand.choice(
			fission_bank,
			size=self._size,
			replace=True
		)
		eigenvalue_numer = 0.0
		eigenvalue_denom = self._size
		leakers = 0
		flux_tally = None if not active else self._master_tally.clone()
		for p, x0 in zip(self._particle_range, fission_x):
			neutron = Particle(p, x0)
			i = p - min(self._particle_range)
			while True:
				region = self._geo.locate_region(neutron.x)
				distance = region.material.sample_distance()
				neutron.walk(distance)
				leak = False
				# Check if we are still in the geometry.
				if neutron.x < self._geo.min():
					leak = self.__handle_w_boundary(neutron)
				elif neutron.x > self._geo.max():
					leak = self.__handle_e_boundary(neutron)
				if leak:
					leakers += 1
					break
				# If so, tally the flux here.
				if active:
					flux_tally.score_flux(neutron.x)
				# If so, it is time for the neutron to interact.
				reaction = region.material.sample_interaction()
				if reaction == K.RX_S:
					neutron.scatter()
				elif reaction == K.RX_A:
					if active:
						# We don't have separate fission reactions, so
						# just do fission/absorption in aggregate.
						eigenvalue_numer += region.material.kinf
					# Update the fission bank
					if self._size > bank_size > i:
						# If we have enough particles to fill the whole bank,
						# then do that first.
						j = i
					elif unused_bank_indices := all_bank_indices - used_bank_indices:
						# If not, fill the unused positions in a random order.
						j = random.choice(tuple(unused_bank_indices))
					else:
						# Replace a random value
						j = random.randrange(bank_size)
					fission_bank[j] = neutron.x
					used_bank_indices.add(i)
					# Particle is now absorbed: kill it
					break
		result = TransportResult()
		result.fission_bank = fission_bank
		if active:
			self._master_tally.subsume_tally(flux_tally)
			result.keff = eigenvalue_numer / eigenvalue_denom
			# I can't decide which flux tally this should return...
			# result.flux_tally = flux_tally
			result.flux_tally = self._master_tally
			result.leakers = leakers
		return result
	
	def __handle_w_boundary(
			self,
			neutron: Particle
	) -> bool:
			if self._geo.w == K.BC_PERIODIC:
				neutron.x = self._geo.max()
				return False
			if self._geo.w == K.BC_VACUUM:
				return True
			# Reflective is not implemented, for one.
			raise NotImplementedError(self._geo.w)
	
	def __handle_e_boundary(
			self,
			neutron: Particle
	) -> bool:
		if self._geo.e == K.BC_PERIODIC:
			neutron.x = self._geo.min()
			return False
		if self._geo.e == K.BC_VACUUM:
			return True
		# Reflective is not implemented, for one.
		raise NotImplementedError(self._geo.e)
