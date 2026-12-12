from pathlib import Path
from neo4j import GraphDatabase
import pandas as pd
import logging
import json

# CREDENCIALES NE04J
URI_NEO4J = "neo4j://neo4j:7687"
CREDENCIALES_NEO4J = ("neo4j", "P@ssw0rd")


def main():
    # Configuracion del logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s\n"
    )
    
    # Inicializacion de la conexion a la BBDD
    logging.info("Conectandose a la BBDD.")
    
    driver_Neo4J = GraphDatabase.driver(URI_NEO4J, auth=CREDENCIALES_NEO4J)
    try:
        driver_Neo4J.verify_connectivity()
        logging.info("Conexión exitosa a Neo4j.")
    except Exception as e:
        logging.error(f"Error al conectar: {e}")

    # Vaciamos la BBDD para evitar conflictos con ejecuciones anteriores
    driver_Neo4J.execute_query("MATCH (n) DETACH DELETE n", database_="neo4j")
    logging.info("Vaciada la BBDD para evitar conflictos con ejecuciones anteriores.")

    # Cerrado de la conexion a la BBDD
    driver_Neo4J.close()
    logging.info("Cerrada la conexión con la BBDD.")

if __name__ == "__main__":
    main()
