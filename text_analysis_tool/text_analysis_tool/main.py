'''
    This is the main entry point for the text analysis tool.
    It initializes the application, processes user input, and runs the analysis.
    It also handles any errors that may occur during processing.

    To run this script, ensure you have the necessary dependencies installed and execute it in an environment where the text_analysis_tool package is available.
    Please reference the README.md for more details on usage and setup.
'''

# Import necessary modules and functions
from importlib.metadata import PackageNotFoundError
from networkx import nodes
from text_analysis_tool import preprocessing as pp
from text_analysis_tool import bulk_import_tool as bit
from text_analysis_tool import interface
import os
import sys
from pathlib import Path
import shutil
from PyQt5.QtWidgets import QApplication, QMessageBox

# Define the current directory to locate resources
current_dir = os.path.dirname(os.path.abspath(__file__))

def process_all(directory, input_file):
    '''
        Processes the input document and imports the data into a Neo4j database.
        Args:
            directory (str): The path to the Neo4j database directory.
            input_file (str): The path to the input .docx file.
        Raises:
            FileNotFoundError: If the input file or directory does not exist, or if the input file is not a .docx file.
            PackageNotFoundError: If the input document is not correctly formatted or is corrupted.
        Returns:
            None: If the processing is successful, it will print a success message and import the data into Neo4j.
    '''
    if not Path(input_file).exists() or not input_file.lower().endswith('.docx'):               # Check if the input file exists and is a .docx file
        raise FileNotFoundError(f"Input document not found or not a .docx file: {input_file}")
    if not Path(directory).exists():                                                            # Check if the Neo4j directory exists   
        raise FileNotFoundError(f"Directory not found at {directory}")
    path = Path(current_dir).parent / "contents/input/"                                         # Define the path for input files
    target_file = path / "input.docx"                                                           # Define the target file name 
    shutil.copy(input_file, target_file)                                                        # Copy the input file to the target location
    input_doc = Path(current_dir).parent / "contents/input/input.docx"                          # Set the input document path for preprocessing
    output_path = Path(current_dir).parent / "contents/output/"                                 # Set the output path for processed data
    if not Path(input_doc).exists() or not str(input_doc).lower().endswith('.docx'):            # Check if the input document exists and is a .docx file
        raise FileNotFoundError(f"Input document not found at {input_doc}")
    if not Path(output_path).exists():                                                          # Check if the output path exists
        raise FileNotFoundError(f"Neo4j directory not found at {directory}")
    try:                                                                                        # Attempt to initialize the preprocessing module
        processor = pp.__init__(input_doc, output_path)
    except PackageNotFoundError:
        raise FileNotFoundError("The selected file is not a correctly formatted .docx file or is corrupted. Please select a valid Word document.")


    if Path(output_path/"nodes.csv").exists() and Path(output_path/"edges.csv").exists():       # Check if the nodes and edges files were created successfully
        print(f"Graph wurde erfolgreich erstellt und nach {output_path}.* exportiert.")
    else:
        print(f"Graph konnte nicht erstellt werden. Überprüfen Sie die Eingabedaten.")
        raise FileNotFoundError("Graph could not be created. Please check the input data.")

    nodes_path = os.path.normpath(os.path.join(current_dir, "../contents/output/nodes.csv"))    # Get absolute path for nodes.csv
    relationships_path = os.path.normpath(os.path.join(current_dir, "../contents/output/edges.csv"))   # Get absolute path for edges.csv

    config = {                                                                                  # Configuration for Neo4j bulk import
        "neo4j_admin_path": os.path.join(directory, "bin/neo4j-admin.bat" if os.name == "nt" else "bin/neo4j-admin"),
        "database_name": "neo4j",
        "nodes_files": [nodes_path],
        "relationships_files": [relationships_path],
        "neo4j_home": os.path.join(directory)
    }
    bit.bulk_import(                                                                            # Run the bulk import with the provided configuration
        neo4j_admin_path=config["neo4j_admin_path"],
        database_name=config["database_name"],
        nodes_files=config["nodes_files"],
        relationships_files=config["relationships_files"],
        neo4j_home=config["neo4j_home"]
    )

def main():
    '''
        Main function to run the text analysis tool.
        Initializes the application, gets user input, and processes the input document.
        If successful, it imports the data into a Neo4j database.
        If the user cancels the operation, it will print a message and exit gracefully.
        Raises:
            FileNotFoundError: If the input file or directory does not exist, or if the input file is not a .docx file.
            PackageNotFoundError: If the input document is not correctly formatted or is corrupted.
        Returns:
            None: If the processing is successful, it will print a success message and import the data into Neo4j.
    '''
    app = QApplication.instance() or QApplication(sys.argv)                                     # Initialize the Qt application for the GUI interface
    user_input = interface.get_user_input()                                                     # Get user input through the GUI interface
    if not user_input:                                                                          # Check if the user canceled the input dialog
        print("Operation was canceled by user.")
        return

    directory = user_input['directory']                                                         # Get the Neo4j database directory from user input
    input_file = user_input['input_file']                                                       # Get the input file path from user input

    progress = interface.ProgressWindow("Running analysis...")                                  # Create a progress window to show the analysis is running
    progress.show()

    worker = interface.Worker(directory, input_file, process_all)                               # Create a worker to run the analysis in a separate thread
    worker.finished.connect(progress.close) # type: ignore                                      # Connect the worker's finished signal to close the progress window
    worker.finished.connect(lambda: QMessageBox.information(None, "Success", "Analysis completed successfully!", buttons=QMessageBox.Ok)) # type: ignore # Show a success message when the analysis is completed
    worker.error.connect(lambda msg: (progress.close(), QMessageBox.critical(None, "Error", msg))) # type: ignore # Show an error message if the analysis fails
    worker.start()

    app.exec_()

if __name__ == "__main__":
    '''
        Entry point for the script.
        Calls the main function to run the text analysis tool.
    '''
    main()