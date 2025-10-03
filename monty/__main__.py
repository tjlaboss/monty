"""
Main module

This is executed when the user runs
python -m monty
"""

import argparse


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
	return ap.parse_args()


def main():
	args = get_arguments()


if __name__ == "__main__":
	exit(main())
