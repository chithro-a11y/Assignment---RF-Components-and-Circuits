import os
import sys

print("Testing AEDT connection via ansys.aedt.core...")
try:
    import ansys.aedt.core as pyaedt
    print(f"PyAEDT Version: {pyaedt.__version__}")
    
    # Check installed version
    installed = pyaedt.Desktop.installed_versions.fget(None)
    print(f"Installed versions: {installed}")
    
    # Launch HFSS in student mode, non_graphical
    print("Attempting to initialize Desktop / HFSS (student_version=True, non_graphical=True)...")
    hfss = pyaedt.Hfss(
        project="test_proj",
        design="test_design",
        version="2025.2",
        student_version=True,
        non_graphical=True,
        new_desktop=True,
        close_on_exit=True
    )
    print(f"Successfully connected to AEDT! Project: {hfss.project_name}, Design: {hfss.design_name}")
    hfss.release_desktop(close_projects=True, close_desktop=True)
    print("Desktop released successfully.")
except Exception as e:
    print(f"Exception during AEDT test: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
