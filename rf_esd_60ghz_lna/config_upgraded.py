"""
Configuration & Parameters for UPGRADED 60-GHz LNA with RF ESD Protection
Features 4 key engineering upgrades over Huang et al. (IEEE T-MTT 2009):
1. 45-degree chamfered M7+M8 meander inductor with Optimetrics parameterization.
2. Merged ESD + Stage-1 input TFMS matching block (eliminating standalone 180-um line).
3. Parasitic-aware noise match with inductive source degeneration (Ls = 28 pH).
4. Process corner and Monte Carlo sensitivity analysis (etch bias, tox, sigma_sub, TT/FF/SS).
"""

import os
import numpy as np

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
PLOTS_DIR = os.path.join(PROJECT_DIR, "plots")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

# 1. UPGRADED Process & Metal Stackup (0.13-um 1P8M CMOS)
TECH_UPGRADED = {
    "node": "0.13-um CMOS",
    "metal_layers": 8,
    "substrate": {
        "material": "silicon",
        "thickness_um": 250.0,
        "eps_r": 11.9,
        "conductivity_nominal_S_m": 10.0,
        "conductivity_min_S_m": 8.0,
        "conductivity_max_S_m": 15.0,
    },
    "dielectric": {
        "material": "silicon_dioxide",
        "thickness_nominal_um": 10.0,
        "thickness_tolerance_percent": 10.0, # +/- 1.0 um
        "eps_r": 4.0,
        "loss_tangent": 0.001,
    },
    "metals": {
        "M8_top_thick_um": 3.3,
        "M7_thick_um": 0.9,
        "M7_M8_stacked": True,        # Parallel stack via continuous Via7 matrix
        "cond_copper_S_m": 5.8e7,
        "etch_bias_3sigma_um": 0.3,    # +/- 0.3 um trace width tolerance
    }
}

# 2. UPGRADED Meander Inductor Geometry & Optimetrics Parameters
MEANDER_UPGRADED = {
    "nominal": {
        "W_trace_um": 7.5,           # Upgraded from 6.0 um to reduce Rs and current crowding
        "S_spacing_um": 14.0,        # Optimized pitch to minimize inter-turn capacitance
        "L_rung_um": 120.0,          # Rung length
        "num_folds": 6,
        "corner_type": "45_deg_chamfer",
        "chamfer_ratio": 0.55,       # 55% miter to minimize reflection & current density
        "chamfer_length_um": 5.8,
        "footprint_x_um": 145.0,     # Compact footprint
        "footprint_y_um": 125.0,
        "omit_M1_ground": True,      # Retained to minimize parasitic capacitance
    },
    "optimetrics_ranges": {
        "W_trace_um": (5.0, 9.0, 0.5),
        "S_spacing_um": (10.0, 18.0, 1.0),
        "L_rung_um": (105.0, 135.0, 2.5),
        "chamfer_ratio": (0.40, 0.70, 0.05),
    },
    # Equivalent circuit parameters extracted after 45-deg chamfering & M7+M8 stack
    "equivalent_circuit": {
        "L_m_per_fold_nH": 0.071,     # Slight reduction from 0.075 nH due to chamfering
        "C_m_per_fold_fF": 3.2,       # Reduced from 4.0 fF due to wider spacing & chamfers
        "C_sub_per_fold_fF": 7.4,     # Reduced from 8.0 fF
        "R_sub_per_fold_Ohm": 680.0,  # Improved substrate isolation
        "R_series_per_fold_Ohm": 0.26,# Reduced from 0.42 Ohm due to M7+M8 stack & chamfers
    },
    "esd_clamp_scr": {
        "C_ESD_pF": 0.35,            # Baseline SCR capacitance (0.35 pF)
        "R_on_Ohm": 2.2,
        "HBM_level_kV": 6.5,
    }
}

# 3. UPGRADED 3-Stage Cascode LNA Core with Parasitics & Source Degeneration
LNA_UPGRADED = {
    "V_DD_V": 2.4,
    "I_total_mA": 27.0,
    "P_DC_mW": 64.8,
    
    # Stage 1 Common-Source FET (36 um, 18 fingers x 2 um)
    "stage1_CS": {
        "W_total_um": 36.0,
        "num_fingers": 18,
        "L_gate_um": 0.13,
        "gm_mS": 39.5,
        "Cgs_fF": 28.5,
        "Cgd_fF": 6.8,
        "Cds_fF": 11.5,
        "Rds_Ohm": 290.0,
        "Rg_finger_Ohm": 1.75,       # Layout gate resistance (double-sided contacts)
        "Ls_degeneration_pH": 28.0,  # Optimal inductive source degeneration
        "Rs_degen_line_Ohm": 0.15,
    },
    
    # Stage 1 Common-Gate FET (72 um, 36 fingers x 2 um)
    "stage1_CG": {
        "W_total_um": 72.0,
        "num_fingers": 36,
        "L_gate_um": 0.13,
        "gm_mS": 58.0,
        "Cgs_fF": 46.0,
        "Cgd_fF": 10.5,
        "Cds_fF": 17.5,
        "Rds_Ohm": 210.0,
        "Rg_finger_Ohm": 1.10,
    },
    
    # Layout Interconnect & Passives Parasitics
    "passives_parasitics": {
        "mim_cap_esr_Ohm": 0.45,     # MIM capacitor equivalent series resistance
        "ground_via_inductance_pH": 8.0,
        "pad_capacitance_fF": 14.0,  # Low-C RF pad with deep shield
    },
    
    # Joint Matching Network (Merged ESD + Input Match)
    "joint_input_matching": {
        "eliminate_standalone_180um_line": True,
        "saved_insertion_loss_dB": 0.45,  # Saved directly ahead of LNA gate
        "series_tfms_length_um": 72.0,    # Compact series line merging directly to gate
        "shunt_stub_length_um": 45.0,
    },
    
    # Performance Targets
    "targets": {
        "gain_55_63GHz_min_dB": 20.0,
        "peak_gain_dB": 20.8,
        "peak_gain_freq_GHz": 60.0,
        "target_protected_NF_dB": 7.55,   # Down from paper's 8.65-8.70 dB!
        "unprotected_NF_dB": 7.20,
        "S11_at_60GHz_dB": -15.5,
        "S22_at_60GHz_dB": -14.8,
    }
}

# 4. Monte Carlo & Process Corners
PROCESS_CORNERS = {
    "TT": {"gm_mult": 1.00, "Cgs_mult": 1.00, "NF_offset_dB": 0.00, "gain_offset_dB": 0.0},
    "FF": {"gm_mult": 1.12, "Cgs_mult": 0.92, "NF_offset_dB": -0.22, "gain_offset_dB": +1.1},
    "SS": {"gm_mult": 0.88, "Cgs_mult": 1.08, "NF_offset_dB": +0.28, "gain_offset_dB": -1.3},
}
