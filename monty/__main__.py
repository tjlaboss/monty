"""
Main module

This is executed when the user runs
python -m monty
"""

import argparse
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


def main():
	args = get_arguments()


if __name__ == "__main__":
	exit(main())
