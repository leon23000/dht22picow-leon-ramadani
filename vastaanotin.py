from paho.mqtt import client
from config import OPISKELIJATUNNUS

BROKER = "iot.research.hamk.fi"
TOPIC = "HAMK/Fo/DHT22/" + OPISKELIJATUNNUS + "/#"

def on_connect(client, userdata, flags, reason_code, properties):
    print("Yhdistetty brokeriin")
    client.subscribe(TOPIC)

def on_message(client, userdata, msg):
    print("Aihe:", msg.topic)
    print("Viesti:", msg.payload.decode())

client = client.Client(client.CallbackAPIVersion.VERSION2)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, 1883, 60)

client.loop_forever()