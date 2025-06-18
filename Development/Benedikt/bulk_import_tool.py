import subprocess
import os

def bulk_import(
    neo4j_admin_path: str,
    database_name: str,
    nodes_files: list,
    relationships_files: list,
    neo4j_home: str
) -> bool:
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
    env = os.environ.copy()
    env["NEO4J_HOME"] = neo4j_home

    try:
        print("Running bulk import command:")
        print(" ".join(f'"{c}"' if ' ' in c else c for c in command))
        
        result = subprocess.run(
            command,
            env=env,
            cwd=neo4j_home,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("Import completed successfully!")
        print(result.stdout)
        return True
        
    except subprocess.CalledProcessError as e:
        print("Import failed with error:")
        print(e.stderr)
        return False
if __name__ == "__main__":
    config = {
        "neo4j_admin_path": "/Users/benedikt/Library/Application Support/Neo4j Desktop/Application/relate-data/dbmss/dbms-29c5ddff-0a94-4fa7-b93d-bcfef8adb96c/bin/neo4j-admin",
        "database_name": "neo4j",
        "nodes_files": [
            "/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/Benedikt/buch_graph_nodes.csv"
        ],
        "relationships_files": [
            "/Users/benedikt/Documents/Uni/S4/PP/Projekt/programmierpraktikum/Benedikt/buch_graph_edges.csv"
        ],
        "neo4j_home": "/Users/benedikt/Library/Application Support/Neo4j Desktop/Application/relate-data/dbmss/dbms-29c5ddff-0a94-4fa7-b93d-bcfef8adb96c"
    }

    bulk_import(
        neo4j_admin_path=config["neo4j_admin_path"],
        database_name=config["database_name"],
        nodes_files=config["nodes_files"],
        relationships_files=config["relationships_files"],
        neo4j_home=config["neo4j_home"]
    )