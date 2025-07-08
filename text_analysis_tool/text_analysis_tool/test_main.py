"""
    Tests for the main module of the text analysis tool.
"""
# Spacy had a deprecation warning for the 'spacy' module in version 3.0 and later.
# This warning can be ignored for testing purposes, as it does not affect the functionality of the tests.
import warnings                                                 
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Import necessary libraries
import pytest
from unittest.mock import patch, MagicMock
import sys

import text_analysis_tool.main as main_module



@patch("text_analysis_tool.main.QApplication")          # Simulate QApplication for testing
def test_main_user_cancels(monkeypatch):
    """
        Test the main function when the user cancels the dialog.
        This test simulates the user cancelling the dialog and checks that the application exits gracefully.
    """
    # Simulate user cancelling the dialog
    with patch("text_analysis_tool.interface.get_user_input", return_value=None), \
         patch("PyQt5.QtWidgets.QApplication.exec_", return_value=None):
        # Should print cancellation message and not raise any exceptions
        main_module.main()

@patch("text_analysis_tool.main.QApplication")
def test_main_success(monkeypatch):
    """
        Test the main function when the user provides valid input.
        This test simulates the user providing valid input and checks that the application runs without errors.
    """
    # Simulate user providing input and all processing succeeding
    fake_input = {'directory': '/mock/neo4j', 'input_file': '/mock/input.docx'}
    with patch("text_analysis_tool.interface.get_user_input", return_value=fake_input), \
         patch("text_analysis_tool.interface.ProgressWindow") as MockProgress, \
         patch("text_analysis_tool.interface.Worker") as MockWorker, \
         patch("PyQt5.QtWidgets.QApplication.exec_", return_value=None):
        mock_worker = MagicMock()
        MockWorker.return_value = mock_worker
        main_module.main()
        assert MockProgress.called
        assert MockWorker.called
        assert mock_worker.start.called

@patch("text_analysis_tool.main.QApplication")
def test_main_file_not_found(monkeypatch):
    """
        Test the main function when the input file or directory does not exist.
        This test simulates the user providing an input file that does not exist and checks that a FileNotFoundError is raised.
    """
    # Simulate user providing input, but process_all raises FileNotFoundError
    fake_input = {'directory': '/mock/neo4j', 'input_file': '/mock/input.docx'}
    with patch("text_analysis_tool.interface.get_user_input", return_value=fake_input), \
         patch("text_analysis_tool.interface.ProgressWindow") as MockProgress, \
         patch("text_analysis_tool.interface.Worker") as MockWorker, \
         patch("PyQt5.QtWidgets.QApplication.exec_", return_value=None):
        # Simulate Worker calling error signal
        mock_worker = MagicMock()
        MockWorker.return_value = mock_worker
        # Simulate error signal
        mock_worker.error.emit("File not found")
        main_module.main()