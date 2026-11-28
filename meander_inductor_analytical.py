"""
Equivalent Circuit and Analytical Model of the Sixfold Meander Inductor
Reference: Huang et al., "Design and Analysis for a 60-GHz Low-Noise Amplifier
With RF ESD Protection", IEEE T-MTT 2009 (Sections 0.1.3, 0.1.4, Fig. 9)
"""

import os
import numpy as np
from config import ESD_PARAMS, DATA_DIR

def abcd_to_s(abcd, z0=50.0):
    """Convert 2x2 ABCD matrix to 2x2 S-parameter matrix normalized to z0."""
    A = abcd[0, 0]
    B = abcd[0, 1]
    C = abcd[1, 0]
    D = abcd[1, 1]
    
    denom = A + B / z0 + C * z0 + D
    s11 = (A + B / z0 - C * z0 - D) / denom
    s12 = 2.0 * (A * D - B * C) / denom
    s21 = 2.0 / denom
    s22 = (-A + B / z0 - C * z0 + D) / denom
    
    return np.array([[s11, s12], [s21, s22]])

def abcd_to_z(abcd):
    """Convert 2x2 ABCD matrix to 2x2 Z-parameter matrix."""
    A = abcd[0, 0]
    B = abcd[0, 1]
    C = abcd[1, 0]
    D = abcd[1, 1]
    
    z11 = A / C
    z12 = (A * D - B * C) / C
    z21 = 1.0 / C
    z22 = D / C
    return np.array([[z11, z12], [z21, z22]])

def simulate_meander_inductor(freqs_Hz=None):
    """
    Simulates the 6-stage distributed meander inductor network across frequency.
    Returns:
        freqs_GHz: frequency array in GHz
        L_ext_nH: extracted inductance vs frequency
        Q_factor: quality factor vs frequency
        Z_in: complex input impedance vs frequency (Port 2 shorted)
        S_params: (N, 2, 2) S-parameter tensor (50 Ohm reference)
    """
    if freqs_Hz is None:
        # 0.5 GHz to 100 GHz (200 points)
        freqs_Hz = np.linspace(0.5e9, 100e9, 200)
        
    p = ESD_PARAMS["meander_inductor"]
    L_m = p["L_m_nH"] * 1e-9       # 0.075 nH
    C_m = p["C_m_fF"] * 1e-15       # 4 fF
    C_sub = p["C_sub_fF"] * 1e-15   # 8 fF
    R_sub = p["R_sub_Ohm"]          # 600 Ohm
    R_s0 = p["R_series_Ohm"]        # 0.42 Ohm per section
    num_folds = p["num_folds"]      # 6 folds
    
    N = len(freqs_Hz)
    L_ext_nH = np.zeros(N)
    Q_factor = np.zeros(N)
    Z_in = np.zeros(N, dtype=complex)
    S_params = np.zeros((N, 2, 2), dtype=complex)
    Z_params = np.zeros((N, 2, 2), dtype=complex)
    
    for idx, f in enumerate(freqs_Hz):
        omega = 2.0 * np.pi * f
        
        # Skin effect on metal trace resistance: Rs(f) = Rs0 * (1 + sqrt(f / f_skin))
        f_skin = 15e9
        R_s = R_s0 * (1.0 + 0.35 * np.sqrt(f / f_skin))
        
        # Series branch of one fold (turn): L_m in parallel with coupling C_m
        # Z_series = (R_s + j*omega*L_m) || (1 / j*omega*C_m)
        Z_ind = R_s + 1j * omega * L_m
        Y_cap = 1j * omega * C_m
        Z_series = Z_ind / (1.0 + Z_ind * Y_cap)
        
        # Substrate shunt admittance: C_sub in series with R_sub
        # Z_sub = R_sub + 1 / (j*omega*C_sub)
        Z_sub_branch = R_sub + 1.0 / (1j * omega * C_sub)
        Y_shunt = 1.0 / Z_sub_branch
        
        # ABCD matrix of a single symmetric Pi-section:
        # [1, 0; Y_shunt/2, 1] * [1, Z_series; 0, 1] * [1, 0; Y_shunt/2, 1]
        M_shunt_half = np.array([[1.0, 0.0], [Y_shunt / 2.0, 1.0]], dtype=complex)
        M_series = np.array([[1.0, Z_series], [0.0, 1.0]], dtype=complex)
        M_sec = M_shunt_half @ M_series @ M_shunt_half
        
        # Total ABCD matrix for 6 folds
        M_total = np.eye(2, dtype=complex)
        for _ in range(num_folds):
            M_total = M_total @ M_sec
            
        # S and Z parameters
        S_mat = abcd_to_s(M_total, z0=50.0)
        Z_mat = abcd_to_z(M_total)
        S_params[idx] = S_mat
        Z_params[idx] = Z_mat
        
        # 1-Port input impedance with Port 2 shorted (RF ground):
        # V1 = B*I2, I1 = D*I2 => Z_in = B / D = Z11 - (Z12*Z21)/Z22
        z_in_val = M_total[0, 1] / M_total[1, 1]
        Z_in[idx] = z_in_val
        
        # Extracted Inductance L(f) = Im(Z_in) / omega
        L_ext_nH[idx] = (z_in_val.imag / omega) * 1e9
        
        # Q-factor = Im(Z_in) / Re(Z_in)
        Q_factor[idx] = z_in_val.imag / max(z_in_val.real, 1e-6)

    freqs_GHz = freqs_Hz / 1e9
    return freqs_GHz, L_ext_nH, Q_factor, Z_in, S_params

def write_touchstone_s2p(filepath, freqs_GHz, s_params, z0=50.0):
    """Write 2-port S-parameters to standard Touchstone .s2p format."""
    with open(filepath, "w") as fp:
        fp.write("! 60-GHz RF ESD Sixfold Meander Inductor Touchstone S2P\n")
        fp.write("! Paper: Huang et al., IEEE T-MTT 2009\n")
        fp.write(f"# GHZ S RI R {z0}\n")
        for i, f in enumerate(freqs_GHz):
            s11 = s_params[i, 0, 0]
            s21 = s_params[i, 1, 0]
            s12 = s_params[i, 0, 1]
            s22 = s_params[i, 1, 1]
            fp.write(f"{f:12.6f} {s11.real:12.6e} {s11.imag:12.6e} "
                     f"{s21.real:12.6e} {s21.imag:12.6e} "
                     f"{s12.real:12.6e} {s12.imag:12.6e} "
                     f"{s22.real:12.6e} {s22.imag:12.6e}\n")
    print(f"Saved Touchstone file: {filepath}")

if __name__ == "__main__":
    f_ghz, L_nH, Q, Zin, S = simulate_meander_inductor()
    s2p_path = os.path.join(DATA_DIR, "meander_inductor_60ghz.s2p")
    write_touchstone_s2p(s2p_path, f_ghz, S)
    
    # Check values at key frequencies
    idx_10 = np.argmin(np.abs(f_ghz - 10.0))
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    print(f"At 10 GHz: L = {L_nH[idx_10]:.4f} nH, Q = {Q[idx_10]:.2f}")
    print(f"At 60 GHz: L = {L_nH[idx_60]:.4f} nH, Zin = {Zin[idx_60].real:.2f} + j{Zin[idx_60].imag:.2f} Ohm, Q = {Q[idx_60]:.2f}")
