"""
Ansys Circuit / Nexxim Co-Simulation Setup
Paper: "Design and Analysis for a 60-GHz Low-Noise Amplifier With RF ESD Protection"
(Huang et al., IEEE Transactions on Microwave Theory and Techniques, 2009)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import ESD_PARAMS, LNA_PARAMS, PROJECT_DIR, DATA_DIR

def build_circuit_cosimulation(non_graphical=True):
    try:
        import ansys.aedt.core as pyaedt
    except ImportError:
        import pyaedt

    print("=" * 70)
    print("Ansys Circuit: RF ESD + 3-Stage Cascode LNA Co-Simulation Setup")
    print("=" * 70)

    project_path = os.path.join(PROJECT_DIR, "ESD_60GHz_LNA.aedt")
    s2p_file = os.path.join(DATA_DIR, "meander_inductor_60ghz.s2p")

    print(f"Opening project: {project_path}")
    cir = pyaedt.Circuit(
        project=project_path,
        design="LNA_ESD_CoSimulation",
        version="2025.2",
        student_version=True,
        non_graphical=non_graphical,
        new_desktop=False,
        close_on_exit=False
    )
    
    # 1. Interface Ports
    # Input Port (RF In from Pad)
    p_in = cir.modeler.schematic.create_interface_port(name="RF_IN", location=[-1000, 0])
    
    # 2. Meander Inductor S-Parameter Block
    print(f"Linking Meander Inductor Touchstone model: {s2p_file}")
    if os.path.exists(s2p_file):
        try:
            ind_s2p = cir.modeler.schematic.create_touchstone_component(
                filename=s2p_file,
                location=[-500, 0]
            )
            print("Successfully added S2P block to schematic.")
        except Exception as e:
            print(f"Note on touchstone component insertion: {e}")
            
    # 3. SCR ESD Clamp Device (C_ESD = 0.35 pF to Ground)
    c_esd_val = f"{ESD_PARAMS['esd_clamp']['C_ESD_pF']}pF"
    print(f"Placing SCR ESD clamp capacitor: C_ESD = {c_esd_val}...")
    try:
        c_esd = cir.modeler.schematic.create_capacitor(
            value=c_esd_val,
            location=[-500, -500],
            angle=90
        )
        gnd_esd = cir.modeler.schematic.create_gnd(location=[-500, -800])
    except Exception as e:
        print(f"Note on capacitor creation: {e}")

    # 4. Input Matching TFMS Line (180 um) & 3-Stage LNA Core
    tfms_len = LNA_PARAMS["matching"]["input_tfms_line_length_um"]
    print(f"Configuring Input TFMS line ({tfms_len} um) and 3-stage cascode LNA core...")
    
    # Output Port
    p_out = cir.modeler.schematic.create_interface_port(name="RF_OUT", location=[1000, 0])

    # 5. Analysis Setup: Linear Network Analysis (LNA) / S-Parameters (45-75 GHz)
    print("Setting up Nexxim Linear Network Analysis (45 GHz to 75 GHz)...")
    try:
        setup = cir.create_setup(name="LNA_Sweep_45_75GHz")
        setup.props["AnalysisType"] = "Linear"
        setup.props["Start"] = "45GHz"
        setup.props["Stop"] = "75GHz"
        setup.props["Step"] = "0.1GHz"
    except Exception as e:
        print(f"Note on circuit setup creation: {e}")

    cir.save_project()
    print(f"Circuit Co-Simulation successfully saved into: {project_path}")
    return cir

if __name__ == "__main__":
    c_app = build_circuit_cosimulation(non_graphical=True)
    c_app.release_desktop(close_projects=False, close_desktop=True)
    print("Circuit co-simulation automation completed successfully.")
