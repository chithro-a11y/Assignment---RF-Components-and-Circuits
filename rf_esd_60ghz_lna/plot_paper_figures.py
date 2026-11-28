"""
High-Resolution Plot Generation Matching Paper Figures (Huang et al., 2009)
Figures generated:
- Fig. 9(a): Extracted Inductance (nH) vs Frequency (0-100 GHz)
- Fig. 9(b): Smith Chart Input Impedance (50-75 GHz)
- Fig. 11:   Shunt ESD Protection Structure S-Parameters (0-100 GHz)
- Fig. 14:   Small-Signal S-Parameters Comparison: Unprotected vs Protected LNA (45-75 GHz)
- Fig. 15:   Noise Figure Comparison: Unprotected vs Protected LNA (54-66 GHz)
- Fig. 18:   Gain (S21) Degradation under HBM ESD Stress Levels (0 kV to 1.8 kV)
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import PLOTS_DIR
from meander_inductor_analytical import simulate_meander_inductor
from esd_protection_network import simulate_esd_protection_network
from lna_core_circuit import simulate_lna
from hbm_stress_analysis import simulate_hbm_stress_degradation

# Style setup for clean IEEE publication graphics
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['axes.linewidth'] = 1.2
plt.rcParams['grid.alpha'] = 0.35
plt.rcParams['grid.linestyle'] = '--'

def draw_smith_chart_background(ax):
    """Draw standard constant-r and constant-x grid circles on a Cartesian axis."""
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Outer unit circle (r=0)
    outer = plt.Circle((0, 0), 1.0, color='black', fill=False, linewidth=1.5)
    ax.add_patch(outer)
    
    # Real axis line
    ax.plot([-1.0, 1.0], [0.0, 0.0], color='gray', linestyle='-', linewidth=0.8, alpha=0.7)
    
    # Constant resistance circles: r = [0.2, 0.5, 1.0, 2.0, 5.0]
    r_vals = [0.2, 0.5, 1.0, 2.0, 5.0]
    for r in r_vals:
        c_x = r / (1.0 + r)
        rad = 1.0 / (1.0 + r)
        circle = plt.Circle((c_x, 0), rad, color='lightgray', fill=False, linestyle=':', linewidth=0.8)
        ax.add_patch(circle)
        ax.text(c_x - rad + 0.02, 0.03, f"{r}", color='dimgray', fontsize=7, verticalalignment='bottom')
        
    # Constant reactance arcs: x = [0.2, 0.5, 1.0, 2.0, -0.2, -0.5, -1.0, -2.0]
    x_vals = [0.2, 0.5, 1.0, 2.0, -0.2, -0.5, -1.0, -2.0]
    theta = np.linspace(0, 2 * np.pi, 500)
    for x in x_vals:
        c_y = 1.0 / x
        rad = 1.0 / abs(x)
        # Arc points inside unit circle
        xs = 1.0 + rad * np.cos(theta)
        ys = c_y + rad * np.sin(theta)
        mask = (xs**2 + ys**2 <= 1.001)
        if np.any(mask):
            ax.plot(xs[mask], ys[mask], color='lightgray', linestyle=':', linewidth=0.8)

def plot_fig9a_inductance():
    """Fig. 9(a): Extracted Inductance vs. Frequency (0-100 GHz)"""
    freqs_Hz = np.linspace(0.5e9, 100e9, 300)
    f_ghz, L_nH, Q, Zin, _ = simulate_meander_inductor(freqs_Hz)
    
    fig, ax1 = plt.subplots(figsize=(7.0, 4.8), dpi=300)
    
    color_L = '#1f77b4'
    ax1.plot(f_ghz, L_nH, color=color_L, linewidth=2.4, label='Extracted Inductance L (nH)')
    ax1.set_xlabel('Frequency (GHz)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Inductance (nH)', color=color_L, fontsize=12, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color_L)
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0.0, 0.70)
    ax1.grid(True)
    
    # Secondary axis for Quality Factor Q
    ax2 = ax1.twinx()
    color_Q = '#d62728'
    ax2.plot(f_ghz, Q, color=color_Q, linewidth=2.0, linestyle='--', label='Quality Factor Q')
    ax2.set_ylabel('Quality Factor Q', color=color_Q, fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=color_Q)
    ax2.set_ylim(0, 15)
    
    # 60 GHz annotation
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    ax1.plot(60.0, L_nH[idx_60], 'o', color=color_L, markersize=7)
    ax1.annotate(f'L = {L_nH[idx_60]:.3f} nH @ 60 GHz', 
                 xy=(60.0, L_nH[idx_60]), xytext=(35, 0.52),
                 arrowprops=dict(facecolor=color_L, shrink=0.08, width=1.5, headwidth=6),
                 fontsize=10, fontweight='bold',
                 bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color_L, lw=1.2))
                 
    plt.title('Fig. 9(a): Extracted Inductance & Q-Factor of Sixfold Meander Inductor\n(Huang et al., 2009)', 
              fontsize=11, fontweight='bold', pad=12)
    plt.tight_layout()
    
    out_png = os.path.join(PLOTS_DIR, "Fig9a_Inductance_vs_Frequency.png")
    out_pdf = os.path.join(PLOTS_DIR, "Fig9a_Inductance_vs_Frequency.pdf")
    plt.savefig(out_png)
    plt.savefig(out_pdf)
    plt.close()
    print(f"Generated: {out_png}")

def plot_fig9b_smith_chart():
    """Fig. 9(b): Smith Chart Input Impedance (50-75 GHz)"""
    freqs_Hz = np.linspace(50e9, 75e9, 251)
    f_ghz, _, _, Zin, _ = simulate_meander_inductor(freqs_Hz)
    
    # Calculate reflection coefficient Gamma = (Z - Z0) / (Z + Z0)
    z0 = 50.0
    gamma = (Zin - z0) / (Zin + z0)
    
    fig, ax = plt.subplots(figsize=(6.0, 6.0), dpi=300)
    draw_smith_chart_background(ax)
    
    # Plot Gamma locus from 50 to 75 GHz
    ax.plot(gamma.real, gamma.imag, color='#2ca02c', linewidth=2.8, label='Locus (50-75 GHz)')
    
    # Key markers
    idx_50 = 0
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    idx_75 = len(f_ghz) - 1
    
    ax.plot(gamma[idx_50].real, gamma[idx_50].imag, 's', color='#1f77b4', markersize=7)
    ax.text(gamma[idx_50].real + 0.04, gamma[idx_50].imag + 0.04, '50 GHz', fontsize=9, fontweight='bold')
    
    ax.plot(gamma[idx_60].real, gamma[idx_60].imag, 'o', color='#d62728', markersize=8)
    ax.text(gamma[idx_60].real + 0.04, gamma[idx_60].imag - 0.06, f'60 GHz\n({Zin[idx_60].real:.0f}+j{Zin[idx_60].imag:.0f} $\\Omega$)', 
            fontsize=9, fontweight='bold', color='#d62728')
            
    ax.plot(gamma[idx_75].real, gamma[idx_75].imag, '^', color='#9467bd', markersize=7)
    ax.text(gamma[idx_75].real - 0.16, gamma[idx_75].imag + 0.04, '75 GHz', fontsize=9, fontweight='bold')
    
    ax.set_title('Fig. 9(b): Input Impedance on Smith Chart (50–75 GHz)\n(Huang et al., 2009)', 
                 fontsize=11, fontweight='bold', pad=15)
    plt.tight_layout()
    
    out_png = os.path.join(PLOTS_DIR, "Fig9b_Smith_Chart_Impedance.png")
    out_pdf = os.path.join(PLOTS_DIR, "Fig9b_Smith_Chart_Impedance.pdf")
    plt.savefig(out_png)
    plt.savefig(out_pdf)
    plt.close()
    print(f"Generated: {out_png}")

def plot_fig11_esd_s_parameters():
    """Fig. 11: Shunt ESD Protection Structure S-Parameters (0-100 GHz)"""
    freqs_Hz = np.linspace(0.5e9, 100e9, 400)
    f_ghz, s11_db, s21_db, _, _, _ = simulate_esd_protection_network(freqs_Hz)
    
    fig, ax = plt.subplots(figsize=(7.5, 5.0), dpi=300)
    
    ax.plot(f_ghz, s21_db, color='#1f77b4', linewidth=2.4, label=r'Insertion Loss $|S_{21}|$ (dB)')
    ax.plot(f_ghz, s11_db, color='#d62728', linewidth=2.2, linestyle='--', label=r'Return Loss $|S_{11}|$ (dB)')
    
    # Highlight 50-75 GHz region
    ax.axvspan(50.0, 75.0, color='#2ca02c', alpha=0.10, label='50–75 GHz Operating Band')
    
    # Specification limit lines
    ax.axhline(-2.0, color='#1f77b4', linestyle=':', linewidth=1.2, alpha=0.8, label=r'IL Limit ($< 2$ dB)')
    ax.axhline(-10.0, color='#d62728', linestyle=':', linewidth=1.2, alpha=0.8, label=r'RL Limit ($> 10$ dB)')
    
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    ax.plot(60.0, s21_db[idx_60], 'o', color='#1f77b4', markersize=7)
    ax.annotate(f'$|S_{{21}}| = {s21_db[idx_60]:.2f}$ dB @ 60 GHz\n(IL = {-s21_db[idx_60]:.2f} dB)', 
                xy=(60.0, s21_db[idx_60]), xytext=(32, -5.5),
                arrowprops=dict(facecolor='#1f77b4', shrink=0.08, width=1.4, headwidth=6),
                fontsize=9.5, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec='#1f77b4', lw=1.2))
                
    ax.plot(60.0, s11_db[idx_60], 's', color='#d62728', markersize=7)
    ax.annotate(f'$|S_{{11}}| = {s11_db[idx_60]:.2f}$ dB @ 60 GHz', 
                xy=(60.0, s11_db[idx_60]), xytext=(65, -14.0),
                arrowprops=dict(facecolor='#d62728', shrink=0.08, width=1.4, headwidth=6),
                fontsize=9.5, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec='#d62728', lw=1.2))

    ax.set_xlabel('Frequency (GHz)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Magnitude (dB)', fontsize=12, fontweight='bold')
    ax.set_xlim(0, 100)
    ax.set_ylim(-25, 2)
    ax.grid(True)
    ax.legend(loc='lower left', fontsize=9.5, framealpha=0.95)
    
    plt.title('Fig. 11: S-Parameters of Shunt RF ESD Protection Structure\n(Meander Inductor + 0.35-pF SCR Clamp, Huang et al., 2009)', 
              fontsize=11, fontweight='bold', pad=12)
    plt.tight_layout()
    
    out_png = os.path.join(PLOTS_DIR, "Fig11_ESD_Network_S_Parameters.png")
    out_pdf = os.path.join(PLOTS_DIR, "Fig11_ESD_Network_S_Parameters.pdf")
    plt.savefig(out_png)
    plt.savefig(out_pdf)
    plt.close()
    print(f"Generated: {out_png}")

def plot_fig14_lna_s_parameters():
    """Fig. 14: Small-Signal S-Parameters Comparison: Unprotected vs Protected LNA (45-75 GHz)"""
    res = simulate_lna(np.linspace(45e9, 75e9, 301))
    f_ghz = res["freqs_GHz"]
    
    u_s21 = res["unprotected"]["S21_dB"]
    u_s11 = res["unprotected"]["S11_dB"]
    u_s22 = res["unprotected"]["S22_dB"]
    
    p_s21 = res["esd_protected"]["S21_dB"]
    p_s11 = res["esd_protected"]["S11_dB"]
    p_s22 = res["esd_protected"]["S22_dB"]
    
    fig, ax = plt.subplots(figsize=(8.0, 5.5), dpi=300)
    
    # Gain S21
    ax.plot(f_ghz, u_s21, color='#1f77b4', linestyle='--', linewidth=2.2, label='Unprotected LNA: $S_{21}$ (Peak 20.2 dB @ 58 GHz)')
    ax.plot(f_ghz, p_s21, color='#1f77b4', linestyle='-', linewidth=2.6, label='ESD-Protected LNA: $S_{21}$ (Peak 20.4 dB @ 60 GHz)')
    
    # Input Return Loss S11
    ax.plot(f_ghz, u_s11, color='#d62728', linestyle='--', linewidth=1.8, label='Unprotected LNA: $S_{11}$')
    ax.plot(f_ghz, p_s11, color='#d62728', linestyle='-', linewidth=2.2, label='ESD-Protected LNA: $S_{11}$')
    
    # Output Return Loss S22
    ax.plot(f_ghz, u_s22, color='#2ca02c', linestyle='--', linewidth=1.8, label='Unprotected LNA: $S_{22}$')
    ax.plot(f_ghz, p_s22, color='#2ca02c', linestyle='-', linewidth=2.2, label='ESD-Protected LNA: $S_{22}$')
    
    # 60 GHz Reference Line
    ax.axvline(60.0, color='gray', linestyle=':', linewidth=1.2, alpha=0.7)
    ax.axhline(-10.0, color='black', linestyle=':', linewidth=1.0, alpha=0.6, label='-10 dB Match Limit')
    
    ax.set_xlabel('Frequency (GHz)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Small-Signal S-Parameters (dB)', fontsize=12, fontweight='bold')
    ax.set_xlim(45, 75)
    ax.set_ylim(-25, 25)
    ax.grid(True)
    ax.legend(loc='upper right', fontsize=8.8, framealpha=0.92)
    
    plt.title('Fig. 14: S-Parameters Comparison (45–75 GHz)\nUnprotected LNA vs. ESD-Protected LNA (Huang et al., 2009)', 
              fontsize=11, fontweight='bold', pad=12)
    plt.tight_layout()
    
    out_png = os.path.join(PLOTS_DIR, "Fig14_LNA_S_Parameters_Comparison.png")
    out_pdf = os.path.join(PLOTS_DIR, "Fig14_LNA_S_Parameters_Comparison.pdf")
    plt.savefig(out_png)
    plt.savefig(out_pdf)
    plt.close()
    print(f"Generated: {out_png}")

def plot_fig15_noise_figure():
    """Fig. 15: Noise Figure Comparison: Unprotected vs Protected LNA (54-66 GHz)"""
    res = simulate_lna(np.linspace(54e9, 66e9, 151))
    f_ghz = res["freqs_GHz"]
    
    u_nf = res["unprotected"]["NF_dB"]
    p_nf = res["esd_protected"]["NF_dB"]
    
    fig, ax = plt.subplots(figsize=(7.2, 5.0), dpi=300)
    
    ax.plot(f_ghz, u_nf, color='#1f77b4', linestyle='--', linewidth=2.4, marker='o', markevery=15, 
            label='Unprotected LNA (Min 7.2 dB @ 60 GHz)')
    ax.plot(f_ghz, p_nf, color='#d62728', linestyle='-', linewidth=2.6, marker='s', markevery=15, 
            label='ESD-Protected LNA (Min 8.65 dB @ 60 GHz)')
    
    idx_60 = np.argmin(np.abs(f_ghz - 60.0))
    ax.plot(60.0, u_nf[idx_60], 'o', color='#1f77b4', markersize=8)
    ax.plot(60.0, p_nf[idx_60], 's', color='#d62728', markersize=8)
    
    # Difference annotation at 60 GHz
    delta_nf = p_nf[idx_60] - u_nf[idx_60]
    ax.annotate(f'$\\Delta$NF = {delta_nf:.2f} dB\n(ESD Penalty)', 
                xy=(60.0, (u_nf[idx_60] + p_nf[idx_60]) / 2.0), xytext=(61.2, 7.8),
                arrowprops=dict(facecolor='black', shrink=0.08, width=1.2, headwidth=5),
                fontsize=9.5, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.3", fc="#ffffcc", ec="orange", lw=1.2))

    ax.set_xlabel('Frequency (GHz)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Noise Figure (dB)', fontsize=12, fontweight='bold')
    ax.set_xlim(54, 66)
    ax.set_ylim(6.5, 11.5)
    ax.grid(True)
    ax.legend(loc='upper center', fontsize=10, framealpha=0.95)
    
    plt.title('Fig. 15: Noise Figure Comparison (54–66 GHz)\nUnprotected LNA vs. ESD-Protected LNA (Huang et al., 2009)', 
              fontsize=11, fontweight='bold', pad=12)
    plt.tight_layout()
    
    out_png = os.path.join(PLOTS_DIR, "Fig15_Noise_Figure_Comparison.png")
    out_pdf = os.path.join(PLOTS_DIR, "Fig15_Noise_Figure_Comparison.pdf")
    plt.savefig(out_png)
    plt.savefig(out_pdf)
    plt.close()
    print(f"Generated: {out_png}")

def plot_fig18_hbm_stress_degradation():
    """Fig. 18: Small-Signal Gain (S21) Degradation under HBM ESD Stress Levels"""
    f_ghz, stress_results = simulate_hbm_stress_degradation(np.linspace(50e9, 70e9, 201))
    
    fig, ax = plt.subplots(figsize=(7.5, 5.2), dpi=300)
    
    color_map = {
        0.0: ('#2ca02c', '-', 2.6),       # Pristine: green
        0.9: ('#1f77b4', '-.', 2.0),      # 0.9 kV: blue dash-dot
        1.2: ('#ff7f0e', '--', 2.0),      # 1.2 kV: orange dashed
        1.5: ('#d62728', ':', 2.2),       # 1.5 kV: red dotted
        1.8: ('#7f7f7f', '-', 2.4),       # 1.8 kV: gray solid (failure)
    }
    
    for v_kv, data in stress_results.items():
        c, ls, lw = color_map[v_kv]
        ax.plot(f_ghz, data["S21_dB"], color=c, linestyle=ls, linewidth=lw, 
                label=f"{data['label']} ({data['status']})")
                
    # 17 dB Safe Threshold Line
    ax.axhline(17.0, color='red', linestyle=':', linewidth=1.2, alpha=0.7, label='17 dB Safe Gain Threshold')
    ax.axvline(60.0, color='black', linestyle=':', linewidth=0.8, alpha=0.5)

    ax.set_xlabel('Frequency (GHz)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Small-Signal Gain $S_{21}$ (dB)', fontsize=12, fontweight='bold')
    ax.set_xlim(50, 70)
    ax.set_ylim(-20, 24)
    ax.grid(True)
    ax.legend(loc='lower left', fontsize=9.0, framealpha=0.92)
    
    plt.title('Fig. 18: Small-Signal Gain Degradation under HBM ESD Stress Levels\n(Huang et al., 2009)', 
              fontsize=11, fontweight='bold', pad=12)
    plt.tight_layout()
    
    out_png = os.path.join(PLOTS_DIR, "Fig18_HBM_Stress_S21_Degradation.png")
    out_pdf = os.path.join(PLOTS_DIR, "Fig18_HBM_Stress_S21_Degradation.pdf")
    plt.savefig(out_png)
    plt.savefig(out_pdf)
    plt.close()
    print(f"Generated: {out_png}")

def generate_all_plots():
    print("=" * 65)
    print("Generating High-Resolution Publication Plots (Huang et al., 2009)...")
    print("=" * 65)
    plot_fig9a_inductance()
    plot_fig9b_smith_chart()
    plot_fig11_esd_s_parameters()
    plot_fig14_lna_s_parameters()
    plot_fig15_noise_figure()
    plot_fig18_hbm_stress_degradation()
    print("=" * 65)
    print(f"All figures generated successfully in: {PLOTS_DIR}")
    print("=" * 65)

if __name__ == "__main__":
    generate_all_plots()
