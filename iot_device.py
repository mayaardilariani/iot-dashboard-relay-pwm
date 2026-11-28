"""
Simulasi perangkat IoT (pengganti ESP32) - Proyek Mini Pertemuan 10
Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

Fungsi:
1. Mengirim data suhu (simulasi DHT22) setiap 3 detik
2. Menerima perintah relay "ON"/"OFF"  -> mengendalikan GPIO 26 (disimulasikan)
3. Menerima nilai PWM 0-255            -> mengatur kecerahan LED di GPIO 2 (disimulasikan)
4. Mengirim feedback status relay & PWM kembali ke broker

Jalankan : python iot_device.py
Berhenti : Ctrl + C
"""

import random
import threading
import time

import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
NIM = "2410020050"             # ganti dengan NIM/NPM kamu

MQTT_BROKER = "localhost"      # Mosquitto lokal
MQTT_PORT = 1883
MQTT_CLIENT_ID = f"PythonDevice-{NIM}"

TOPIC_SUHU = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM = f"iot/{NIM}/aktuator/pwm"
TOPIC_STATUS_RELAY = f"iot/{NIM}/status/relay"   # feedback
TOPIC_STATUS_PWM = f"iot/{NIM}/status/pwm"       # feedback

GPIO_RELAY = 26                # relay
GPIO_LED_PWM = 2               # LED PWM
INTERVAL_PUBLISH = 3           # detik

# ================= STATE PERANGKAT =================
relay_state = "OFF"
pwm_value = 0


# ================= PEMBACAAN SENSOR =================
def baca_suhu():
    """
    Simulasi pembacaan suhu DHT22.
    Untuk DHT22 asli di Raspberry Pi, ganti dengan:
        import Adafruit_DHT
        hum, temp = Adafruit_DHT.read_retry(Adafruit_DHT.DHT22, 4)
        return round(temp, 1) if temp is not None else None
    """
    return round(27.0 + random.uniform(-3.0, 8.0), 1)


# ================= AKTUATOR =================
def set_relay(state, client):
    global relay_state
    relay_state = state
    # Di ESP32:  digitalWrite(26, state == "ON" ? HIGH : LOW);
    print(f"[AKTUATOR] GPIO {GPIO_RELAY} (relay) -> {state}")
    client.publish(TOPIC_STATUS_RELAY, state, qos=0)
    print(f"[MQTT] Publish status: {TOPIC_STATUS_RELAY} -> {state}")


def set_pwm(nilai, client):
    global pwm_value
    pwm_value = nilai
    persen = round(nilai / 255 * 100)
    bar = "#" * (persen // 5)
    # Di ESP32:  ledcWrite(2, nilai);
    print(f"[AKTUATOR] GPIO {GPIO_LED_PWM} (LED PWM) -> {nilai}/255 ({persen}%) [{bar:<20}]")
    client.publish(TOPIC_STATUS_PWM, str(nilai), qos=0)
    print(f"[MQTT] Publish status: {TOPIC_STATUS_PWM} -> {nilai}")


# ================= CALLBACK MQTT =================
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[MQTT] Terhubung ke broker")
        # subscribe di on_connect supaya otomatis aktif lagi setelah reconnect
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
        print(f"[MQTT] Subscribe ke topik: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe ke topik: {TOPIC_PWM}")
        # kirim status awal supaya dashboard sinkron
        client.publish(TOPIC_STATUS_RELAY, relay_state, qos=0)
        client.publish(TOPIC_STATUS_PWM, str(pwm_value), qos=0)
    else:
        print(f"[MQTT] Gagal terhubung, kode: {reason_code}")


def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8", errors="ignore").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic == TOPIC_RELAY:
        perintah = payload.upper()
        if perintah in ("ON", "1"):
            set_relay("ON", client)
        elif perintah in ("OFF", "0"):
            set_relay("OFF", client)
        else:
            print(f"[AKTUATOR] Perintah relay tidak dikenal: {payload}")

    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
        except ValueError:
            print(f"[AKTUATOR] Nilai PWM tidak valid: {payload}")
            return
        nilai = max(0, min(255, nilai))      # batasi 0-255
        set_pwm(nilai, client)


def on_disconnect(client, userdata, flags, reason_code, properties):
    print(f"[MQTT] Terputus (kode: {reason_code}). Mencoba reconnect...")


# ================= THREAD PUBLISH SENSOR =================
def publish_loop(client):
    """Loop terpisah agar publish sensor tidak memblokir penerimaan perintah."""
    while True:
        try:
            suhu = baca_suhu()
            if suhu is not None and client.is_connected():
                client.publish(TOPIC_SUHU, str(suhu), qos=0)
                print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} C")
        except Exception as e:       # supaya thread tidak mati
            print(f"[SENSOR] Error: {e}")
        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=MQTT_CLIENT_ID)
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT} ...")
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    client.loop_start()              # network loop di background (non-blocking)
    time.sleep(1)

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
