# Instrucciones para levantar el proyecto
## 1. Instalar las dependencias
En primer lugar, es necesario tener instaladas las librerías de Python de las cuales depende este proyecto, con el comando: 

`pip install -r requirements.txt `

Si tu instalación de Python es antigua, es posible que tus versiones estén desactualizadas. Si alguna librería te da problemas, puedes actualizarlas para que se adecuen a las versiones definidas en requirements.txt mediante el comando : 

`pip install --force-reinstall -r requirements.txt`

## 2. Levantar la base de datos
Antes de poder trabajar con la BBDD, es necesario levantar el contenedor de Docker de Neo4j, mediante el comando:

`docker compose up -d`

## 3. Comprobar que la BBDD se ha levantado
Introduce en tu navegador la siguiente URL:

`localhost:7474`

Y utiliza las siguientes credenciales para iniciar sesión:

**Usuario:** neo4j

**Contraseña:** P@ssw0rd

Si logras introducir estas credenciales con éxito, la BBDD está funcionando correctamente.

## 4. Elegir los datos
Este proyecto cuenta con dos conjuntos de datos diferentes: Datos de prueba y datos de producción.

**Datos de prueba**: (39 nodos,  61 transacciones). Vienen con solución para que compruebes si lo estás haciendo bien.

**Datos de producción**: (500 nodos, 2.492 transacciones). No vienen con solución, son los datos sobre los que se hace el informe forense.

**Antes de ejecutar el proyecto**, necesitas elegir sobre que conjunto de datos quieres trabajar. Para ello, debes abrir el archivo `src/m1_ingesta_neo4j.py`. Al inicio del archivo hay una variable llamada `DATOS_PRUEBA`, la cual puede tener los valores True o False.

`DATOS_PRUEBA = True` -> Se cargarán los datos de prueba.

`DATOS_PRUEBA = False` -> Se cargarán los datos de producción.

Asigna el valor que quieras a la variable, y guarda los cambios en el fichero.

## 5. Cargar los datos
Una vez has asignado el valor a la variable `DATOS_PRUEBA` en `src/m1_ingesta_neo4j.py`, debes ejecutar la carga de datos, mediante el comando:

`python src/m1_ingesta_neo4j.py`

Si te sale una lista de mensajes en la consola de comandos, y al final indica que se ha cerrado la BBDD con éxito, es que se han cargado los datos correctamente.

## 6. Ejecutar tu archivo
Ya está preparado el entorno para trabajar. Ahora ya puedes ejecutar el archivo con tu código, mediante los comandos:

**Modulo 2:** `python src/m2_consultas_cypher.py`

**Modulo 3:** `python src/m3_analitica_networkx.py`

