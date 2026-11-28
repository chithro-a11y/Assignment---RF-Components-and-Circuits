"""
HFSS 3D EM Simulation of Sixfold Meander Inductor for 60-GHz RF ESD Protection
Paper: "Design and Analysis for a 60-GHz Low-Noise Amplifier With RF ESD Protection"
(Huang et al., IEEE T-MTT 2009)
"""

import os
import sys
import numpy as np

def build_meander_hfss(project_name="ESD_60GHz_Inductor", design_name="Meander_Inductor", non_graphical=True):
    try:
        import ansys.aedt.core as pyaedt
    except ImportError:
        import pyaedt

    print("=" * 70)
    print("Building 3D EM HFSS Model: Sixfold Meander Inductor (Huang et al., 2009)")
    print("=" * 70)

    # Initialize HFSS
    hfss = pyaedt.Hfss(
        project=project_name,
        design=design_name,
        version="2025.2",
        student_version=True,
        non_graphical=non_graphical,
        new_desktop=True,
        close_on_exit=False
    )
    
    hfss.modeler.model_units = "um"
    
    # 1. Substrate & Dielectric Stackup (0.13-um 1P8M CMOS)
    # Silicon Substrate (omit M1 ground plane under inductor to minimize parasitic capacitance)
    sub_x, sub_y, sub_z = 350.0, 300.0, 100.0
    silicon_sub = hfss.modeler.create_box(
        origin=[-sub_x / 2, -sub_y / 2, -sub_z],
        sizes=[sub_x, sub_y, sub_z],
        name="Silicon_Substrate",
        material="silicon"
    )
    
    # SiO2 Dielectric Layer (10 um thick)
    diel_z = 10.0
    sio2_layer = hfss.modeler.create_box(
        origin=[-sub_x / 2, -sub_y / 2, 0.0],
        sizes=[sub_x, sub_y, diel_z],
        name="SiO2_Dielectric",
        material="silicon_dioxide"
    )

    # 2. Sixfold Meander Inductor Dimensions
    # Dimensions: 160 um x 130 um fabricated using M7 and M8 (M8 = 3.3 um thick)
    trace_w = 6.0    # trace width in um
    trace_th = 3.3   # M8 thickness in um
    m8_z = diel_z    # Top of SiO2
    
    # Coordinates of 6-fold meander: 6 horizontal runs of width 130 um
    # Total X footprint = 160 um, Y footprint = 130 um
    x_min, x_max = -65.0, 65.0   # 130 um rung length
    y_starts = np.linspace(-55.0, 55.0, 6) # 6 rungs
    
    # Create the meander path as polyline then sweep/thicken, or as rectangular segments
    segments = []
    
    # Segment 1 to 6
    for i in range(6):
        y_c = y_starts[i]
        # Horizontal rung
        seg = hfss.modeler.create_box(
            origin=[x_min, y_c - trace_w / 2, m8_z],
            sizes=[x_max - x_min, trace_w, trace_th],
            name=f"Rung_{i+1}",
            material="copper"
        )
        segments.append(seg)
        
        # Turn connection
        if i < 5:
            y_next = y_starts[i+1]
            if i % 2 == 0:
                # Right turn (at x_max)
                turn = hfss.modeler.create_box(
                    origin=[x_max - trace_w, y_c - trace_w / 2, m8_z],
                    sizes=[trace_w, (y_next - y_c) + trace_w, trace_th],
                    name=f"Turn_{i+1}",
                    material="copper"
                )
            else:
                # Left turn (at x_min)
                turn = hfss.modeler.create_box(
                    origin=[x_min, y_c - trace_w / 2, m8_z],
                    sizes=[trace_w, (y_next - y_c) + trace_w, trace_th],
                    name=f"Turn_{i+1}",
                    material="copper"
                )
            segments.append(turn)

    # Unite all copper segments into single meander body
    names = [s.name for s in segments]
    hfss.modeler.unite(names)
    inductor_obj = names[0]
    hfss.modeler[inductor_obj].name = "Meander_Inductor_M8"

    # Input feed (Port 1 at first rung, x_min)
    p1_lead = hfss.modeler.create_box(
        origin=[x_min - 25.0, y_starts[0] - trace_w / 2, m8_z],
        sizes=[25.0, trace_w, trace_th],
        name="Port1_Lead",
        material="copper"
    )
    
    # Output feed (Port 2 at last rung, x_min or x_max depending on 6 rungs)
    # i=0: right, i=1: left, i=2: right, i=3: left, i=4: right, i=5: end is at x_max!
    p2_lead = hfss.modeler.create_box(
        origin=[x_max, y_starts[5] - trace_w / 2, m8_z],
        sizes=[25.0, trace_w, trace_th],
        name="Port2_Lead",
        material="copper"
    )

    hfss.modeler.unite(["Meander_Inductor_M8", "Port1_Lead", "Port2_Lead"])

    # 3. Ground Reference Planes (Periphery ground, away from inductor core as per paper)
    gnd1 = hfss.modeler.create_box(
        origin=[x_min - 35.0, y_starts[0] - 25.0, m8_z],
        sizes=[10.0, 50.0, trace_th],
        name="GND_Ref_1",
        material="copper"
    )
    gnd2 = hfss.modeler.create_box(
        origin=[x_max + 25.0, y_starts[5] - 25.0, m8_z],
        sizes=[10.0, 50.0, trace_th],
        name="GND_Ref_2",
        material="copper"
    )

    # 4. Lumped Ports
    # Port 1 (Input from Pad)
    port1_sheet = hfss.modeler.create_rectangle(
        orientation=1, # YZ plane
        origin=[x_min - 25.0, y_starts[0] - trace_w / 2, m8_z],
        sizes=[-trace_w, -(y_starts[0] - trace_w/2 - (y_starts[0] - 25.0))],
        name="Port1_Sheet"
    )
    
    # Create lumped port 1
    hfss.lumped_port(
        assignment=port1_sheet.name,
        reference="GND_Ref_1",
        name="P1_IN"
    )

    # Port 2 (Output to SCR / LNA)
    port2_sheet = hfss.modeler.create_rectangle(
        orientation=1, # YZ plane
        origin=[x_max + 25.0, y_starts[5] - trace_w / 2, m8_z],
        sizes=[-trace_w, -(y_starts[5] - trace_w/2 - (y_starts[5] - 25.0))],
        name="Port2_Sheet"
    )
    
    hfss.lumped_port(
        assignment=port2_sheet.name,
        reference="GND_Ref_2",
        name="P2_OUT"
    )

    # 5. Air Box & Radiation Boundary
    airbox = hfss.modeler.create_box(
        origin=[-sub_x / 2 - 30.0, -sub_y / 2 - 30.0, -sub_z - 30.0],
        sizes=[sub_x + 60.0, sub_y + 60.0, sub_z + diel_z + 80.0],
        name="AirBox",
        material="air"
    )
    hfss.assign_radiation_boundary_to_faces(airbox.bottom_face_x.id) # or entire outer boundary
    
    # 6. Analysis Setup
    setup = hfss.create_setup(name="Setup_60GHz")
    setup.props["Frequency"] = "60GHz"
    setup.props["MaximumPasses"] = 10
    setup.props["MaxDeltaS"] = 0.02
    
    # Frequency Sweep 0 GHz to 100 GHz
    sweep = setup.create_frequency_sweep(
        name="Sweep_0_100GHz",
        start_frequency="1GHz",
        stop_frequency="100GHz",
        num_of_freq_points=201,
        sweep_type="Interpolating"
    )

    project_dir = os.path.dirname(os.path.abspath(__file__))
    aedt_file = os.path.join(project_dir, f"{project_name}.aedt")
    hfss.save_project(aedt_file)
    print(f"HFSS Project saved to: {aedt_file}")
    
    return hfss

if __name__ == "__main__":
    app = build_meander_hfss(non_graphical=True)
    app.release_desktop(close_projects=False, close_desktop=True)
    print("Done building HFSS model!")
