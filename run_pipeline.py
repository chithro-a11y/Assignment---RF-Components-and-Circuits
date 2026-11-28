"""
Master Workflow Script for 60-GHz LNA with RF ESD Protection
Paper: "Design and Analysis for a 60-GHz Low-Noise Amplifier With RF ESD Protection"
(Huang et al., IEEE Transactions on Microwave Theory and Techniques, 2009)

Workflow Steps:
1. Analytical and Equivalent Circuit Modeling of the Sixfold Meander Inductor (0.13-um CMOS)
2. S-Parameter Touchstone (.s2p) Generation for Co-Simulation
3. Ansys HFSS 3D EM Simulation Setup and Geometry Automation
4. RF ESD Shunt Protection Network S-Parameter Verification (50-75 GHz)
5. 3-Stage Cascode LNA Core Modeling and Noise Figure Co-Simulation
6. Human Body Model (HBM) ESD Stress Degradation Analysis (0 to 1.8 kV)
7. Publication-Quality Plot Generation Matching Paper Figures (Fig. 9, 11, 14, 15, 18)
"""

import os
import sys
import argparse
import numpy as np

# Ensure project path is accessible
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from config import TECH_PARAMS, ESD_PARAMS, LNA_PARAMS, HBM_STRESS_LEVELS, DATA_DIR, PLOTS_DIR
from meander_inductor_analytical import simulate_meander_inductor, write_touchstone_s2p
from esd_protection_network import simulate_esd_protection_network
from lna_core_circuit import simulate_lna
from hbm_stress_analysis import simulate_hbm_stress_degradation
from plot_paper_figures import generate_all_plots

def run_analytical_and_circuit_workflow():
    print("\n" + "=" * 75)
    print("STEP 1: Sixfold Meander Inductor Equivalent Circuit & Touchstone Generation")
    print("=" * 75)
    f_ghz, L_nH, Q, Zin, S = simulate_meander_inductor()
    s2p_file = os.path.join(DATA_DIR, "meander_inductor_60ghz.s2p")
    write_touchstone_s2p(s2p_file, f_ghz, S)
    
    idx_10 = np.argmin(np.abs(f_ghz - 10.0))
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    print(f"  [Inductor] Low-Frequency Inductance (10 GHz): {L_nH[idx_10]:.4f} nH (Target: ~0.45-0.46 nH)")
    print(f"  [Inductor] Operational Inductance (60 GHz):    {L_nH[idx_60]:.4f} nH")
    print(f"  [Inductor] Input Impedance at 60 GHz:          {Zin[idx_60].real:.1f} + j{Zin[idx_60].imag:.1f} Ohm")
    print(f"  [Inductor] Quality Factor Q at 60 GHz:         {Q[idx_60]:.2f}")

    print("\n" + "=" * 75)
    print("STEP 2: Shunt RF ESD Protection Network Simulation (Fig. 11 Verification)")
    print("=" * 75)
    f_esd, s11_esd, s21_esd, z_br, _, _ = simulate_esd_protection_network()
    
    # Check 50-75 GHz insertion loss and return loss
    mask_band = (f_esd >= 50.0) & (f_esd <= 75.0)
    max_il = -np.min(s21_esd[mask_band])
    min_rl = -np.max(s11_esd[mask_band])
    idx_60_esd = np.argmin(np.abs(f_esd - 60.0))
    
    print(f"  [Fig. 11] Operating Band: 50 GHz to 75 GHz")
    print(f"  [Fig. 11] Max Insertion Loss:  {max_il:.2f} dB (Paper Specification: < 2.0 dB) -> {'[PASS]' if max_il < 2.0 else '[FAIL]'}")
    print(f"  [Fig. 11] Min Return Loss:     {min_rl:.2f} dB (Paper Specification: > 10.0 dB) -> {'[PASS]' if min_rl > 10.0 else '[FAIL]'}")
    print(f"  [Fig. 11] At 60 GHz:           |S21| = {s21_esd[idx_60_esd]:.2f} dB, |S11| = {s11_esd[idx_60_esd]:.2f} dB")
    print(f"  [Fig. 11] ESD Shunt Impedance: |Z_branch| = {np.abs(z_br[idx_60_esd]):.1f} Ohm (Impedance Isolation Active)")

    print("\n" + "=" * 75)
    print("STEP 3: 3-Stage Cascode 60-GHz LNA Simulation (Unprotected vs. Protected)")
    print("=" * 75)
    res_lna = simulate_lna()
    f_lna = res_lna["freqs_GHz"]
    idx_58 = np.argmin(np.abs(f_lna - 58.0))
    idx_60_lna = np.argmin(np.abs(f_lna - 60.0))
    
    u_gain_58 = res_lna["unprotected"]["S21_dB"][idx_58]
    u_gain_60 = res_lna["unprotected"]["S21_dB"][idx_60_lna]
    u_nf_60   = res_lna["unprotected"]["NF_dB"][idx_60_lna]
    p_gain_60 = res_lna["esd_protected"]["S21_dB"][idx_60_lna]
    p_nf_60   = res_lna["esd_protected"]["NF_dB"][idx_60_lna]
    
    print("  [Unprotected LNA]:")
    print(f"    Peak Gain (58 GHz):          {u_gain_58:.2f} dB (Paper Target: 20.2 dB) -> {'[PASS]' if abs(u_gain_58 - 20.2) < 0.5 else '[CHECK]'}")
    print(f"    Gain at 60 GHz:              {u_gain_60:.2f} dB (Paper Target: ~20.0 dB)")
    print(f"    Min Noise Figure (60 GHz):   {u_nf_60:.2f} dB (Paper Target: 7.2 dB)   -> {'[PASS]' if abs(u_nf_60 - 7.2) < 0.3 else '[CHECK]'}")
    
    print("  [ESD-Protected LNA]:")
    print(f"    Peak Gain (60 GHz):          {p_gain_60:.2f} dB (Paper Target: 20.4 dB) -> {'[PASS]' if abs(p_gain_60 - 20.4) < 0.5 else '[CHECK]'}")
    print(f"    Min Noise Figure (60 GHz):   {p_nf_60:.2f} dB (Paper Target: 8.6-8.7 dB)-> {'[PASS]' if 8.4 <= p_nf_60 <= 8.9 else '[CHECK]'}")
    print(f"    Noise Figure Penalty:        {p_nf_60 - u_nf_60:.2f} dB (Negligible penalty for >1.5 kV HBM ESD protection)")

    print("\n" + "=" * 75)
    print("STEP 4: HBM ESD Stress Performance Degradation Analysis (Fig. 18)")
    print("=" * 75)
    f_hbm, hbm_res = simulate_hbm_stress_degradation()
    idx_60_hbm = np.argmin(np.abs(f_hbm - 60.0))
    for v_kv, data in hbm_res.items():
        g_val = data["S21_dB"][idx_60_hbm]
        print(f"    {data['label']:22s} at 60 GHz: Gain = {g_val:6.2f} dB | Status: {data['status']}")

    print("\n" + "=" * 75)
    print("STEP 5: Generating High-Resolution Publication Plots")
    print("=" * 75)
    generate_all_plots()

def run_aedt_hfss_step(solve=False):
    print("\n" + "=" * 75)
    print("Executing Ansys HFSS 3D EM Automation Step...")
    print("=" * 75)
    from meander_inductor_hfss import build_and_setup_hfss_meander
    app = build_and_setup_hfss_meander(non_graphical=True, run_simulation=solve)
    app.release_desktop(close_projects=False, close_desktop=True)
    print("HFSS 3D EM model setup completed.")

def main():
    parser = argparse.ArgumentParser(description="60-GHz LNA with RF ESD Protection Simulation Pipeline")
    parser.add_argument("--all", action="store_true", help="Execute complete workflow including AEDT HFSS model creation and plot generation")
    parser.add_argument("--plots-only", action="store_true", help="Generate all high-resolution figures from the paper")
    parser.add_argument("--build-hfss", action="store_true", help="Build/update 3D HFSS project in Ansys Electronics Desktop")
    parser.add_argument("--solve-hfss", action="store_true", help="Run full EM solve in Ansys HFSS")
    
    args = parser.parse_args()
    
    if args.plots_only:
        generate_all_plots()
    elif args.build_hfss or args.solve_hfss:
        run_aedt_hfss_step(solve=args.solve_hfss)
    else:
        # Default or --all
        run_analytical_and_circuit_workflow()
        if args.all:
            run_aedt_hfss_step(solve=False)

if __name__ == "__main__":
    main()
