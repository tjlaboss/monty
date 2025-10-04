"""
Plotter

Plotting tools
"""
import os.path
import typing
import numpy as np
import numpy.typing
import matplotlib.pyplot as plt
from monty import keys, filenames

T_arr = numpy.typing.NDArray[float]

plt.rcParams.update({'font.size': 20})

def plot_folder(
		config: typing.Mapping,
		output_dir: str,
):
	"""Plot results from disk.
	
	Paramters:
	----------
	config: Mapping
		The problem configuration
	
	output_dir: str
		The output directory from which to load the results
	"""
	region_widths = []
	width = 0
	for region in config[keys.GEOM][keys.REGIONS]:
		region_width = region[keys.REG_X]
		region_widths.append((width, width + region_width))
		width += region_width
	flux_score = np.loadtxt(os.path.join(output_dir, filenames.FLUX_TAL))
	flux_uncertainty = np.loadtxt(os.path.join(output_dir, filenames.FLUX_UNCERT))
	bins = np.loadtxt(os.path.join(output_dir, filenames.BINS))
	plot_results(
		flux_score=flux_score,
		flux_uncertainty=flux_uncertainty,
		bins=bins,
		output_dir=output_dir,
		region_widths=region_widths
	)


def plot_results(
		flux_score: T_arr,
		flux_uncertainty: T_arr,
		bins: T_arr,
		region_widths: typing.Iterable[typing.Tuple[float, float]],
		output_dir: str=None,
):
	"""Plot the actual results! They will be normalized.
	
	flux_score: array
		Raw flux tally
	
	flux_uncertainty: array
		Statistical uncertainty on the raw flux
	
	bins: array
		Bin boundaries
	
	region_widths: iterable of (int, int) tuples
		The defined regions in the problem, for color
	
	output_dir: str, optional
	    The folder to save the generated plot to.
	    If not provided, the plot will not be saved to file.
	    [Default: None]
	"""
	ax = plt.figure(figsize=[10, 7]).add_subplot()
	bin_volumes = np.diff(bins)
	xvals = (bins[:-1] + bins[1:]) / 2
	# Normalize uncertainties relatively
	norm_uncertainty = flux_uncertainty / flux_score
	# Normalize to volume
	yvals = flux_score/bin_volumes
	yvals /= yvals.mean()
	# Uncertainties above and below
	evals = norm_uncertainty*yvals
	# Background colors
	ymax = yvals.max()*1.1
	ymin = yvals.min()*0.9
	for xlimits in region_widths:
		ax.fill_between(xlimits, [ymin, ymin], [ymax, ymax], alpha=0.3)
	# Now for the real plot
	ax.errorbar(xvals, yvals, yerr=evals, fmt="k.-")
	
	ax.set_xlim([bins[0], bins[-1]])
	ax.set_ylim([ymin, ymax])
	ax.set_xlabel(r"$x$ (cm)")
	ax.set_ylabel(r"$\phi(x)$")
	
	plt.tight_layout()
	if output_dir:
		plt.savefig(os.path.join(output_dir, filenames.PLOT))
	plt.show()
