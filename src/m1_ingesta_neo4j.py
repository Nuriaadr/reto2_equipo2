from pathlib import Path
from neo4j import GraphDatabase
import pandas as pd
import logging
import json

# CREDENCIALES NE04J
URI_NEO4J = "neo4j://neo4j:7687"
CREDENCIALES_NEO4J = ("neo4j", "P@ssw0rd")

# RESTRICCIONES NEO4J
RESTRICCIONES_WALLET = ["CREATE CONSTRAINT wallet_id IF NOT EXISTS FOR (w:Wallet) REQUIRE w.wallet_id IS UNIQUE"]
RESTRICCIONES_EXCHANGE = ["CREATE CONSTRAINT exchange_id IF NOT EXISTS FOR (e:Exchange) REQUIRE e.wallet_id IS UNIQUE"]
INDICE_TRANSACCIONES  = ["CREATE INDEX transaccion_timestamp IF NOT EXISTS FOR ()-[r:TRANSFIERE]-() ON (r.timestamp)"]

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


    # Cargamos las restricciones en la BBDD
    logging.info("Cargando las restricciones en la BBDD.")
    
    for restriccion in RESTRICCIONES_WALLET:
        driver_Neo4J.execute_query(restriccion, database_="neo4j")
    logging.info("Cargadas las restricciones de :Wallet.")
    
    for restriccion in RESTRICCIONES_EXCHANGE:
        driver_Neo4J.execute_query(restriccion, database_="neo4j")
    logging.info("Cargadas las restricciones de :Exchange.")
    
    for restriccion in INDICE_TRANSACCIONES:
        driver_Neo4J.execute_query(restriccion, database_="neo4j")
    logging.info("Cargado el indice de :TRANSFIERE.")

    # Cerrado de la conexion a la BBDD
    driver_Neo4J.close()
    logging.info("Cerrada la conexión con la BBDD.")

if __name__ == "__main__":
    main()
