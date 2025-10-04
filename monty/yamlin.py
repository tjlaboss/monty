"""
YAML in

YAML reading
"""
import typing

try:
	from ruamel import yaml
	PARSER = "ruamel"
except ModuleNotFoundError:
	import yaml
	PARSER = "PyYaml"


def _ruamel_load_input_file(stream: typing.TextIO) -> typing.Mapping:
	y = yaml.YAML(typ="safe")
	return y.load(stream)


def _pyyaml_load_input_file(stream: typing.TextIO) -> typing.Mapping:
	return yaml.safe_load(stream)


def load_input_file(fpath: str) -> typing.Mapping:
	"""Load the YAML input file using the appropriate engine.
	
	Parameters:
	-----------
	fpath: str
		Path to the YAML input file to load.
	
	Returns:
	--------
	data: Mapping
		The input file configuration
	"""
	with open(fpath, 'r') as f:
		if PARSER == "ruamel":
			data = _ruamel_load_input_file(f)
		else:
			data = _pyyaml_load_input_file(f)
	return data
