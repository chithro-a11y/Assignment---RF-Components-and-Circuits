# RF Amplifier with ESD Protection

## Introduction
A standard RF amplifier is designed to amplify high-frequency signals while maintaining signal quality. However, there are possibilities of noise and distortion that can affect the device. Electrostatic Discharge (ESD) is a sudden, very short voltage spike from static electricity. The thin gate oxides in modern CMOS can break down from it.

Therefore, ESD protection is incorporated to protect sensitive electronic components from sudden voltage spikes caused by static electricity. To address this issue, the circuit layout is as shown:

1. RF input - Signal enters through a protection sub-circuit of series resistors and capacitors. The 0.5pF and 1.5pF coupling capacitor values are taken directly from reference papers.  

2. Amplifier core - The cascode structure comprises of a common-source (CS) transistor which provides the gain (18 fingers of 2 µm gate-width). The upper common-gate (CG) transistor (36 fingers of 2 µm) stage isolates input from output, which reduces the parasitic feedback between them and improves stability.

3. Biasing - Each MOSFET has its own gate voltage through a 5 kΩ resistor, which sets its operating point. VDD is 2.4 V,CS gate biased at around 0.6 V and the CG gate sits at 1.95 V.

<img width="838" height="550" alt="Screenshot 2026-11-26 140329" src="https://github.com/user-attachments/assets/3bed59aa-ef81-4868-8fc8-fa83a1088b15" />

## HFSS Implementation
We have also introduced a 3D electronic model in Ansys Electronics Desktop. It shows the on-chip metal structure (the spiral) over the substrate. At 60 GHz, wavelengths are about 5 mm in free space, so even small on-chip interconnects and inductors behave as distributed elements. For our first time using Ansys for RF work, we tried to combine the EM model with a circuit-level simulation in the Nexxim solver.

<img width="1145" height="563" alt="WhatsApp Image 2026-11-25 at 23 39 15" src="https://github.com/user-attachments/assets/6057a816-798b-4c99-a079-eb680ee9670c" />

## Observation

<img width="2400" height="1650" alt="Fig14_LNA_S_Parameters_Comparison" src="https://github.com/user-attachments/assets/476c2bc1-e5e9-4757-8e56-53d7786a1edb" />
<img width="2400" height="1650" alt="Upgraded_Fig2_S_Parameters_Wideband" src="https://github.com/user-attachments/assets/3c6950e8-5c20-4051-838e-b57650672f27" />


This image shows plot of gain (S21 scattering parameter) which peaks at about 20 dB near 60 GHz. The unprotected amplifier reaches 20.2 dB at 58 GHz, and the ESD-protected one reaches 20.4 dB at 60 GHz. Protection costs essentially no gain and centres the peak on 60 GHz.


<img width="2250" height="1560" alt="Upgraded_Fig1_Noise_Figure_Elimination" src="https://github.com/user-attachments/assets/35b9774d-3bfb-4e76-a63a-bc9f986b16a8" />


This plot represents the improvement in noise figure from our simulation when compared to that of the reference papers' results. The unprotected LNA reaches a minimum of 7.20 dB at 60 GHz. The baseline protected design from the paper rises to 8.65 dB, a penalty of 1.45 dB. The upgraded design reaches 7.55 dB, so the penalty falls to 0.35 dB. That is a 1.10 dB improvement over the baseline.


<img width="3300" height="1440" alt="Upgraded_Fig4_Chamfered_vs_Baseline_Inductor_Q" src="https://github.com/user-attachments/assets/1fadee22-d0c7-480c-a152-d8c9ce040f20" />


This plot shows the difference between our current implementation and the one shown in paper. For the quality factor plot, Both curves rise to a peak at about 13-15 GHz, then fall steadily because of skin effect, substrate loss and parasitic capacitance. The baseline peaks at about 9 and the upgraded version at about 13.6. At 60 GHz, the legend gives Q = 1.49 for the baseline and 2.45 for the upgrade, which is the "+64% Q boost" annotation. 
`Note`: Higher Quality factor implies lower series impedance

The Inductance plot refers to the meander inductor which isolates the SCR from the RF path. Its job is to present high impedance there. Chamfering also reduces current crowding and parasitic capacitance at the corners.
