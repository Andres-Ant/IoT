import statistics
from datetime import datetime
from influxdb_client import InfluxDBClient

INFLUX_URL = "http://localhost:8086"
INFLUX_TOKEN = "TU_TOKEN_AQUI"  # El mismo que pusiste en ingesta_influx.py
INFLUX_ORG = "UTS"
INFLUX_BUCKET = "iot_aula"

client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
query_api = client.query_api()

def obtener_datos(aula, inicio, fin):
    flux = f'''
    from(bucket: "{INFLUX_BUCKET}")
      |> range(start: {inicio}, stop: {fin})
      |> filter(fn: (r) => r["_measurement"] == "monitoreo_ambiental")
      |> filter(fn: (r) => r["aula"] == "{aula}")
      |> filter(fn: (r) => r["_field"] == "temperatura")
    '''
    return [r.get_value() for tabla in query_api.query(flux) for r in tabla.records]

def evaluar(aula):
    historico = obtener_datos(aula, "-7d", "-2m")
    reciente = obtener_datos(aula, "-2m", "now()")

    if len(historico) < 2 or not reciente:
        print(f"[{aula}] Faltan datos suficientes en los últimos minutos.")
        return

    mu = statistics.fmean(historico)
    sd = statistics.stdev(historico)
    umbral = mu + (2 * sd)
    actual = statistics.fmean(reciente)
    z = (actual - mu) / sd if sd > 0 else 0

    print(f"\n--- Análisis {aula} ---")
    print(f"Media (μ): {mu:.2f} °C | Desv. Est. (σ): {sd:.2f} °C | Umbral (μ+2σ): {umbral:.2f} °C")
    print(f"Temperatura actual: {actual:.2f} °C (z = {z:.2f})")

    if actual > umbral:
        alerta = (f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ALERTA DINÁMICA en {aula}: "
                  f"Actual {actual:.2f} °C > Umbral {umbral:.2f} °C (μ={mu:.2f}, σ={sd:.2f})")
        print("🚨 " + alerta)
        with open("alertas.log", "a", encoding="utf-8") as f:
            f.write(alerta + "\n")
    else:
        print("✅ Estado NORMAL")

evaluar("Aula_UTS")
evaluar("Aula_B")