# Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

Proyek Mini (Penugasan Individu) Pertemuan 10 - Pemrograman Internet of Things (SIF1502)

- Nama : Maya Ardila Riani
- NPM  : 2410020050

Dashboard Node-RED menampilkan suhu, mengontrol relay (ON/OFF), dan mengatur kecerahan LED (PWM 0-255)
pada perangkat melalui MQTT. Perangkat disimulasikan dengan skrip Python (pengganti ESP32).

## Arsitektur

```
Python (pengganti ESP32)  <--MQTT-->  Mosquitto (localhost:1883)  <--MQTT-->  Node-RED Dashboard (/ui)
  - kirim suhu tiap 3 detik                                                    - ui_gauge  : suhu
  - relay  -> GPIO 26                                                          - ui_switch : relay
  - PWM    -> GPIO 2                                                           - ui_slider : PWM
```

## Topik MQTT

| Fungsi | Topik | Arah |
|---|---|---|
| Suhu | `iot/2410020050/sensor/suhu` | Perangkat -> Node-RED |
| Kontrol relay ("ON"/"OFF") | `iot/2410020050/aktuator/relay` | Node-RED -> Perangkat |
| Kontrol PWM (0-255) | `iot/2410020050/aktuator/pwm` | Node-RED -> Perangkat |
| Status relay (feedback) | `iot/2410020050/status/relay` | Perangkat -> Node-RED |
| Status PWM (feedback) | `iot/2410020050/status/pwm` | Perangkat -> Node-RED |

## Isi repo

| File | Keterangan |
|---|---|
| `flows/flow_kontrol_relay.json` | Flow Node-RED (mqtt in, ui_gauge, ui_switch, ui_slider, mqtt out, feedback status) |
| `iot_device.py` | Kode perangkat (Python): suhu 3 detik, relay GPIO 26, PWM GPIO 2 |
| `docs/` | Screenshot dashboard dan video demo |

## Cara menjalankan

1. Pasang pustaka: `python -m pip install paho-mqtt`
2. Pasang node dashboard di Node-RED: **Manage Palette -> Install -> `node-red-dashboard`**
3. Jalankan broker: `mosquitto -v`
4. Jalankan Node-RED: `node-red`, buka `http://localhost:1880`
5. Menu -> **Import** -> pilih `flows/flow_kontrol_relay.json` -> **Import** -> **Deploy**
6. Jalankan perangkat: `python iot_device.py`
7. Buka dashboard: `http://localhost:1880/ui`

## Pengujian

- Gauge suhu berubah tiap 3 detik.
- Switch **Relay** ON -> terminal Python menampilkan `GPIO 26 (relay) -> ON`, lalu **Status Relay** di dashboard berubah ON (feedback).
- Slider **PWM LED** digeser -> terminal Python menampilkan `GPIO 2 (LED PWM) -> nilai/255`, lalu **Nilai PWM** berubah.

## Bukti

- Screenshot dashboard: `docs/dashboard.png`
![Dashboard](docs/dashboard.png)
- Video demo (maks. 60 detik): `docs/demo.mp4`
Link Google Drive : https://drive.google.com/file/d/1gO7BmyF_kupJMndC9N642xQQ9NW7vkZV/view?usp=drivesdk

## Catatan

- Pada ESP32 sungguhan, baris di `set_relay()` dan `set_pwm()` diganti dengan `digitalWrite(26, ...)` dan `ledcWrite(2, ...)` (komentar contoh ada di kode).
- Pastikan topik di Node-RED dan di kode Python **sama persis** (termasuk NPM).
