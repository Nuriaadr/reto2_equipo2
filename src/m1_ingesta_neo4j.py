from pathlib import Path
from neo4j import GraphDatabase
import pandas as pd
import logging
import json

# LECTURA DE FICHEROS
DATOS_PRUEBA = False
RUTA_FICHERO_DATOS = Path(__file__).resolve().parent.parent / "data" /  ("prueba" if DATOS_PRUEBA else "produccion")
RUTA_ARCHIVO_CARTERAS = RUTA_FICHERO_DATOS / "nodos_carteras.csv"
RUTA_ARCHIVO_TRANSACCIONES = RUTA_FICHERO_DATOS / "bloques_transacciones.json"

# CREDENCIALES NE04J
URI_NEO4J = "neo4j://localhost:7687"
CREDENCIALES_NEO4J = ("neo4j", "P@ssw0rd")

# RESTRICCIONES NEO4J
RESTRICCIONES_WALLET = ["CREATE CONSTRAINT wallet_id IF NOT EXISTS FOR (w:Wallet) REQUIRE w.wallet_id IS UNIQUE"]
RESTRICCIONES_EXCHANGE = ["CREATE CONSTRAINT exchange_id IF NOT EXISTS FOR (e:Exchange) REQUIRE e.wallet_id IS UNIQUE"]
INDICE_TRANSACCIONES  = ["CREATE INDEX transaccion_timestamp IF NOT EXISTS FOR ()-[r:TRANSFIERE]-() ON (r.timestamp)"]

# CONSULTAS DE CARGA UNWIND
CONSULTA_CARGA_WALLETS = """
  UNWIND $lista AS fila
  MERGE (w:Wallet {wallet_id: fila.wallet_id})
  SET w.tipo = fila.tipo,
      w.kyc = fila.kyc,
      w.pais_registro = fila.pais_registro,
      w.riesgo_previo = fila.riesgo_previo
"""
CONSULTA_CARGA_EXCHANGES = """
  UNWIND $lista AS fila
  MERGE (e:Exchange {wallet_id: fila.wallet_id})
  SET e.tipo = fila.tipo,
      e.kyc = fila.kyc,
      e.pais_registro = fila.pais_registro,
      e.riesgo_previo = fila.riesgo_previo
"""
CONSULTA_CARGA_TRANSACCIONES = """
  UNWIND $lista AS fila
  MATCH (w1:Wallet|Exchange {wallet_id: fila.origen})
  MATCH (w2:Wallet|Exchange {wallet_id: fila.destino})
  MERGE (w1)-[r:TRANSFIERE{timestamp: fila.timestamp}]->(w2)
  SET r.monto_btc = fila.monto_btc
  SET r.tx_hash = fila.tx_hash
  SET r.fee_btc = fila.fee_btc
  SET r.bloque_idx = fila.bloque_idx
"""

# LIMITES DE CARGA POR LOTES
LIMITE_LOTE_NODOS = 500
LIMITE_LOTE_TRANSACCIONES = 1000

def limpieza_nodos_carteras():
    """Lee el archivo CSV con la información de los nodos de las carteras.
    Devuelve una lista de diccionarios, en la que cada diccionario contiene la información de una cartera tras su normalización y limpieza."""
    archivo_a_leer = RUTA_ARCHIVO_CARTERAS 
    dataframe_carteras = pd.read_csv(archivo_a_leer)

    # Limpieza de nulos y duplicados en la ID
    dataframe_carteras = dataframe_carteras.dropna(subset=["wallet_id"]).drop_duplicates(subset=["wallet_id"])
    logging.info("Limpiadas IDs nulas y IDs repetidas.")
    
    # Limpieza de espacios en blanco 
    dataframe_carteras["wallet_id"] = dataframe_carteras["wallet_id"].str.strip()
    dataframe_carteras["tipo"] = dataframe_carteras["tipo"].str.strip()
    dataframe_carteras["pais_registro"] = dataframe_carteras["pais_registro"].str.strip().str.upper()
    logging.info("Limpiados espacios en blanco.")

    # Normalizacion y limpieza del booleano KYC
    MAPA_LIMPIEZA_TRUE = {"true": True, "1": True, "si": True, "yes": True}
    MAPA_LIMPIEZA_FALSE = {"false": False, "0": False, "no": False}
    dataframe_carteras["kyc"] = (
        dataframe_carteras["kyc"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(MAPA_LIMPIEZA_TRUE)
        .map(MAPA_LIMPIEZA_FALSE)
        .fillna(False)
        .astype(bool)
    )
    logging.info("Limpiado y normalizado el atributo booleano KYC.")
    
    # Limpieza del numerico flotante riesgo_previo
    dataframe_carteras["riesgo_previo"] = pd.to_numeric(dataframe_carteras["riesgo_previo"], errors="coerce").fillna(0.0)
    logging.info("Limpiado el atributo numérico riesgo_previo, y valores nulos asignados 0.0.")
    
    # Normalizacion de paises vacios
    dataframe_carteras["pais_registro"] = (
        dataframe_carteras["pais_registro"]
        .fillna("DESCONOCIDO")
        .astype(str)
        .str.strip()
        .replace("", "DESCONOCIDO")
        .str.upper()
    )
    logging.info("Limpiado el atributo pais_registro, y valores nulos asignados DESCONOCIDO.")
    # Conversion del Dataframe limpio a lista de diccionarios
    return dataframe_carteras.to_dict(orient="records")

def carga_nodos_carteras(lista_diccionarios_nodos_carteras, driver):
    """Recibe una lista de diccionarios, donde cada diccionario contiene la información de un nodo cartera a subir en Neo4J.
    Sube por lotes todos estos diccionarios a la BBDD, diferenciando entre :Wallet y :Exchange, con un limite maximo de nodos por lote."""

    # Separamos wallets y exchanges
    lista_diccionarios_wallet = [n for n in lista_diccionarios_nodos_carteras if n.get("tipo") == "Wallet"]
    lista_diccionarios_exchange = [n for n in lista_diccionarios_nodos_carteras if n.get("tipo") == "Exchange"]
    logging.info("Nodos separados en Wallets y Exchanges")
    logging.info(f"{len(lista_diccionarios_wallet)} Wallets leidos")
    logging.info(f"{len(lista_diccionarios_exchange)} Exchanges leidos")

    
    # Carga de wallets por lotes
    logging.info("Cargando Wallets por lotes")
    total_wallets_a_cargar = len(lista_diccionarios_wallet)
    for i in range(0, total_wallets_a_cargar, LIMITE_LOTE_NODOS):
        lote = lista_diccionarios_wallet[i : i + LIMITE_LOTE_NODOS]
        driver.execute_query(CONSULTA_CARGA_WALLETS, lista=lote, database_="neo4j")
        logging.info("Lote cargado con éxito")

    # Carga de exchanges por lotes
    logging.info("Cargando Exchanges por lotes")
    total_exchanges_a_cargar = len(lista_diccionarios_exchange)
    for i in range(0, total_exchanges_a_cargar, LIMITE_LOTE_NODOS):
        lote = lista_diccionarios_exchange[i : i + LIMITE_LOTE_NODOS]
        driver.execute_query(CONSULTA_CARGA_EXCHANGES, lista=lote, database_="neo4j")
        logging.info("Lote cargado con éxito")


def lectura_bloque_transacciones():
    """Dado un fichero JSON con una lista de bloques de transacciones, lo lee y devuelve una lista de diccionarios, donde cada diccionario contiene la información de una transaccion."""
    archivo_a_leer = RUTA_ARCHIVO_TRANSACCIONES 

    lista_transacciones_subir = []
    with open(archivo_a_leer, encoding="utf-8") as archivo:
        bloques = json.load(archivo)
        for bloque in bloques:
            for transaccion in bloque["transacciones"]:
                lista_transacciones_subir.append(transaccion)
    
    return lista_transacciones_subir

def subida_lista_transacciones(lista_diccionarios_transacciones, driver):
    """Recibe una lista de diccionarios, donde cada diccionario contiene la información de una relación transaccion a subir en Neo4J.
    Sube por lotes todos estos diccionarios a la BBDD, con un limite maximo de transacciones por lote."""
    
    total_transacciones_a_cargar = len(lista_diccionarios_transacciones)
    for i in range(0, total_transacciones_a_cargar, LIMITE_LOTE_TRANSACCIONES):
        lote = lista_diccionarios_transacciones[i : i + LIMITE_LOTE_TRANSACCIONES]
        driver.execute_query(CONSULTA_CARGA_TRANSACCIONES, lista=lote, database_="neo4j")
        logging.info("Lote cargado con éxito")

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


    # Leemos los nodos de un archivo CSV y los cargamos en la BBDD
    logging.info("Se van a cargar los datos: " + ("de prueba" if DATOS_PRUEBA else "de produccion"))
    
    logging.info("Leyendo el archivo CSV con la información de los nodos.")
    
    lista_nodos_tras_limpieza = limpieza_nodos_carteras()
    logging.info("Archivo CSV limpiado con éxito.")
    
    carga_nodos_carteras(lista_nodos_tras_limpieza, driver_Neo4J)
    logging.info("Archivo CSV cargado con éxito.")

    # Leemos las transacciones de un archivo JSON y las cargamos en la BBDD
    logging.info("Leyendo el archivo JSON con la información de las transacciones.")
    lista_transacciones = lectura_bloque_transacciones()
    logging.info("Archivo JSON leido con éxito.")

    subida_lista_transacciones(lista_transacciones, driver_Neo4J)
    logging.info("Archivo JSON subido con éxito.")

    # Cerrado de la conexion a la BBDD
    driver_Neo4J.close()
    logging.info("Cerrada la conexión con la BBDD.")

if __name__ == "__main__":
    main()
