import time
import json
import random
import os
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def cargar_env(ruta=BASE_DIR / ".env"):
    env_path = Path(ruta)
    if not env_path.exists():
        return

    for linea in env_path.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue

        clave, valor = linea.split("=", 1)
        clave = clave.strip()
        valor = valor.strip().strip('"').strip("'")
        os.environ.setdefault(clave, valor)

cargar_env()

EVENTHUB_NAME = os.environ.get("EVENTHUB_NAME")
CONNECTION_STR = os.environ.get("EVENTHUB_CONN")
if not CONNECTION_STR:
    raise SystemExit(
        "Falta configurar EVENTHUB_CONN.\n"
        f"Edita el archivo {BASE_DIR / '.env'} y agrega tu cadena de conexion real.\n"
        "Puedes usar .env.example como referencia."
    )

if "EntityPath=" not in CONNECTION_STR:
    if not EVENTHUB_NAME:
        raise SystemExit(
            "Falta configurar EVENTHUB_NAME.\n"
            "Agregalo en .env o usa una cadena EVENTHUB_CONN que ya incluya EntityPath."
        )
    CONNECTION_STR = CONNECTION_STR.rstrip(";") + f";EntityPath={EVENTHUB_NAME}"

LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=LOG_LEVEL)
logging.getLogger("azure.eventhub").setLevel(LOG_LEVEL)
logging.getLogger("uamqp").setLevel(LOG_LEVEL)

try:
    from azure.eventhub import EventHubProducerClient, EventData
    from azure.eventhub.exceptions import AuthenticationError
except ModuleNotFoundError as exc:
    if exc.name and exc.name.startswith("azure"):
        raise SystemExit(
            "Falta instalar la dependencia azure-eventhub.\n"
            "Activa el entorno virtual o ejecuta: pip install -r requirements.txt"
        ) from None
    raise

def generar_telemetria():
    camiones = ["CAM-001", "CAM-002", "CAM-003", "CAM-004"]
    datos = {
        "vehiculo_id": random.choice(camiones),
        "temperatura_motor": round(random.uniform(80.0, 115.0), 2),
        "velocidad_kmh": random.randint(60, 110),
        "rpm": random.randint(1500, 3500),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    return datos

print("Iniciando simulación de flota...")
print("Configuración de Event Hub cargada desde el entorno.")
try:
    with EventHubProducerClient.from_connection_string(CONNECTION_STR) as producer:
        try:
            while True:
                event_data_batch = producer.create_batch()
                telemetria = generar_telemetria()

                event_data_batch.add(EventData(json.dumps(telemetria)))
                producer.send_batch(event_data_batch)

                print(f"Enviado: {telemetria}")
                time.sleep(2)
        except KeyboardInterrupt:
            print("Simulación detenida por usuario.")
        except Exception as e:
            print("Error durante el envío:", e)
except AuthenticationError as e:
    print("Error de autenticación con Event Hub:\n", e)
    print("Comprueba la cadena de conexión, la directiva SAS y si la propiedad EntityPath coincide con el nombre del Event Hub.")
except Exception as e:
    print("Error al crear el cliente EventHubProducerClient:\n", e)
