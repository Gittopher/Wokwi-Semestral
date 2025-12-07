# mqtt_to_neon.py
import psycopg2
import paho.mqtt.client as mqtt

print("Iniciando script mqtt_to_neon.py...")

# ---------- CLASE O.O. PARA NEON ----------
class InvernaderoDB:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname="neondb",
            user="neondb_owner",
            password="npg_YtCgLIAlw70U",  # tu password de Neon
            host="ep-little-bar-a4ksgv35-pooler.us-east-1.aws.neon.tech",
            port="5432",
            sslmode="require"
        )
        self.cur = self.conn.cursor()
        print("Conectado correctamente a InvernaderoDB!")

    def insertar_lectura(self, temperatura, humedad, luminosidad):
        sql = """
            INSERT INTO lecturas_sensores (temperatura, humedad, luminosidad)
            VALUES (%s, %s, %s)
        """
        self.cur.execute(sql, (temperatura, humedad, luminosidad))
        self.conn.commit()

    def cerrar(self):
        self.cur.close()
        self.conn.close()
        print("Conexión cerrada a InvernaderoDB")


# ---------- INSTANCIA GLOBAL DE BD ----------
db = InvernaderoDB()

estado = {
    "temperatura": None,
    "humedad": None,
    "luminosidad": None,
}

def guardar_lectura_si_completa():
    """Guarda en Neon cuando ya tenemos temp + hum + luz."""
    if None in estado.values():
        return

    db.insertar_lectura(
        estado["temperatura"],
        estado["humedad"],
        estado["luminosidad"],
    )
    print("✅ Lectura guardada en Neon:", estado)


# ---------- CALLBACKS MQTT ----------
def on_connect(client, userdata, flags, rc, properties=None):
    print("MQTT conectado, código:", rc)
    client.subscribe("invernadero/temperatura")
    client.subscribe("invernadero/humedad")
    client.subscribe("invernadero/luz")
    client.subscribe("invernadero/estado")


def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    print(f"📩 Mensaje recibido: {topic} -> {payload}")

    if topic == "invernadero/temperatura":
        try:
            estado["temperatura"] = float(payload)
        except ValueError:
            print("Temperatura inválida:", payload)

    elif topic == "invernadero/humedad":
        try:
            estado["humedad"] = float(payload)
        except ValueError:
            print("Humedad inválida:", payload)

    elif topic == "invernadero/luz":
        try:
            estado["luminosidad"] = int(payload)
        except ValueError:
            print("Luz inválida:", payload)

    guardar_lectura_si_completa()


# ---------- CLIENTE MQTT ----------
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

print("Conectando a broker MQTT...")
client.connect("broker.hivemq.com", 1883, 60)

print("Escuchando MQTT y guardando en Neon...")
try:
    client.loop_forever()
finally:
    db.cerrar()
