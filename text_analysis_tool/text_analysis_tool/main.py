from importlib.metadata import PackageNotFoundError
from networkx import nodes
from text_analysis_tool import preprocessing as pp
from text_analysis_tool import bulk_import_tool as bit
from text_analysis_tool import interface
import os
from pathlib import Path
import shutil
from PyQt5.QtWidgets import QApplication, QMessageBox

current_dir = os.path.dirname(os.path.abspath(__file__))

def process_all(directory, input_file):
    if not Path(input_file).exists() or not input_file.lower().endswith('.docx'):
        raise FileNotFoundError(f"Input document not found or not a .docx file: {input_file}")
    if not Path(directory).exists():
        raise FileNotFoundError(f"Directory not found at {directory}")
    path = Path(current_dir).parent / "contents/input/"
    target_file = path / "input.docx"
    shutil.copy(input_file, target_file)
    input_doc = Path(current_dir).parent / "contents/input/input.docx"
    output_path = Path(current_dir).parent / "contents/output/"
    if not Path(input_doc).exists() or not str(input_doc).lower().endswith('.docx'):
        raise FileNotFoundError(f"Input document not found at {input_doc}")
    if not Path(output_path).exists():
        raise FileNotFoundError(f"Neo4j directory not found at {directory}")
    try:
        pp.__init__(input_doc, output_path)
    except PackageNotFoundError:
        raise FileNotFoundError("The selected file is not a correctly formatted .docx file or is corrupted. Please select a valid Word document.")
    
    # Old Preprocessing 
    # pp.process_word_document(input_doc)
    # pp.export_graph(output_path)

    if Path(output_path/"nodes.csv").exists() and Path(output_path/"edges.csv").exists():
        print(f"Graph wurde erfolgreich erstellt und nach {output_path}.* exportiert.")
    else:
        print(f"Graph konnte nicht erstellt werden. Überprüfen Sie die Eingabedaten.")
        raise FileNotFoundError("Graph could not be created. Please check the input data.")

    nodes_path = os.path.normpath(os.path.join(current_dir, "../contents/output/nodes.csv"))
    relationships_path = os.path.normpath(os.path.join(current_dir, "../contents/output/edges.csv"))

    config = {
        "neo4j_admin_path": os.path.join(directory, "bin/neo4j-admin.bat" if os.name == "nt" else "bin/neo4j-admin"),
        "database_name": "neo4j",
        "nodes_files": [nodes_path],
        "relationships_files": [relationships_path],
        "neo4j_home": os.path.join(directory)
    }
    bit.bulk_import(
        neo4j_admin_path=config["neo4j_admin_path"],
        database_name=config["database_name"],
        nodes_files=config["nodes_files"],
        relationships_files=config["relationships_files"],
        neo4j_home=config["neo4j_home"]
    )

def main():
    import sys
    app = QApplication(sys.argv)
    user_input = interface.get_user_input()
    if not user_input:
        print("Operation was canceled by user.")
        return

    directory = user_input['directory']
    input_file = user_input['input_file']

    progress = interface.ProgressWindow("Running analysis...")
    progress.show()

    worker = interface.Worker(directory, input_file, process_all)
    worker.finished.connect(progress.close) # type: ignore
    worker.finished.connect(lambda: QMessageBox.information(None, "Success", "Analysis completed successfully!", buttons=QMessageBox.Ok)) # type: ignore
    worker.error.connect(lambda msg: (progress.close(), QMessageBox.critical(None, "Error", msg))) # type: ignore
    worker.start()

    app.exec_()

if __name__ == "__main__":
    main()