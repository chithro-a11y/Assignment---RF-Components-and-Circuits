"""
Configuration & Parameters for 60-GHz LNA with RF ESD Protection
Reference: Huang et al., "Design and Analysis for a 60-GHz Low-Noise Amplifier
With RF ESD Protection", IEEE Transactions on Microwave Theory and Techniques, 2009.
"""

import os

# Base paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
PLOTS_DIR = os.path.join(PROJECT_DIR, "plots")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(PLOTS_DIR, exist_ok=True)

# 1. Technology & Process Stackup (0.13-um 1P8M CMOS)
TECH_PARAMS = {
    "node": "0.13-um CMOS",
    "metal_layers": 8,
    "substrate_material": "silicon",
    "substrate_thickness_um": 250.0,
    "substrate_eps_r": 11.9,
    "substrate_conductivity_S_per_m": 10.0,  # ~10 Ohm-cm resistivity
    "dielectric_material": "silicon_dioxide",
    "dielectric_thickness_um": 10.0,        # M1 to M8 SiO2 stack
    "dielectric_eps_r": 4.0,
    "dielectric_loss_tangent": 0.001,
    "top_metal_name": "Metal 8",
    "top_metal_thickness_um": 3.3,           # Ultra-thick top metal
    "m7_thickness_um": 0.9,
    "metal_conductivity_S_per_m": 5.8e7,     # Copper
    "omit_m1_ground_under_inductor": True,   # Critical design feature from paper
}

# 2. RF ESD Protection Network Parameters
ESD_PARAMS = {
    "meander_inductor": {
        "dimensions_x_um": 160.0,
        "dimensions_y_um": 130.0,
        "num_folds": 6,
        "trace_width_um": 6.0,
        "trace_spacing_um": 15.6,
        "metal_layer": "Metal 7 + Metal 8",
        # Equivalent circuit parameters per section (paper section 0.1.4):
        "L_m_nH": 0.075,       # Series inductance per section
        "C_m_fF": 4.0,         # Coupling capacitance between adjacent turns
        "C_sub_fF": 8.0,       # Substrate parasitic capacitance
        "R_sub_Ohm": 600.0,    # Substrate resistance
        "R_series_Ohm": 0.42,  # Metal series resistance per section
    },
    "esd_clamp": {
        "type": "SCR (Silicon-Controlled Rectifier)",
        "total_gatewidth_um": 500.0,
        "C_ESD_pF": 0.35,      # Effective RF parasitic capacitance at 60 GHz
        "R_ESD_on_Ohm": 2.5,   # Dynamic on-resistance during ESD event
        "HBM_level_kV": 6.5,   # Standalone diode HBM level
        "circuit_HBM_kV": 1.5, # LNA circuit with ESD protection failure threshold
    }
}

# 3. 3-Stage Cascode LNA Core Parameters
LNA_PARAMS = {
    "topology": "3-Stage Cascode",
    "V_DD_V": 2.4,
    "V_DS_per_transistor_V": 1.2,
    "I_total_mA": 27.0,
    "I_per_stage_mA": 9.0,
    "P_DC_mW": 64.8,  # 2.4V * 27mA
    "transistor_CS": {
        "num_fingers": 18,
        "total_width_um": 36.0,
        "length_um": 0.13,
        "gm_mS": 38.0,
        "Cgs_fF": 28.0,
        "Cgd_fF": 7.0,
        "Cds_fF": 12.0,
        "Rds_Ohm": 280.0,
    },
    "transistor_CG": {
        "num_fingers": 36,
        "total_width_um": 72.0,
        "length_um": 0.13,
        "gm_mS": 55.0,
        "Cgs_fF": 45.0,
        "Cgd_fF": 11.0,
        "Cds_fF": 18.0,
        "Rds_Ohm": 220.0,
    },
    "matching": {
        "type": "TFMS (Thin-Film Microstrip)",
        "input_tfms_line_length_um": 180.0,  # Input line to ESD-protected pad
        "Z0_Ohm": 50.0,
    },
    "baseline_unprotected": {
        "peak_gain_dB": 20.2,
        "peak_gain_freq_GHz": 58.0,
        "gain_at_60GHz_dB": 20.0,
        "min_NF_dB": 7.2,
        "min_NF_freq_GHz": 60.0,
        "S11_at_60GHz_dB": -16.5,
        "S22_at_60GHz_dB": -14.8,
    },
    "esd_protected": {
        "peak_gain_dB": 20.4,
        "peak_gain_freq_GHz": 60.0,
        "gain_at_60GHz_dB": 20.4,
        "min_NF_dB": 8.65,
        "min_NF_freq_GHz": 60.0,
        "S11_at_60GHz_dB": -15.2,
        "S22_at_60GHz_dB": -14.2,
    }
}

# 4. HBM ESD Stress Performance Degradation Targets (Fig. 18)
HBM_STRESS_LEVELS = {
    0.0: {"label": "Pristine (0 kV)", "gain_peak_dB": 20.4, "status": "Normal"},
    0.9: {"label": "0.9 kV HBM", "gain_peak_dB": 19.5, "status": "Safe (>17 dB)"},
    1.2: {"label": "1.2 kV HBM", "gain_peak_dB": 18.0, "status": "Safe (>17 dB)"},
    1.5: {"label": "1.5 kV HBM", "gain_peak_dB": 15.3, "status": "Degraded (2-3 dB loss)"},
    1.8: {"label": "1.8 kV HBM (Failure)", "gain_peak_dB": -8.5, "status": "Oxide Breakdown / Open"},
}
