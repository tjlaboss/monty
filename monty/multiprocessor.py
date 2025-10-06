"""
Multiprocessor

Monte Carlo is embarrassingly parallel.
Let's not embarrass ourselves.
"""
import os
import sys
import numpy as np
import numpy.random as nprand
import multiprocessing as mp
import monty.transport
import monty.tally
import monty.geometry
import monty.filenames
import monty.plotter

class Multiprocessor:
	def __init__(
			self,
			procs: int,
			particles: int,
			active: int,
			inactive: int,
			geo: monty.geometry.Geometry,
			tally_dx: float,
			tally_xmin: float=None,
			tally_xmax: float=None,
			save_to: str=None,
	):
		"""
		
		Parameters:
		-----------
		procs: int
			Number of processes to use
		
		particles: int
			Number of particles per batch
		
		active: int
			Number of active batches
		
		inactive: int
			Number of inactive batches
		
		geo: Geometry
			Problem geometry configuration
		
		tally_dx: float, cm
			Tally bin size to use
		
		tally_xmin: float, cm, optional
			Where to begin tallying.
			[Default: Geometry west edge]
		
		tally_xmax: float, cm, optional
			Where to stop tallying.
			[Default: Geometry east edge]
		
		save_to: str, optional
			Where to save results to
			[Default: None -> only print to stdout]
		"""
		self.procs = procs
		self.particles = particles
		self.active = active
		self.inactive = inactive
		self.geo = geo
		self.fission_bank = self._populate_fission_bank()
		if tally_xmin is None: tally_xmin = self.geo.min()
		if tally_xmax is None: tally_xmax = self.geo.max()
		self.flux_tally = monty.tally.LinearFluxHistogramTally(
			xmin=tally_xmin,
			xmax=tally_xmax,
			dx=tally_dx,
		)
		self.save_to = save_to
	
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
		update_sizes = np.ones(self.procs, dtype=int)
		update_sizes *= (bank_size//self.procs)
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
		particles_per_worker = np.ones(self.procs, dtype=int)
		particles_per_worker *= (self.particles // self.procs)
		particles_per_worker[0] += self.particles % self.procs
		worker_pool: list[monty.TransportWorker] = [None]*self.procs
		last_index = 0
		for i, ppw in enumerate(particles_per_worker):
			worker_bee = monty.TransportWorker(
				number=i,
				particle_range=range(last_index, last_index + ppw),
				geo=self.geo,
				flux_tally=self.flux_tally.clone()
			)
			last_index += ppw
			worker_pool[i] = worker_bee
		return worker_pool
	
	def _process(
			self,
			manager: mp.Manager,
			worker: monty.TransportWorker,
			active: bool,
	):
		params = {
			"manager": manager,
			"worker": worker,
			"active": active,
		}
		proc = mp.Process(
			target=self._run_batch,
			kwargs=params,
		)
		return proc
	
	def _run_batch(
			self,
			manager: mp.Manager,
			worker: monty.TransportWorker,
			active: bool
	):
		result = worker.batch(self.fission_bank, active=active)
		manager[worker.number] = result
	
	def run(self):
		"""Run the simulation and save the results"""
		worker_pool = self._partition()
		processes: list[mp.Process] = [None]*self.procs
		result_manager: dict[int, monty.TransportResult] = mp.Manager().dict()
		batch_dict = {False: self.inactive, True: self.active}
		keff = 0.0
		leakers = 0
		for is_active, num_batches in batch_dict.items():
			for batch in range(num_batches):
				for i, worker_bee in enumerate(worker_pool):
					proc = self._process(result_manager, worker_bee, active=is_active)
					proc.start()
					processes[i] = proc
				for proc in processes:
					proc.join()
				self._update_fission_bank(result_manager)
				if is_active:
					for result in result_manager.values():
						self.flux_tally.subsume_tally(result.flux_tally)
						print(f" ...keff: {result.keff:.5f}")
						keff += result.keff
						leakers += result.leakers
		# Some summary data
		total_particles = self.active*self.particles
		keff /= (self.active*self.procs)
		k_uncert = 1e5*keff*np.sqrt(total_particles - leakers)/total_particles
		leak_ratio = leakers/total_particles
		leak_uncert = np.sqrt(leakers)/(self.active*self.particles)
		flux_uncertainties = self.flux_tally.uncertainties
		percent_uncertainties = 100*flux_uncertainties/self.flux_tally.scores
		bin_bounds = np.concatenate((
			self.flux_tally.lower_bounds,
			np.array([self.flux_tally.xmax])
		))
		# Save the results
		if self.save_to:
			report_path = os.path.join(self.save_to, monty.filenames.REPORT)
			report = open(report_path, 'w')
			streams = (sys.stdout, report)
			np.savetxt(
				os.path.join(self.save_to, monty.filenames.FLUX_TAL),
				self.flux_tally.scores
			)
			np.savetxt(
				os.path.join(self.save_to, monty.filenames.FLUX_UNCERT),
				flux_uncertainties
			)
			summary_path = os.path.join(self.save_to, monty.filenames.SUMMARY)
			with open(summary_path, 'w') as f:
				print(f"keff:    {keff:.5f} +/- {k_uncert:.0f} pcm", file=f)
				print(f"Leakage: {leak_ratio:.2%} +/- {leak_uncert:.2%}", file=f)
			np.savetxt(
				os.path.join(self.save_to, monty.filenames.BINS),
				bin_bounds
			)
		else:
			streams = (sys.stdout,)
		for stream in streams:
			print("Flux tally:", file=stream)
			print(self.flux_tally.scores, file=stream)
			print("Flux uncertainty:", file=stream)
			print(flux_uncertainties, file=stream)
			print("Relative flux uncertainty (%):")
			print(percent_uncertainties)
			print(f"Final keff: {keff:.5f} +/- {k_uncert:.0f} pcm", file=stream)
			print(f"Leakage: {leak_ratio:.2%} +/- {leak_uncert:.2%}", file=stream)
		if self.save_to:
			report.close()
		last_width = self.geo.min()
		region_widths = []
		for width in self.geo.regions:
			new_width = last_width + width
			region_widths.append((last_width, new_width))
			last_width = new_width
		monty.plotter.plot_results(
			flux_score=self.flux_tally.scores,
			flux_uncertainty=flux_uncertainties,
			bins=bin_bounds,
			output_dir=self.save_to,
			region_widths=region_widths,
		)
	