# Event Publisher para Azure Event Hubs

Script en Python que genera eventos de telemetria simulada de una flota de camiones y los publica en un Azure Event Hub.

## Requisitos

- Python 3.10 o superior
- Un Azure Event Hub creado
- Una directiva SAS con permiso `Send`
- Paquete `azure-eventhub`

## Configuracion

1. Crea y activa un entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instala la dependencia:

```powershell
pip install -r requirements.txt
```

3. Crea un archivo `.env` en la raiz del proyecto:

```env
EVENTHUB_NAME=<event-hub-name>
EVENTHUB_CONN=Endpoint=sb://<namespace>.servicebus.windows.net/;SharedAccessKeyName=<policy>;SharedAccessKey=<key>
LOG_LEVEL=INFO
```

Si la cadena de conexion no incluye `EntityPath`, el script lo agrega usando `EVENTHUB_NAME`.

## Ejecucion

```powershell
.\.venv\Scripts\python.exe .\eventpublisher.py
```

El publicador envia un evento cada 2 segundos. Para detenerlo, presiona `Ctrl+C`.

## Variables de entorno

- `EVENTHUB_CONN`: cadena de conexion del namespace o del Event Hub.
- `EVENTHUB_NAME`: nombre del Event Hub. Obligatorio si `EVENTHUB_CONN` no incluye `EntityPath`.
- `LOG_LEVEL`: nivel de logging. Por defecto: `INFO`.

## Seguridad

No subas `.env` ni claves SAS al repositorio. Si una clave ya quedo expuesta en codigo o historial Git, rotala desde Azure Portal antes de publicar el repositorio.
