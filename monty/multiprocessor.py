"""
Multiprocessor

Monte Carlo is embarrassingly parallel.
Let's not embarrass ourselves.
"""
import numpy as np
import numpy.random as nprand
import multiprocessing as mp
import monty.transport
import monty.tally
import monty.geometry

class Multiprocessor:
	def __init__(
			self,
			procs: int,
			particles: int,
			active: int,
			inactive: int,
			tally_dx: float,
			geo: monty.geometry.Geometry,
	):
		self.procs = procs
		self.particles = particles
		self.active = active
		self.inactive = inactive
		self.geo = geo
		self.fission_bank = self._populate_fission_bank()
		self.flux_tally = monty.tally.LinearFluxHistogramTally(
			xmin=self.geo.min(),
			xmax=self.geo.max(),
			dx=tally_dx,
		)
	
	def _populate_fission_bank(self):
		"""Guess the starting fission bank distribution
		
		The starting guess for fissions is proportional to kinf in each region.
		We must also take into account the volume (width) of each region.
		"""
		# How big should the fission bank be? I don't know
		bank_size = 2 * self.particles // self.procs
		fission_bank = np.zeros(bank_size)
		# Initial starting guess is proportional to the kinf and volume of each region
		weights = np.ones(len(self.geo.regions))
		for i, reg in enumerate(self.geo.regions.values()):
			weights[i] = reg.material.kinf*reg.width
		weights /= weights.sum()
		region_sizes = (bank_size*weights).astype(int)
		region_sizes[0] += bank_size % region_sizes.sum()
		# Now populate the fission bank for each region.
		last_size = 0
		last_width = 0
		for (regmax, region), size in zip(self.geo.regions.items(), region_sizes):
			bank_locations = nprand.uniform(last_width, regmax, size)
			fission_bank[last_size:last_size+size] = bank_locations
			last_width = regmax
			last_size = size
		return fission_bank
	
	def _update_fission_bank(
			self,
			manager: dict[int, monty.TransportResult]
	):
		"""Update the fission bank using the latest batch of results"""
		last_index = 0
		bank_size = len(self.fission_bank)
		update_sizes = (bank_size//self.procs)*np.ones(self.procs)
		update_sizes[0] += bank_size % self.procs
		for sample_size, result in zip(update_sizes, manager.values()):
			len_sample_bank = len(result.fission_bank)
			if sample_size == len_sample_bank:
				bank_sample = result.fission_bank
			else:
				bank_sample = nprand.choice(
					result.fission_bank,
					size=sample_size,
					replace=(sample_size > len_sample_bank)
				)
			next_index = last_index + sample_size
			self.fission_bank[last_index:next_index] = bank_sample
			last_index = next_index
	
	def _partition(self):
		particles_per_worker = np.ones(self.procs)*(self.particles // self.procs)
		particles_per_worker[0] = self.particles % self.procs
		worker_pool: list[monty.TransportWorker] = [None]*self.procs
		last_index = 0
		for i, ppw in range(self.procs):
			worker_bee = monty.TransportWorker(
				number=i,
				particle_range=range(last_index, last_index + ppw),
				geo=self.geo,
				flux_tally=self.flux_tally.clone()
			)
