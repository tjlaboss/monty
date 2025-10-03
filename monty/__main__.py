"""
Main module

This is executed when the user runs
python -m monty
"""

import argparse


def get_arguments():
	ap = argparse.ArgumentParser()
	return ap.parse_args()


def main():
	args = get_arguments()


if __name__ == "__main__":
	exit(main())
