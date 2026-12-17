#  Programaréis una consulta parametrizada que busque caminos cerrados de entre 3 y 6 saltos sobre nodos que empiecen y terminen en la misma cartera,
#  filtrando aquellas rutas donde todas las transferencias superen un importe mínimo (por ejemplo 1.0 BTC).
#  La función debe devolver la cartera origen, el número de saltos, la secuencia ordenada de nodos del anillo y el volumen total movido en el ciclo.
from neo4j import GraphDatabase
from m1_ingesta_neo4j import CREDENCIALES_NEO4J, URI_NEO4J

driver = GraphDatabase.driver(URI_NEO4J, auth=CREDENCIALES_NEO4J)


records, _, _ = driver.execute_query("""
  MATCH p=(w:Wallet)-[:TRANSFIERE*3..6]->(w)
  WHERE ALL(r IN relationships(p) WHERE r.monto_btc > $importe_min)
  RETURN w.wallet_id AS cartera_origen,
         length(p) AS numero_saltos,
         nodes(p) AS secuencia_nodos,
         reduce(total = 0.0, r IN relationships(p) | total + r.monto_btc) AS volumen_total
""", importe_min=1.0, database_="neo4j")

for r in records:
    ruta = " -> ".join(n["wallet_id"] for n in r["secuencia_nodos"])
    print(f"{ruta} ({r['numero_saltos']} saltos, {r['volumen_total']} BTC)")