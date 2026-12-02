# 5. Harjoitus: Pico W:n etäohjaus

import network
import time
import dht
import machine
import socket

from umqtt.simple import MQTTClient
from config import SSID, PASSWORD, OPISKELIJATUNNUS

# MQTT-broker ja aiheet
BROKER = "iot.research.hamk.fi"

TOPIC_LAMPOTILA = ("HAMK/Fo/DHT22/" + OPISKELIJATUNNUS + "/lampotila").encode()
TOPIC_KOSTEUS = ("HAMK/Fo/DHT22/" + OPISKELIJATUNNUS + "/kosteus").encode()

# Otetaan DHT22-anturi ja LED käyttöön
sensor = dht.DHT22(machine.Pin(21))
led = machine.Pin("LED", machine.Pin.OUT)
led.off()

# Yhdistetään hotspot-verkkoon
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Yhdistetään verkkoon...")

while not wlan.isconnected():
    time.sleep(1)

ip = wlan.ifconfig()[0]

print("Yhdistetty verkkoon!")
print("IP-osoite:", ip)

# Luodaan MQTT-asiakas
client = MQTTClient(
    ("dht22-" + OPISKELIJATUNNUS).encode(),
    BROKER,
    keepalive=60
)

# Luodaan HTTP-palvelin
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]

server = socket.socket()
server.bind(addr)
server.listen(1)

print("HTTP-palvelin käynnissä")
print("Avaa selaimessa: http://" + ip)

# Luodaan HTML-sivu
html = """
<html>
<head>
    <meta charset="UTF-8">
</head>
<body>
    <h1>FoCarin etäohjaus</h1>
    <p>IP-osoite: """ + ip + """</p>
    <p><a href="/mittaa"><button>Lähetä mittausarvot</button></a></p>
</body>
</html>
"""

# Vastaanotetaan HTTP-pyyntöjä
while True:

    conn, addr = server.accept()

    request = conn.recv(1024).decode()

    # Tarkistetaan painettiinko painiketta
    if "GET /mittaa " in request:

        print("-------------------------")
        print("Painiketta painettu")

        # Sytytetään LED
        led.on()

        # Luetaan anturin mittaustulokset
        sensor.measure()

        lampotila = sensor.temperature()
        kosteus = sensor.humidity()

        print("Lämpötila:", lampotila, "°C")
        print("Kosteus:", kosteus, "%")

        # Lähetetään MQTT-viestit
        client.connect()

        client.publish(TOPIC_LAMPOTILA, str(lampotila).encode())
        print("MQTT: Lämpötila lähetetty")

        client.publish(TOPIC_KOSTEUS, str(kosteus).encode())
        print("MQTT: Kosteus lähetetty")

        client.disconnect()

        # Sammutetaan LED kahden sekunnin kuluttua
        time.sleep(2)
        led.off()

        print("LED sammutettu")

    # Lähetetään HTML-sivu selaimeen
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)

    conn.close()