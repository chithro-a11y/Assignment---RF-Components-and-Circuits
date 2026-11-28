# RF Amplifier with ESD Protection

## Introduction
A standard RF amplifier is designed to amplify high-frequency signals while maintaining signal quality. However, there are possibilities of noise and distortion that can affect the device. Electrostatic Discharge (ESD) is a sudden, very short voltage spike from static electricity. The thin gate oxides in modern CMOS can break down from it.

Therefore, ESD protection is incorporated to protect sensitive electronic components from sudden voltage spikes caused by static electricity. To address this issue, the circuit layout is as shown:

1. RF input - Signal enters through a protection sub-circuit of series resistors and capacitors. The 0.5pF and 1.5pF coupling capacitor values are taken directly from reference papers.  

2. Amplifier core - The cascode structure comprises of a common-source (CS) transistor which provides the gain (18 fingers of 2 µm gate-width). The upper common-gate (CG) transistor (36 fingers of 2 µm) stage isolates input from output, which reduces the parasitic feedback between them and improves stability.

3. Biasing - Each MOSFET has its own gate voltage through a 5 kΩ resistor, which sets its operating point. VDD is 2.4 V,CS gate biased at around 0.6 V and the CG gate sits at 1.95 V.

<img width="419" height="278" alt="Screenshot 2026-11-26 140329" src="https://github.com/user-attachments/assets/3bed59aa-ef81-4868-8fc8-fa83a1088b15" />

## Observation
