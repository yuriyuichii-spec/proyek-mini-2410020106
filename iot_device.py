"""
Proyek Mini Materi 10 - Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu
Simulasi perangkat ESP32 dengan Python (paho-mqtt 2.x).

Fungsi:
1. Mengirim data suhu DHT22 (simulasi) setiap 3 detik
2. Menerima perintah relay ("ON"/"OFF") dan mengendalikan GPIO 26 (simulasi)
3. Menerima nilai PWM (0-255) dan mengatur kecerahan LED pada GPIO 2 (simulasi)
4. Mengirim feedback status relay dan PWM ke broker
"""

import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
NIM = "2410020106"

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_CLIENT_ID = f"PythonDevice-{NIM}"

TOPIC_SUHU = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM = f"iot/{NIM}/aktuator/pwm"
TOPIC_STATUS_RELAY = f"iot/{NIM}/status/relay"   # feedback relay
TOPIC_STATUS_PWM = f"iot/{NIM}/status/pwm"       # feedback PWM

PIN_RELAY = 26        # GPIO 26 -> relay
PIN_LED_PWM = 2       # GPIO 2  -> LED (PWM)
PWM_MIN, PWM_MAX = 0, 255

INTERVAL_PUBLISH = 3  # detik

# ================= STATE (simulasi GPIO) =================
relay_state = "OFF"
pwm_value = 0


# ================= SIMULASI GPIO =================
def gpio_write_relay(state):
    level = "HIGH" if state == "ON" else "LOW"
    print(f"[GPIO {PIN_RELAY}] Relay {state} (pin {level})")


def gpio_write_pwm(value):
    persen = round(value / PWM_MAX * 100)
    print(f"[GPIO {PIN_LED_PWM}] PWM = {value}/{PWM_MAX} (kecerahan {persen}%)")


# ================= CALLBACK MQTT (API versi 2) =================
def on_connect(client, userdata, flags, reason_code, properties):
    if not reason_code.is_failure:
        print("[MQTT] Terhubung ke broker")
        # Subscribe di sini agar otomatis diulang setelah reconnect
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
        print(f"[MQTT] Subscribe: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe: {TOPIC_PWM}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {reason_code}")


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"[MQTT] Terputus (kode: {reason_code}). Mencoba reconnect...")


def on_message(client, userdata, msg):
    global relay_state, pwm_value
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_RELAY:
        if payload.upper() == "ON":
            relay_state = "ON"
        elif payload.upper() == "OFF":
            relay_state = "OFF"
        else:
            print(f"[RELAY] Perintah tidak dikenal: {payload}")
            return
        gpio_write_relay(relay_state)
        client.publish(TOPIC_STATUS_RELAY, relay_state)
        print(f"[MQTT] Publish status: {TOPIC_STATUS_RELAY} -> {relay_state}")

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
        except ValueError:
            print(f"[PWM] Nilai tidak valid: {payload}")
            return
        if not PWM_MIN <= nilai <= PWM_MAX:
            print(f"[PWM] Di luar rentang {PWM_MIN}-{PWM_MAX}: {nilai}")
            return
        pwm_value = nilai
        gpio_write_pwm(pwm_value)
        client.publish(TOPIC_STATUS_PWM, str(pwm_value))
        print(f"[MQTT] Publish status: {TOPIC_STATUS_PWM} -> {pwm_value}")


# ================= PEMBACAAN SENSOR =================
def baca_suhu_dht22():
    """Simulasi pembacaan suhu DHT22 (sekitar 28 derajat C)."""
    return round(28.0 + random.uniform(-2.0, 2.0), 1)


def publish_loop(client):
    """Kirim suhu setiap INTERVAL_PUBLISH detik."""
    while True:
        suhu = baca_suhu_dht22()
        if client.is_connected():
            client.publish(TOPIC_SUHU, str(suhu))
            print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")
        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311,
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    client.connect_async(MQTT_BROKER, MQTT_PORT, keepalive=60)  # tidak crash jika broker belum menyala
    client.loop_start()

    threading.Thread(target=publish_loop, args=(client,), daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
