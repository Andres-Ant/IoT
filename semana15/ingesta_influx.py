import time
import random
import requests
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# --- CONFIGURACIÓN ADAFRUIT IO ---
AIO_USER = "Andres_Ant"
AIO_KEY = "TU_CLAVE_AQUI"  # Reemplazar por tu llave real (no subir a GitHub)
FEEDS = ["temperatura", "humedad", "luminosidad", "distancia"]

# --- CONFIGURACIÓN INFLUXDB ---
INFLUX_URL = "http://localhost:8086"
INFLUX_TOKEN = "TU_CLAVE_AQUI"
INFLUX_ORG = "UTS"
INFLUX_BUCKET = "iot_aula"

client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = client.write_api(write_options=SYNCHRONOUS)

def transferir_datos():
    headers = {"X-AIO-Key": AIO_KEY}
    puntos = []

    for feed in FEEDS:
        url = f"https://io.adafruit.com/api/v2/{AIO_USER}/feeds/{feed}/data/last"
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            dato = resp.json()
            try:
                valor = float(dato["value"])
                # 1. Dato real del ESP32 -> Aula_UTS
                p_uts = Point("monitoreo_ambiental") \
                    .tag("aula", "Aula_UTS") \
                    .field(feed, valor)
                puntos.append(p_uts)

                # 2. Dato paralelo simulado para comparativa -> Aula_B
                if feed == "temperatura":
                    valor_aula_b = round(valor + random.uniform(-1.8, 2.2), 1)
                    p_b = Point("monitoreo_ambiental") \
                        .tag("aula", "Aula_B") \
                        .field("temperatura", valor_aula_b)
                    puntos.append(p_b)
            except ValueError:
                continue

    if puntos:
        write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=puntos)
        print(f"[OK] {len(puntos)} puntos escritos en InfluxDB (Aula_UTS y Aula_B)")

print("Iniciando puente Adafruit IO -> InfluxDB...")
while True:
    try:
        transferir_datos()
    except Exception as e:
        print(f"[ERROR] {e}")
    time.sleep(15)