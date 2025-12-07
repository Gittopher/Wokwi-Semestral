import requests
import time
import psycopg2

# --- CONFIGURACIÓN THINGSPEAK ---
WRITE_API_KEY = "OWIL4M6763V7RCY1"   # ← ESTA ES LA CORRECTA
BASE_URL = "https://api.thingspeak.com/update"

# --- CONEXIÓN DIRECTA A NEON ---
print("Conectando a NeonDB...")

conn = psycopg2.connect(
    dbname="neondb",
    user="neondb_owner",
    password="npg_YtCgLIAlw70U",
    host="ep-little-bar-a4ksgv35-pooler.us-east-1.aws.neon.tech",
    port="5432",
    sslmode="require"
)
cur = conn.cursor()

print("Conexión establecida con NeonDB.")
print("Iniciando thingspeak_sender.py ...")
print("Enviando datos a ThingSpeak cada 30 segundos...\n")

while True:
    try:
        cur.execute("""
            SELECT temperatura, humedad, luminosidad
            FROM lecturas_sensores
            ORDER BY fecha_hora DESC
            LIMIT 1
        """)
        fila = cur.fetchone()

        if fila:
            temperatura, humedad, luz = fila
            print(f"Última lectura → Temp={temperatura}, Hum={humedad}, Luz={luz}")

            temperatura = float(temperatura)
            humedad = float(humedad)
            luz = int(luz)

            url = (
                f"{BASE_URL}"
                f"?api_key={WRITE_API_KEY}"
                f"&field1={temperatura}"
                f"&field2={humedad}"
                f"&field3={luz}"
            )

            print("URL enviada:")
            print(url)

            r = requests.get(url)
            print("HTTP:", r.status_code, "Respuesta:", r.text, "\n")

        else:
            print("❌ No hay datos todavía.\n")

    except Exception as e:
        print("Error:", e)

    time.sleep(10)   # mínimo 15 segundos para ThingSpeak Free
