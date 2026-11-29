# Proyek Mini - Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

**Nama:** Almas Yuri Aprilian
**NPM:** 2410020106
**Prodi:** Sistem Informasi
**Mata Kuliah:** Pemrograman Internet of Things

## Deskripsi
Dashboard Node-RED untuk memantau suhu dan mengontrol relay serta kecerahan LED (PWM).
Perangkat ESP32 disimulasikan dengan program Python yang berkomunikasi lewat broker Mosquitto (MQTT).

## Topik MQTT
| Topik | Arah | Isi |
|---|---|---|
| `iot/2410020106/sensor/suhu` | Python -> Node-RED | Suhu DHT22 (simulasi), dikirim tiap 3 detik |
| `iot/2410020106/aktuator/relay` | Node-RED -> Python | `ON` / `OFF` (GPIO 26) |
| `iot/2410020106/aktuator/pwm` | Node-RED -> Python | Nilai 0-255 (LED di GPIO 2) |
| `iot/2410020106/status/relay` | Python -> Node-RED | Feedback status relay |
| `iot/2410020106/status/pwm` | Python -> Node-RED | Feedback nilai PWM |

## Isi Repository
| File | Fungsi |
|---|---|
| `flow_dashboard_relay_pwm.json` | Ekspor flow Node-RED (mqtt in, ui_gauge, ui_switch, ui_slider) |
| `iot_device.py` | Program Python pengganti ESP32 (paho-mqtt 2.x) |
| `screenshots/` | Screenshot dashboard dan pengujian |
| `video/` atau tautan video | Video kontrol dari dashboard ke perangkat (maks. 60 detik) |

## Fitur Program Python
- Mengirim suhu setiap 3 detik.
- Relay: menerima `ON`/`OFF`, mengendalikan GPIO 26 (disimulasikan lewat log), perintah lain ditolak.
- PWM: menerima nilai 0-255 untuk kecerahan LED di GPIO 2 (disimulasikan), nilai di luar rentang atau bukan angka ditolak.
- Mengirim feedback status relay dan PWM ke dashboard.
- Reconnect otomatis jika broker terputus.

## Cara Menjalankan
1. Pastikan Mosquitto berjalan di `localhost:1883`.
2. Pasang dependensi: `pip install paho-mqtt`
3. Jalankan Node-RED (`node-red`), pasang node `node-red-dashboard`, lalu Import `flow_dashboard_relay_pwm.json` dan Deploy.
4. Jalankan perangkat: `python iot_device.py`
5. Buka dashboard: `http://localhost:1880/ui`

## Pengujian Manual (tanpa dashboard)
```
mosquitto_pub -h localhost -t "iot/2410020106/aktuator/relay" -m "ON"
mosquitto_pub -h localhost -t "iot/2410020106/aktuator/pwm" -m "128"
mosquitto_sub -h localhost -t "iot/2410020106/#" -v
```
