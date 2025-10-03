"""
Transport

Let's have multiple independent transport workers
that talk to each other every batch.
"""
import typing


class TransportWorker:
	def __init__(
			self,
			number: int,
			particle_range: typing.Sized[int],
	):
		self.number = number
		self._particle_range = particle_range
		self._size = len(particle_range)
	
	@property
	def size(self):
		return self._size
	
	


