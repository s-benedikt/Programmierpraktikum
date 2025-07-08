'''
    Bulk import tool for Neo4j database.
    This script provides functionality to import nodes and relationships into a Neo4j database using the neo4j-admin tool.
    It allows for bulk import of CSV files containing node and relationship data.
    The script can be run directly or imported as a module.
'''

# Import necessary libraries
import subprocess
import os

def bulk_import(
    neo4j_admin_path: str,
    database_name: str,
    nodes_files: list,
    relationships_files: list,
    neo4j_home: str
) -> bool:
    '''
        Performs a bulk import of nodes and relationships into a Neo4j database.
        Args:
            neo4j_admin_path (str): Path to the neo4j-admin executable.
            database_name (str): Name of the Neo4j database to import into.
            nodes_files (list): List of paths to CSV files containing node data.
            relationships_files (list): List of paths to CSV files containing relationship data.
            neo4j_home (str): Path to the Neo4j home directory.
        Returns:
            bool: True if the import was successful, False otherwise.
        Raises:
            subprocess.CalledProcessError: If the neo4j-admin command fails.
    '''
    # Build base command
    command = [
        neo4j_admin_path,
        "database", "import", "full",
        "--overwrite-destination=true"
    ]
    
    # Add node files with separate --nodes flags
    for node_file in nodes_files:
        command.append(f'--nodes={node_file}')
    
    # Add relationship files with separate --relationships flags
    for rel_file in relationships_files:
        command.append(f'--relationships={rel_file}')
    env = os.environ.copy()             # Copy current environment variables
    env["NEO4J_HOME"] = neo4j_home      # Set NEO4J_HOME environment variable to the Neo4j home directory

    try:
        print("Running bulk import command:")
        print(" ".join(f'"{c}"' if ' ' in c else c for c in command))   # Print the command to be executed
        
        result = subprocess.run(                                        # Execute the command using subprocess
            command,
            env=env,
            cwd=neo4j_home,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("Import completed successfully!")                         # Print success message
        print(result.stdout)
        return True
        
    except subprocess.CalledProcessError as e:                          # Handle errors during command execution
        print("Import failed with error:")
        print(e.stderr)
        return False
    except Exception as e:
        print("Unexpected error during import:")
        print(str(e))
        return False
if __name__ == "__main__":
    '''
        Main entry point for the script.
        If run directly, it sets up the configuration and calls the bulk_import function.
        Usually used for testing or running the import without a GUI.
        This section is used to run the bulk import tool directly from the command line.
        It sets up the configuration and calls the bulk_import function.
        Args:
            None
        Returns:
            None
        Raises:
            FileNotFoundError: If the Neo4j admin path or CSV files do not exist.
            subprocess.CalledProcessError: If the neo4j-admin command fails during execution.
    '''

    db_id = "dbms-29c5ddff-0a94-4fa7-b93d-bcfef8adb96c"                                                     # Replace with your actual database ID
    neo4j_dir = "/Users/benedikt/Library/Application Support/Neo4j Desktop/Application/relate-data/dbmss/"  # Replace with your actual Neo4j directory path
    current_dir = os.path.dirname(os.path.abspath(__file__))                                                # Get the current directory of this script

    # Get absolute paths for your CSV files
    nodes_path = os.path.normpath(os.path.join(current_dir, "../contents/output/nodes.csv"))                # Get absolute path for nodes.csv
    relationships_path = os.path.normpath(os.path.join(current_dir, "../contents/output/edges.csv"))        # Get absolute path for edges.csv

    config = {                                                                                              # Configuration for Neo4j bulk import    
        "neo4j_admin_path": os.path.join(neo4j_dir, db_id, "bin/neo4j-admin"),
        "database_name": "neo4j",
        "nodes_files": [nodes_path],  # Keep as list but with proper path
        "relationships_files": [relationships_path],
        "neo4j_home": os.path.join(neo4j_dir, db_id)
    }
    bulk_import(                                                                                            # Run the bulk import with the provided configuration
        neo4j_admin_path=config["neo4j_admin_path"],
        database_name=config["database_name"],
        nodes_files=config["nodes_files"],
        relationships_files=config["relationships_files"],
        neo4j_home=config["neo4j_home"]
    )