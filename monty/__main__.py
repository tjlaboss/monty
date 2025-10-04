"""
Main module

This is executed when the user runs
python -m monty
"""

import monty
import argparse
import time
import os
from multiprocessing import cpu_count


def get_arguments():
	ap = argparse.ArgumentParser(
		description="Monty is a simple Python-based particle transport solver."
	)
	ap.add_argument(
		"input",
		help="Input YAML file"
	)
	ap.add_argument(
		'-o', "--output",
		default=".",
		help="Output directory to write results to"
	)
	default_count = cpu_count() // 2
	ap.add_argument(
		'-n', "--nprocs",
		default=default_count,
		type=int,
		help=f"Number of processes to use. [Default: {default_count}]"
	)
	return ap.parse_args()

def set_random_seed(seed):
	"""Ensure reproducible results on my machine"""
	if seed is None:
		return
	from random import seed as pyseed
	from numpy.random import seed as npseed
	pyseed(seed)
	npseed(seed)


def main():
	args = get_arguments()
	os.makedirs(args.output, exist_ok=True)
	cfg = monty.load_input_file(args.input)
	mats = monty.MaterialMapping(cfg[monty.keys.MATS])
	geom = monty.Geometry(cfg[monty.keys.GEOM], mats)
	settings = cfg[monty.keys.SETTINGS]
	set_random_seed(cfg.get(monty.keys.SEED))
	processor = monty.Multiprocessor(
		procs=args.nprocs,
		particles=settings[monty.keys.NPARTICLES],
		active=settings[monty.keys.NACTIVE],
		inactive=settings[monty.keys.NINACTIVE],
		tally_dx=cfg[monty.keys.TALS][monty.keys.TAL_RES],
		geo=geom,
		save_to=args.output
	)
	print("Processing...")
	tick = time.time()
	processor.run()
	tock = time.time()
	print(f"...Done in {tock - tick:.0f} seconds.")


if __name__ == "__main__":
	exit(main())
