# Monitoreo Inteligente de Aula - IoT (Semana 15)

Sistema de monitoreo ambiental basado en **ESP32 + Adafruit IO + InfluxDB 2 + Grafana + Python**, con detección de anomalías mediante umbral estadístico dinámico (media + 2 desviaciones estándar).

## Flujo de datos
`ESP32 (DHT11, LDR, HC-SR04)` → `Adafruit IO (MQTT/REST)` → `ingesta_influx.py` → `InfluxDB (bucket: iot_aula)` → `Grafana` y `alerta_dinamica.py`

## Archivos del repositorio
- `ingesta_influx.py`: Ingesta continua desde la API REST de Adafruit IO hacia InfluxDB (`Aula_UTS` y `Aula_B`).
- `alerta_dinamica.py`: Cálculo estadístico de media, desviación estándar y umbral dinámico sobre el histórico de 7 días.
- `dashboard_aula.json`: Exportación del dashboard de Grafana con 4 paneles y variable interactiva `$aula`.
- `alertas.log`: Registro histórico de las alertas disparadas durante las pruebas de anomalía.

## Requisitos y ejecución
1. Instalar **InfluxDB 2.x** (puerto `8086`, organización `UTS`, bucket `iot_aula`) y **Grafana** (puerto `3000`).
2. Instalar dependencias de Python:
   ```bash
   pip install influxdb-client requests
   ```
3. Configurar las credenciales (`AIO_USER`, `AIO_KEY`, `INFLUX_TOKEN`) en los scripts.
4. Iniciar los servidores locales `influxd.exe` y `grafana.exe server`, ejecutar `python ingesta_influx.py` y `python alerta_dinamica.py`, e importar `dashboard_aula.json` en Grafana (**Dashboards → New → Import**).
