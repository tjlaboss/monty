"""
Tally

Various tallies (probably just one)
"""
import abc
import numpy as np
from numpy.typing import NDArray
from monty import keys


class Tally(abc.ABC):
	# noinspection PyTypeChecker
	@abc.abstractmethod
	def __init__(self):
		self._nbins: int = 0
		self._scores: NDArray[int] = None
		self._lower_bounds: NDArray[float] = None
	
	@property
	def nbins(self) -> int:
		return self._nbins
	
	@property
	def scores(self) -> NDArray[int]:
		return self._scores
	
	@property
	def lower_bounds(self) -> NDArray[float]:
		return self._lower_bounds

	@abc.abstractmethod
	def clone(self) -> "Tally":
		pass
	
	@property
	def uncertainties(self):
		"""Uncertainties using Poisson statistics."""
		return np.sqrt(self._scores)


class LinearFluxHistogramTally(Tally):
	def __init__(
			self,
			xmin: float,
			xmax: float,
			dx: float,
	):
		self._xmin = xmin
		self._xmax = xmax
		self._dx = dx
		self._lower_bounds = np.arange(xmin, xmax, dx)
		self._nbins = len(self._lower_bounds)
		self._scores = np.zeros(self._nbins)
	
	@property
	def xmin(self):
		return self._xmin
	
	@property
	def xmax(self):
		return self._xmax
	
	@classmethod
	def fromConfig(cls, cfg) -> "LinearFluxHistogramTally":
		xmin, xmax = cfg[keys.TAL_RANGE]
		tally = cls(
			xmin=xmin,
			xmax=xmax,
			dx=cfg[keys.TAL_RES],
		)
		return tally
	
	def clone(self) -> "LinearFluxHistogramTally":
		"""Make a fresh tally just like this one."""
		TallyClass = self.__class__
		new_tally = TallyClass(
			xmin=self._xmin,
			xmax=self._xmax,
			dx=self._dx
		)
		return new_tally
	
	def score_flux(
			self,
			x: float,
	):
		"""Put the flux in the right bin
		
		This should consider particle weight, but it doesn't,
		because this project is easier with unity weight everywhere.
		
		Parameters:
		-----------
		x: float, cm
			x-coordinate of the particle
		"""
		if not self._xmin <= x <= self._xmax:
			return
		i = self._lower_bounds.searchsorted(x, side="right") - 1
		self._scores[i] += 1
	
	def subsume_tally(
			self,
			other_tally: "LinearFluxHistogramTally",
	):
		assert self._nbins == other_tally.nbins, \
			"Two tallies must have the same number of bins to be merged."
		assert all(self._lower_bounds == other_tally.lower_bounds), \
			"Two tallies must have the same bin boundaries to be merged."
		assert isinstance(other_tally, type(self)), \
			"Two tallies must be of the same type to be merged."
		self._scores += other_tally.scores
