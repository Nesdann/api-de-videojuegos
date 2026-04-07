# Recomendador de Videojuegos — Laboratorio 1 (2026)

Proyecto base para implementar la API según el contrato en `openapi.yaml`. El archivo **openapi.yaml** define los endpoints; las rutas están registradas en **app.py** y la lógica de cada una se implementa en los módulos de **src/** (usuarios, juegos, sugerencias, wikidata, filtros).

## Requisitos

- **Docker (recomendado)** para ejecutar la API y el grading sin instalar Python localmente.
- Alternativa: Python 3.10 o superior, venv y `pip install -r requirements.txt`.

## Orden sugerido de trabajo

1. **Configurar entorno y explorar el proyecto:** usá Docker (`make docker-build`, `make docker-run`) o venv y `make run`. Abrí http://localhost:5000/docs, leé el contrato de la API y probá los endpoints (aunque respondan 501). Ejecutá `make test` (o `make grade`) y leé los errores para entender qué esperan los tests. Luego implementá usuarios, lista de juegos, Wikidata y completá tests en `test_private` hasta que `make grade` pase.
2. **Usuarios:** implementar CRUD de usuarios y probar con curl.
3. **Lista de juegos:** implementar lista de juegos por usuario y filtros.
4. **Wikidata:** integrar búsqueda y mapeo desde Wikidata.
5. **Tests y calidad:** completar tests en `test_private` y asegurar que `make grade` (o `make docker-grade`) pase.

## Configuración y uso

### Con Docker (recomendado)

```bash
make docker-build
make docker-run
```

Con la API corriendo, abrí **http://localhost:5000/docs**. Para verificar tests, cobertura, lint y complejidad sin tener Python local:

```bash
make docker-grade
```

Necesitás un archivo `.env` en la raíz (copiá desde `.env.example`). Los datos se persisten en SQLite (por defecto `instance/datos.db`). Para volver a empezar con datos vacíos: `make clean-db`.

### Alternativa con venv

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # Opcional: WIKIDATA_USER_AGENT para llamadas a Wikidata
make run
```
Si no usás make: `PYTHONPATH=. python3 -m src.app`.

- `make test` — Ejecuta los tests
- `make grade` — Ejecuta el script de grading (tests + cobertura + lint + complejidad)
- `make lint` — Ruff y radon
- `make clean-db` — Borra la base SQLite para empezar de cero con datos vacíos

Los tests en **test_metrics.py** comprueban estilo (ruff) y complejidad ciclomática; si fallan, corregir el código en **src/** (refactorizar funciones demasiado largas o con muchas ramas).

##Descripción de módulos
1. usuarios.py: manejo de usuarios.
2. juegos.py: lógica del catálogo y búsquedas.
3. auth.py: autenticación, login, tokens y seguridad.
4. wikidata.py: integración con Wikidata.
5. store.py: almacenamiento de datos.
6. tests/: tests automáticos.

##Metodología de trabajo

El trabajo se dividió por módulos:

Daniel Alejandro Rojas: usuarios.py, tests privados y correcciones.
Nicolás Frattini: juegos.py y auth.py, tests privados.
Máximo Barrionuevo Mazurkievich y Santino Maldonado: wikidata.py, corrección de bugs y tests.

Todos participaron en:

debugging
revisión de código
validación mediante tests

link del video presentando nuestro trabajo
https://www.youtube.com/watch?v=3IEFSECUz6s&feature=youtu.be
## Glosario

API REST:  es un estilo de arquitectura de software que define un conjunto de reglas para que dos aplicaciones puedan comunicarse entre sí a través de Internet utilizando el protocolo HTTP
Endpoint: ruta de acceso a un recurso.
Recurso: entidad manipulada (ej: usuario).
Idempotencia: repetir una operación no cambia el resultado.
Contrato de API: especificación de endpoints, inputs y outputs.
Cobertura de tests: porcentaje del código testeado.
Complejidad ciclomática: cantidad de caminos posibles en el código.
Linter: herramienta de análisis de código.
Docker: ejecución en contenedores aislados.
Health check: endpoint para verificar estado.
Timeout: límite de tiempo de ejecución.
Variables de entorno: configuración externa al código.

##Preguntas conceptuales
API REST: sistema que expone recursos mediante HTTP.
Contrato de API: define cómo interactuar con la API.
Tests: aseguran correcto funcionamiento y evitan regresiones.
Cobertura: mide qué tanto del código está testeado.
Complejidad ciclomática: mide complejidad del flujo.
Linter: mejora calidad y consistencia del código.
Docker: permite reproducibilidad del entorno.
Debugging: se realizó mediante logs, tests y análisis del flujo.

##Decisiones de diseño

**usuarios.py(Daniel)**

Se optó por recorrer la lista de usuarios utilizando un `while` en lugar de un `for`. La decisión se basó evitar múltiples puntos de retorno dentro de una misma función. Aunque este enfoque puede resultar menos legible.

El principal desafío fue comprender el código base del proyecto, especialmente el flujo general de la aplicación y la interacción entre módulos.



**wikidata.py (Máximo y Santino)**

En este módulo se decidió utilizar iteraciones explícitas (`for`) para recorrer y procesar los datos provenientes de Wikidata, ya que la estructura de las respuestas (especialmente en `labels` y `claims`) requiere acceder a múltiples niveles anidados y manejar posibles ausencias de información.

Se optó ante datos incompletos o faltantes, devolver cadenas vacías (`""`) en caso de no encontrar ciertos atributos (como labels, descripciones, género o plataforma). Esto permite mantener un formato de salida consistente y evita errores en etapas posteriores del sistema.

Uno de los principales desafíos fue la comprensión de la estructura de datos de Wikidata y el manejo de casos en los que la API devuelve información incompleta, inconsistente o directamente ausente. Para abordarlo, se implementaron validaciones y accesos seguros a los campos (`get` encadenados), priorizando la robustez del sistema frente a posibles fallos externos.



**juegos.py (Nicolás)**

Para esta parte del proyecto decidimos apoyarnos bastante en los helpers que ya venian con el kickstart ya que resultaron muy útiles para la implementación, como fue el caso de _enriquecer_item para poblar los juegos con los datos que venian del catálogo y también _validar_body_agregar_juego() pero sobre todo _lista_y_existente fue un helper que se necesitaba bastante a la hora de implementar, ya que en la gran mayoria de casos necesitabamos acceder a los datos de juegos sobre un usuario.
En actualizar_juego_usuario por ejemplo tuvimos algunas complicaciones porque al principio la hicimos de una forma que actualizaba los datos indiscriminadamente aunque no llegase nada nuevo, entonces lo modificamos un poco para preguntar cuales eran los flags que realmente estaban cambiando y recien ahí actualizar cada uno.
Para los test de casos borde decidimos "hardcodear" algunos datos simples para poder realizar los test sin necesidad de recurrir a algunas librerias más que **pytest**. 

## Enunciado

Ver **enunciado.md** en esta carpeta para las fases del laboratorio y entregables. La **Parte 1** del enunciado (ejercicios con curl sobre Wikidata) se hace antes o en paralelo; a partir de la **Parte 2** usás este proyecto (configuración, Swagger, implementación).



# Auth.py
Para la modificación de este archivo con el fin de tener unas minimas funciones de seguridad decidimos seguir las recomendaciones del enunciado. Es por eso que para el hasheo de contraseñas utilizamos la libreria "Werkzeug" y aprovechamos de esta misma las funciones **generate_password_hash** y **check_password_hash** primero para el guardado de los datos y luego para la verificación de que efectivamente se guardan de forma segura.
Cuando comenzamos con esta parte del proyecto teniamos un conocimiento simple de lo que era el hasheo de contraseñas, sabiamos que era algo que se utilizaba normalmente para proteger datos ante fallas de seguridad. Decidimos buscar un poco como funcionaba esto y pudimos aprender que Werkzeug utiliza algo llamado "Scrypt" para guardar datos con hash, además de esto les agrega un valor aleatorio conocido como "Salt" al hash de una contraseña para casos en los que por ejemplo hay dos contraseñas iguales pero para distintos usuarios. Una contraseña hasheada se ve algo similar a esto : "ef749ff8a136bda0ff73730de53a0c8f".
En el archivo:
```python
def registrar_usuario_auth():
    """Handler para POST /auth/registro (kickstarter, INSEGURO).

    - Crea el usuario correctamente.
    - Guarda la contraseña en texto plano en password_hash (esto está mal).
    """
...
password_hash = generate_password_hash(password)

...

def login():
    """Handler para POST /auth/login (kickstarter, INSEGURO).

    - Compara la contraseña en texto plano.
    - Genera un token sin fecha de expiración útil (token_expira_en = NULL).
    """
...
 if not check_password_hash(cred["password_hash"], password):
        return jsonify({"error": "Credenciales inválidas"}), 401

```

Respecto a la expiración de tokens en el archivo lo primero que hicimos fue importar **Datetime** para poder distinguir el tiempo, intentamos tener en cuenta las autorizaciones minimas que otorga un token segun como decia el enunciado y **__token_ttl_minutes** que venia con el kickstart y daba como predeterminado un valor de 60 minutos.
La implementación que habiamos hecho en un principio era de este estilo:
```python
def login():
    """Handler para POST /auth/login (kickstarter, INSEGURO).

    - Compara la contraseña en texto plano.
    - Genera un token sin fecha de expiración útil (token_expira_en = NULL).
    """
...
token_expira_en = datetime.now() + timedelta(minutes=_token_ttl_minutes())
    actualizar_token(cred["usuario_id"], token, token_expira_en)



def obtener_usuario_actual() -> int | None:
    """Devuelve usuario_id asociado al token o None (kickstarter, sin expiración).

    - NO chequea expiración: cualquier token almacenado se considera válido.
    - Esto es inseguro; la solución final debe usar token_expira_en.
    """
...
  expiracion = data.get("token_expira_en")
    if expiracion is not None and datetime.fromisoformat(expiracion) < datetime.now():
        return None
```

Pero luego probamos algunos tests y encontrabamos que los tokens no se estaban expirando correctamente, es una de las oportunidades en el proyecto en el que consultamos con la IA el porque ocurria esto y descubrimos que era necesario distinguir zonas horarias por lo que tuvimos que importar **timezone** entonces modificamos el codigo para esto.

```python

token_expira_en = datetime.now(timezone.utc) + timedelta(minutes=_token_ttl_minutes())
    actualizar_token(cred["usuario_id"], token, token_expira_en.isoformat())

...
expiracion = data.get("token_expira_en")
    if expiracion is not None:
        if expiracion.endswith('Z'):
            expiracion = expiracion[:-1] + '+00:00'
        if datetime.fromisoformat(expiracion) < datetime.now(timezone.utc):
            return None
```
En esta nueva implementación distinguimos la zona horaria con **timezone.utc** y preveemos errores actualizando el token con el tiempo en isoformat. Luego en la parte de "obtener_usuario_actual" la expiración chequea: **if expiracion.endswith('Z')** esto es porque 'Z' es UTC entonces luego lo reescribe, luego se compara la expiración usando timezone.utc.

Para superar esto, se utilizó inteligencia artificial como herramienta de apoyo para:
- entender el flujo principal del sistema
- interpretar funciones existentes y las de mis companeros
- aclarar conceptos
- generar tests

El uso de IA se limitó a asistencia conceptual y explicación, validando manualmente cada decisión antes de incorporarla al código.