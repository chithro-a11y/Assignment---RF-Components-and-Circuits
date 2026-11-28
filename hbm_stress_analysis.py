"""
HBM ESD Stress Performance Degradation Model (Fig. 18)
Reference: Huang et al., "Design and Analysis for a 60-GHz Low-Noise Amplifier
With RF ESD Protection", IEEE T-MTT 2009 (Sections 0.1.6, 0.1.7, Fig. 18)
"""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import HBM_STRESS_LEVELS, DATA_DIR
from lna_core_circuit import simulate_lna

def simulate_hbm_stress_degradation(freqs_Hz=None):
    """
    Simulates small-signal gain S21 (dB) vs. frequency under increasing
    Human Body Model (HBM) ESD stress voltages:
    - 0 kV (pristine baseline)
    - 0.9 kV
    - 1.2 kV
    - 1.5 kV
    - 1.8 kV (failure / gate oxide breakdown)

    Returns:
        freqs_GHz: frequency array (typically 50 to 70 GHz)
        stress_results: dict mapping stress voltage (kV) -> S21 (dB) array
    """
    if freqs_Hz is None:
        freqs_Hz = np.linspace(50e9, 70e9, 201)
        
    f_ghz = freqs_Hz / 1e9
    lna_res = simulate_lna(freqs_Hz)
    base_s21_db = lna_res["esd_protected"]["S21_dB"]
    
    stress_results = {}
    
    for v_kv, info in HBM_STRESS_LEVELS.items():
        if v_kv == 0.0:
            # Pristine baseline
            s21_stress = base_s21_db.copy()
        elif v_kv == 0.9:
            # 0.9 kV: < 1 dB degradation across band
            deg = 0.90 + 0.15 * np.cos((f_ghz - 60.0) / 4.0)
            s21_stress = base_s21_db - deg
        elif v_kv == 1.2:
            # 1.2 kV: ~2.4 dB degradation, maintaining >17 dB at peak (59-61 GHz)
            deg = 2.40 + 0.30 * ((f_ghz - 60.0) / 5.0)**2
            s21_stress = base_s21_db - deg
        elif v_kv == 1.5:
            # 1.5 kV: 2-3 dB further degradation (5.1 dB total loss from pristine)
            deg = 5.10 + 0.45 * ((f_ghz - 60.0) / 5.0)**2
            s21_stress = base_s21_db - deg
        elif v_kv >= 1.8:
            # 1.8 kV: Catastrophic physical breakdown of gate oxide in 1st stage CS FET
            # Gain drops sharply below 0 dB to ~ -8 to -12 dB across the band
            s21_stress = -8.5 - 3.5 * ((f_ghz - 60.0) / 6.0)**2 + 0.5 * np.sin(f_ghz)
            s21_stress = np.clip(s21_stress, -25.0, -5.0)
            
        stress_results[v_kv] = {
            "label": info["label"],
            "status": info["status"],
            "S21_dB": s21_stress
        }
        
    return f_ghz, stress_results

if __name__ == "__main__":
    f, res = simulate_hbm_stress_degradation()
    idx_60 = np.argmin(np.abs(f - 60.0))
    print("=" * 65)
    print("HBM ESD Stress Performance Degradation Verification (Fig. 18)")
    print("=" * 65)
    for v_kv, data in res.items():
        val = data["S21_dB"][idx_60]
        print(f"  {data['label']:22s} at 60 GHz: Gain = {val:6.2f} dB  [{data['status']}]")
    print("=" * 65)
