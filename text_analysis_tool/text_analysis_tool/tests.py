"""
    Unit test launcher for the text analysis tool package.
    This module programmatically runs all pytest test cases (e.g., test_main.py, test_interface.py, etc.)
    with the QT_QPA_PLATFORM=offscreen environment variable set.
"""

import os
import sys
import pytest
from pathlib import Path

def main():
    # Ensure QT runs offscreen (important for headless testing with PyQt or matplotlib)
    os.environ["QT_QPA_PLATFORM"] = "offscreen"

    # Get the absolute path to the test directory
    project_root = Path(__file__).resolve().parents[1]  # one level up from `text_analysis_tool`
    test_dir = project_root / "text_analysis_tool"

    # Change to the root so pytest sees the package properly
    os.chdir(project_root)

    # Run all test files in the text_analysis_tool folder that match test_*.py
    sys.exit(pytest.main([str(test_dir)]))

if __name__ == "__main__":
    main()

"""
    You can run this script directly to execute the tests.
    Or you can type the following command in the terminal:
        python -m text_analysis_tool.tests
"""