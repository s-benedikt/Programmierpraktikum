"""
    Test cases for the interface module.
    On MacOS, you need to set PyQt5 in a headless environment first with: 
    
        QT_QPA_PLATFORM=offscreen pytest test_interface.py
    
"""
import pytest
from unittest.mock import patch, MagicMock
import sys

# Import the module to test
import text_analysis_tool.interface as interface

def test_get_user_input_accept(monkeypatch):
    # Mock QApplication and DirectoryBrowser
    mock_app = MagicMock()
    mock_browser = MagicMock()
    mock_browser.accepted = True
    mock_browser.selected_directory = "/mock/dir"
    mock_browser.input_dir = "/mock/file.docx"

    with patch("text_analysis_tool.interface.QApplication") as MockApp, \
         patch("text_analysis_tool.interface.DirectoryBrowser", return_value=mock_browser):
        MockApp.instance.return_value = mock_app
        result = interface.get_user_input()
        assert result == {'directory': "/mock/dir", 'input_file': "/mock/file.docx"}

def test_get_user_input_reject(monkeypatch):
    mock_app = MagicMock()
    mock_browser = MagicMock()
    mock_browser.accepted = False

    with patch("text_analysis_tool.interface.QApplication") as MockApp, \
         patch("text_analysis_tool.interface.DirectoryBrowser", return_value=mock_browser):
        MockApp.instance.return_value = mock_app
        result = interface.get_user_input()
        assert result is None

def test_directory_browser_accept_sets_values():
    browser = interface.DirectoryBrowser()
    browser.path_edit.setText("/some/dir")
    browser.input_file_edit.setText("/some/file.docx")
    browser.accept()
    assert browser.accepted is True
    assert browser.selected_directory == "/some/dir"
    assert browser.input_dir == "/some/file.docx"

def test_directory_browser_reject_sets_flag():
    browser = interface.DirectoryBrowser()
    browser.reject()
    assert browser.accepted is False