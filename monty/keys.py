"""
Keys

Avoid magic strings by using constants
"""

RX_A = "absorption"
RX_S = "scatter"

# YAML config
# Geometry block
GEOM = "geometry"
BOUND_W = "w_boundary"
BOUND_E = "e_boundary"
REGIONS = "regions"
REG_NAME = "name"
REG_MAT = "material"
REG_X = "width"
BC_VACUUM = "vacuum"
BC_REFLECT = "reflective"
BC_PERIODIC = "periodic"
# Materials block
MATS = "materials"
SIGMA_A = "SigmaA"
SIGMA_S = "SigmaS"
NU_SIGMA_F = "nuSigmaF"
# Tallies block
TALS = "TALLIES"
TAL_TYPE = "type"
TAL_RES = "dx"
TAL_RANGE = "range"
TAL_OP = "operator"
OP_COLL = "collision"
OP_TRACK = "tracklength"
TAL_OPERATORS = (OP_COLL, OP_TRACK)
FLUX_TYPE = "flux"
K_TYPE = "eigenvalue"
TAL_TYPES = (FLUX_TYPE, K_TYPE)
# Settings block
SETTINGS = "execution"
NPROCS = "procs"
NPARTICLES = "particles"
NACTIVE = "active_batches"
NINACTIVE = "inactive_batches"
