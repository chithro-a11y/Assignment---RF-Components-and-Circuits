"""
HFSS 3D Full-Wave EM Automation for Sixfold Meander Inductor
Paper: "Design and Analysis for a 60-GHz Low-Noise Amplifier With RF ESD Protection"
(Huang et al., IEEE Transactions on Microwave Theory and Techniques, 2009)
"""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import TECH_PARAMS, ESD_PARAMS, PROJECT_DIR, DATA_DIR

def build_and_setup_hfss_meander(non_graphical=True, run_simulation=False):
    """
    Automates the construction, port assignment, boundary assignment,
    and analysis setup of the sixfold meander inductor in Ansys HFSS via PyAEDT.
    """
    try:
        import ansys.aedt.core as pyaedt
    except ImportError:
        import pyaedt

    print("=" * 70)
    print("Ansys HFSS: 3D EM Sixfold Meander Inductor (Huang et al., 2009)")
    print("=" * 70)
    
    project_path = os.path.join(PROJECT_DIR, "ESD_60GHz_LNA.aedt")
    
    print(f"Initializing HFSS (version 2025.2SV Student, non_graphical={non_graphical})...")
    hfss = pyaedt.Hfss(
        project=project_path,
        design="Meander_Inductor_3D",
        version="2025.2",
        student_version=True,
        non_graphical=non_graphical,
        new_desktop=True,
        close_on_exit=False
    )
    
    hfss.modeler.model_units = "um"
    print("Model units set to micrometers (um).")

    # 1. Substrate & Dielectric
    # Substrate: Silicon (250 um x 250 um, 100 um thick)
    sub_w, sub_l, sub_h = 320.0, 280.0, 100.0
    print("Creating Silicon Substrate (no M1 ground plane underneath)...")
    sub = hfss.modeler.create_box(
        origin=[-sub_w / 2.0, -sub_l / 2.0, -sub_h],
        sizes=[sub_w, sub_l, sub_h],
        name="Silicon_Substrate",
        material="silicon"
    )
    
    # Inter-metal dielectric: SiO2 (10 um thick)
    diel_h = TECH_PARAMS["dielectric_thickness_um"]  # 10 um
    print("Creating SiO2 Inter-Metal Dielectric stack...")
    sio2 = hfss.modeler.create_box(
        origin=[-sub_w / 2.0, -sub_l / 2.0, 0.0],
        sizes=[sub_w, sub_l, diel_h],
        name="SiO2_Dielectric",
        material="silicon_dioxide"
    )

    # 2. Sixfold Meander Inductor (Metal 8: 3.3 um thick, Copper)
    p_ind = ESD_PARAMS["meander_inductor"]
    w_trace = p_ind["trace_width_um"]         # 6.0 um
    m8_th = TECH_PARAMS["top_metal_thickness_um"] # 3.3 um
    z_m8 = diel_h                              # On top of SiO2
    
    # 6 rungs: length 130 um (X from -65 to +65 um)
    x_min, x_max = -65.0, 65.0
    y_rungs = np.linspace(-55.0, 55.0, 6)
    
    print("Synthesizing 6-fold meander geometry on Metal 8 (M8)...")
    rung_objs = []
    for i in range(6):
        y_pos = y_rungs[i]
        # Create horizontal rung
        rung = hfss.modeler.create_box(
            origin=[x_min, y_pos - w_trace / 2.0, z_m8],
            sizes=[x_max - x_min, w_trace, m8_th],
            name=f"Rung_{i+1}",
            material="copper"
        )
        rung_objs.append(rung.name)
        
        # Connect to next rung with 180-deg bend
        if i < 5:
            y_next = y_rungs[i+1]
            if i % 2 == 0:
                # Right bend (at x_max)
                bend = hfss.modeler.create_box(
                    origin=[x_max - w_trace, y_pos - w_trace / 2.0, z_m8],
                    sizes=[w_trace, (y_next - y_pos) + w_trace, m8_th],
                    name=f"Bend_{i+1}",
                    material="copper"
                )
            else:
                # Left bend (at x_min)
                bend = hfss.modeler.create_box(
                    origin=[x_min, y_pos - w_trace / 2.0, z_m8],
                    sizes=[w_trace, (y_next - y_pos) + w_trace, m8_th],
                    name=f"Bend_{i+1}",
                    material="copper"
                )
            rung_objs.append(bend.name)

    # Unite into single meander body
    hfss.modeler.unite(rung_objs)
    inductor_name = rung_objs[0]
    hfss.modeler[inductor_name].name = "Meander_Inductor_M8"

    # 3. Port Feed Lines & Ground Reference Pads
    # Port 1 lead (at rung 1, x_min)
    p1_lead = hfss.modeler.create_box(
        origin=[x_min - 20.0, y_rungs[0] - w_trace / 2.0, z_m8],
        sizes=[20.0, w_trace, m8_th],
        name="Port1_Lead",
        material="copper"
    )
    # Port 2 lead (at rung 6, x_max)
    p2_lead = hfss.modeler.create_box(
        origin=[x_max, y_rungs[5] - w_trace / 2.0, z_m8],
        sizes=[20.0, w_trace, m8_th],
        name="Port2_Lead",
        material="copper"
    )
    hfss.modeler.unite(["Meander_Inductor_M8", "Port1_Lead", "Port2_Lead"])

    # Ground reference pads
    gnd1 = hfss.modeler.create_box(
        origin=[x_min - 25.0, y_rungs[0] - 30.0, z_m8],
        sizes=[8.0, 20.0, m8_th],
        name="GND_Pad_1",
        material="copper"
    )
    gnd2 = hfss.modeler.create_box(
        origin=[x_max + 17.0, y_rungs[5] + 10.0, z_m8],
        sizes=[8.0, 20.0, m8_th],
        name="GND_Pad_2",
        material="copper"
    )

    # 4. Lumped Ports Assignment
    print("Assigning 50-Ohm Lumped Ports...")
    try:
        # Port 1
        hfss.lumped_port(
            assignment="Meander_Inductor_M8",
            reference="GND_Pad_1",
            create_port_sheet=True,
            name="P1_IN",
            impedance=50.0
        )
        # Port 2
        hfss.lumped_port(
            assignment="Meander_Inductor_M8",
            reference="GND_Pad_2",
            create_port_sheet=True,
            name="P2_OUT",
            impedance=50.0
        )
        print("Lumped ports P1_IN and P2_OUT successfully assigned.")
    except Exception as e:
        print(f"Note on port assignment: {e}")

    # 5. Air Box & Radiation Boundary
    print("Creating Radiation Airbox...")
    air = hfss.modeler.create_box(
        origin=[-sub_w / 2.0 - 25.0, -sub_l / 2.0 - 25.0, -sub_h - 25.0],
        sizes=[sub_w + 50.0, sub_l + 50.0, sub_h + diel_h + 80.0],
        name="AirBox",
        material="air"
    )
    hfss.assign_radiation_boundary_to_objects("AirBox")

    # 6. Analysis Setup & Frequency Sweep
    print("Configuring 60-GHz Adaptive Solution Setup & 0-100 GHz Sweep...")
    setup = hfss.create_setup(name="Setup_60GHz")
    setup.props["Frequency"] = "60GHz"
    setup.props["MaximumPasses"] = 12
    setup.props["MaxDeltaS"] = 0.02
    
    sweep = setup.create_frequency_sweep(
        name="Sweep_0_100GHz",
        start_frequency="1GHz",
        stop_frequency="100GHz",
        num_of_freq_points=201,
        sweep_type="Interpolating"
    )
    
    hfss.save_project()
    print(f"HFSS Project successfully created and saved to: {project_path}")

    # 7. Run Simulation if requested
    if run_simulation:
        print("Starting HFSS EM adaptive solve (60 GHz)...")
        hfss.analyze(setup="Setup_60GHz")
        s2p_export = os.path.join(DATA_DIR, "hfss_meander_inductor_simulated.s2p")
        hfss.export_touchstone(setup="Setup_60GHz", sweep="Sweep_0_100GHz", output_file=s2p_export)
        print(f"Exported simulated Touchstone S-parameters: {s2p_export}")

    return hfss

if __name__ == "__main__":
    app = build_and_setup_hfss_meander(non_graphical=True, run_simulation=False)
    app.release_desktop(close_projects=False, close_desktop=True)
    print("HFSS Automation script completed successfully.")
