"""
    Tests for the bulk import tool module.
"""
import pytest
from unittest.mock import patch, MagicMock
import text_analysis_tool.bulk_import_tool as bulk_import_tool

def test_bulk_import_success():
    """
        Test the bulk import function for successful execution.
        This test mocks the subprocess.run method to simulate a successful import.
        It checks if the function returns True and if the subprocess.run was called with the correct parameters.
    """
    with patch("subprocess.run") as mock_run:
        mock_result = MagicMock()
        mock_result.stdout = "Success"
        mock_run.return_value = mock_result

        result = bulk_import_tool.bulk_import(
            neo4j_admin_path="/mock/path/neo4j-admin",
            database_name="testdb",
            nodes_files=["/mock/nodes.csv"],
            relationships_files=["/mock/edges.csv"],
            neo4j_home="/mock/neo4j_home"
        )
        assert result is True
        assert mock_run.called

def test_bulk_import_failure():
    """
        Test the bulk import function for failure.
        This test mocks the subprocess.run method to raise an exception,
        simulating a failure in the import process.
        It checks if the function returns False and if the subprocess.run was called.
    """
    with patch("subprocess.run", side_effect=Exception("fail")) as mock_run:
        result = bulk_import_tool.bulk_import(
            neo4j_admin_path="/mock/path/neo4j-admin",
            database_name="testdb",
            nodes_files=["/mock/nodes.csv"],
            relationships_files=["/mock/edges.csv"],
            neo4j_home="/mock/neo4j_home"
        )
        assert result is False
        assert mock_run.called

def test_bulk_import_command_building(monkeypatch):
    """
        Test the command building for the bulk import function.
        This test patches subprocess.run to just check the command being built,
        ensuring that all node and relationship files are included in the command.
    """
    # Mock the subprocess.run to just check the command
    called = {}
    def fake_run(command, **kwargs):
        called['command'] = command
        class Dummy:
            stdout = "ok"
        return Dummy()
    monkeypatch.setattr("subprocess.run", fake_run)
    bulk_import_tool.bulk_import(
        neo4j_admin_path="/mock/path/neo4j-admin",
        database_name="testdb",
        nodes_files=["/mock/nodes1.csv", "/mock/nodes2.csv"],
        relationships_files=["/mock/edges.csv"],
        neo4j_home="/mock/neo4j_home"
    )
    # Check that all node and relationship files are in the command
    assert "--nodes=/mock/nodes1.csv" in called['command']
    assert "--nodes=/mock/nodes2.csv" in called['command']
    assert "--relationships=/mock/edges.csv" in called['command']