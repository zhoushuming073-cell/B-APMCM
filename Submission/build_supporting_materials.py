"""Repository entry point for the candidate support ZIP."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).resolve().parent /
                   "Supporting_Materials/Source_Code/scripts/build_submission_zip.py"),
               run_name="__main__")
