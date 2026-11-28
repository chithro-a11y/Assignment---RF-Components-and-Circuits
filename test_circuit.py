import sys
try:
    import ansys.aedt.core as pyaedt
    print("Testing Circuit instantiation...")
    circuit = pyaedt.Circuit(
        project="test_circuit",
        design="test_cir_design",
        version="2025.2",
        student_version=True,
        non_graphical=True,
        new_desktop=True,
        close_on_exit=True
    )
    print(f"Circuit initialized successfully! Project: {circuit.project_name}, Design: {circuit.design_name}")
    print("Components available:", dir(circuit.modeler.schematic))
    circuit.release_desktop(close_projects=True, close_desktop=True)
    print("Circuit test finished successfully.")
except Exception as e:
    print(f"Circuit test error: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
