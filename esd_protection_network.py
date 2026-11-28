"""
RF ESD Protection Network Simulation (Impedance Isolation Structure)
Reference: Huang et al., "Design and Analysis for a 60-GHz Low-Noise Amplifier
With RF ESD Protection", IEEE T-MTT 2009 (Sections 0.1.3, 0.1.4, Fig. 11)
"""

import os
import sys
import numpy as np

# Ensure local imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import ESD_PARAMS, DATA_DIR
from meander_inductor_analytical import simulate_meander_inductor, abcd_to_s

def simulate_esd_protection_network(freqs_Hz=None):
    """
    Simulates the 2-port shunt RF ESD protection network:
    Port 1: RF Input (from Pad)
    Port 2: RF Output (to LNA input matching network)
    Shunt Branch: Sixfold meander inductor loaded by SCR clamp (C_ESD = 0.35 pF).

    Returns:
        freqs_GHz: frequency array (0.5 to 100 GHz)
        S11_dB: Return loss in dB (|S11|)
        S21_dB: Insertion loss in dB (|S21|)
        Z_branch: Complex impedance of the shunt ESD branch looking from through-line
    """
    if freqs_Hz is None:
        freqs_Hz = np.linspace(0.5e9, 100e9, 300)
        
    p_esd = ESD_PARAMS["esd_clamp"]
    C_esd = p_esd["C_ESD_pF"] * 1e-12    # 0.35 pF
    R_esd_series = 1.0                   # SCR internal parasitic series resistance
    z0 = 50.0
    
    # Get inductor 2-port parameters
    f_ghz, _, _, _, S_ind = simulate_meander_inductor(freqs_Hz)
    
    N = len(freqs_Hz)
    S11_dB = np.zeros(N)
    S21_dB = np.zeros(N)
    S11_cplx = np.zeros(N, dtype=complex)
    S21_cplx = np.zeros(N, dtype=complex)
    Z_branch = np.zeros(N, dtype=complex)
    
    for idx, f in enumerate(freqs_Hz):
        omega = 2.0 * np.pi * f
        
        # Inductor 2-port S to ABCD
        s11 = S_ind[idx, 0, 0]
        s12 = S_ind[idx, 0, 1]
        s21 = S_ind[idx, 1, 0]
        s22 = S_ind[idx, 1, 1]
        
        denom = 2.0 * s21
        A = ((1.0 + s11) * (1.0 - s22) + s12 * s21) / denom
        B = z0 * ((1.0 + s11) * (1.0 + s22) - s12 * s21) / denom
        C = (1.0 / z0) * ((1.0 - s11) * (1.0 - s22) - s12 * s21) / denom
        D = ((1.0 - s11) * (1.0 + s22) + s12 * s21) / denom
        
        # Load impedance at Port 2 of the inductor (SCR device):
        # SCR acts as C_ESD (0.35 pF) with small series resistance
        Z_L = R_esd_series + 1.0 / (1j * omega * C_esd)
        
        # Input impedance seen looking into the meander inductor with SCR load:
        # Z_in = (A*ZL + B) / (C*ZL + D)
        Z_in = (A * Z_L + B) / (C * Z_L + D)
        Z_branch[idx] = Z_in
        
        # The ESD structure sits as a shunt branch across a 50-Ohm through transmission line:
        # Y_shunt = 1 / Z_in
        # S21 = 2*Z_in / (2*Z_in + Z0)
        # S11 = -Z0 / (2*Z_in + Z0)
        s21_val = (2.0 * Z_in) / (2.0 * Z_in + z0)
        s11_val = (-z0) / (2.0 * Z_in + z0)
        
        S21_cplx[idx] = s21_val
        S11_cplx[idx] = s11_val
        
        S21_dB[idx] = 20.0 * np.log10(max(np.abs(s21_val), 1e-9))
        S11_dB[idx] = 20.0 * np.log10(max(np.abs(s11_val), 1e-9))
        
    return f_ghz, S11_dB, S21_dB, Z_branch, S11_cplx, S21_cplx

if __name__ == "__main__":
    f_ghz, s11_db, s21_db, z_br, _, _ = simulate_esd_protection_network()
    
    # Validation against Fig. 11 specs:
    # 50-75 GHz insertion loss < 2 dB and return loss > 10 dB (|S11| < -10 dB)
    mask_band = (f_ghz >= 50.0) & (f_ghz <= 75.0)
    max_il = -np.min(s21_db[mask_band])
    min_rl = -np.max(s11_db[mask_band])
    
    print(f"Fig. 11 Verification across 50-75 GHz:")
    print(f"  Maximum Insertion Loss: {max_il:.2f} dB (Specification: < 2.0 dB) -> {'PASS' if max_il < 2.0 else 'FAIL'}")
    print(f"  Minimum Return Loss:    {min_rl:.2f} dB (Specification: > 10.0 dB) -> {'PASS' if min_rl > 10.0 else 'FAIL'}")
    
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    print(f"  At 60 GHz: |S21| = {s21_db[idx_60]:.2f} dB, |S11| = {s11_db[idx_60]:.2f} dB, |Z_ESD| = {np.abs(z_br[idx_60]):.1f} Ohm")
