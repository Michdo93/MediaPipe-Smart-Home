# MediaPipe-Smart-Home

Begleit-Repository zum Buch **„Smart Home & MediaPipe“** von Michael Christian Dörflinger
(Reihe „Smart Home & X“). Eine gewöhnliche Kamera, Google MediaPipe und openHAB 5:
Hände, Gesten, Gesichter, Körperhaltungen und Personen erkennen und daraus Befehle und
Zustände für das Smart Home machen – lokal, ohne Cloud.

## Voraussetzungen

- Python 3.10 oder neuer, getestet mit Python 3.13, MediaPipe 1.5.0 und OpenCV 5.1
- Eine Kamera: USB-Webcam, Raspberry-Pi-Kamera, IP-Kamera (RTSP) oder eine Videodatei
- openHAB 5 mit API-Token (Main UI → Profil → API-Tokens)
- [python-openhab-rest-client](https://pypi.org/project/python-openhab-rest-client/) ab 21.4.1

## Installation

```bash
git clone https://github.com/Michdo93/MediaPipe-Smart-Home.git
cd MediaPipe-Smart-Home
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
bash 03-installation/modelle_laden.sh      # Modelle nach models/
bash 03-installation/testdaten_laden.sh    # Fotos und Testvideo nach testdaten/
python3 03-installation/pruefen.py         # alles da?
```

## Zugangsdaten

```bash
cp config/config.example.yaml config/config.yaml
```

Adresse und Token in `config/config.yaml` eintragen oder als Umgebungsvariablen
`OPENHAB_URL` und `OPENHAB_TOKEN` setzen. `config/config.yaml` steht in `.gitignore`.

## openHAB vorbereiten

Die Dateien aus `00-virtuelle-geraete/openhab/` in die gleichnamigen Ordner der
openHAB-Konfiguration kopieren. Sie legen virtuelle Lampen, Multimedia-Geräte, Rollläden
und die Items für die Kamera-Erkennung an (Kapitel 21). Die Kapitel 17 und 19 bringen
eigene Items in ihrem Unterordner `openhab/` mit.

Testbilder und -videos lädt `03-installation/testdaten_laden.sh`: Handfotos (rps),
`vtest.avi` aus OpenCV und Fotos/Clips aus
[google-ai-edge/mediapipe-samples](https://github.com/google-ai-edge/mediapipe-samples)
(Apache 2.0). Weitere Testvideos erzeugen die Skripte `09-bewegte-gesten/testvideos_erzeugen.py`
und `*/testvideo_*.sh`.

## Inhalt

| Kapitel | Ordner | Inhalt |
|---|---|---|
| 3 | `03-installation/` | Modelle und Testdaten laden, Installation prüfen |
| 4 | `04-bilder/` | Kamera, Videodatei oder Bilderordner öffnen, Standbilder aufnehmen |
| 5 | `05-landmarken/` | Koordinaten der Landmarken, Laufmodi IMAGE/VIDEO/LIVE_STREAM |
| 6 | `06-haende/` | Hand Landmarker: Hände zeigen und auswerten |
| 7 | `07-finger/` | Finger zählen über Gelenkwinkel |
| 8 | `08-gesten/` | Gesture Recognizer mit den eingebauten Gesten |
| 9 | `09-bewegte-gesten/` | Wischen, Kreis, Dreh-Dimmer, Testvideos |
| 10 | `10-eigene-gesten/` | eigene Gesten: k-NN auf Landmarken, Model Maker |
| 11 | `11-gesichter/` | Face Detector, Blickrichtung, Gesichter verpixeln |
| 12 | `12-face-landmarker/` | Kopfhaltung, Blendshapes, Mimik im Video |
| 13 | `13-pose/` | Pose Landmarker, Bild- und Weltkoordinaten, lite/full |
| 14 | `14-haltungen/` | Haltungen erkennen und an openHAB melden |
| 15 | `15-bewegungen/` | Wiederholungen zählen (Schritte) |
| 16 | `16-personen/` | Personen zählen, Privatsphäre-Maske |
| 17 | `17-zonen/` | Zonen im Bild, Personen je Zone, Region of Interest |
| 18 | `18-entprellen/` | Bestätigung und Hysterese |
| 19 | `19-mehrere/` | mehrere Personen und Kameras |
| 20 | `20-raspberry-pi/` | Rechenzeiten der Tasks messen |
| 21 | `21-items/` | Items in openHAB prüfen |
| 22 | `22-rest/` | Gesten per REST an openHAB senden, Profile |
| 23 | `23-eventstream/` | Rückkanal über den Eventstream (Privatsphäre-Schalter) |
| 24 | `24-gestenschalter/` | Projekt: Gestenschalter fürs Wohnzimmer |
| 25 | `25-zeigen/` | Projekt: auf eine Lampe zeigen |
| 26 | `26-leselicht/` | Projekt: Leselicht |
| 27 | `27-ergonomie/` | Projekt: Ergonomie-Wächter am Schreibtisch |
| 28 | `28-profile/` | Projekt: Profile für Bewohner |
| 29 | `29-fitness/` | Projekt: Kniebeugen-Zähler mit Tagesziel |
| 30 | `30-dauerbetrieb/` | Dienst mit systemd, Privatsphäre, Neustart |
| A | `anhang-a-tiefenkameras/` | Landmarken mit Tiefenbildern verbinden |
| B | `anhang-b-fehlersuche/` | Zeitstempel-Fehler im Laufmodus VIDEO |

Gemeinsame Bausteine liegen im Paket `mpsmarthome/` (Quellen, Tasks, Zeichnen,
Handformen, Bewegung, Körper, Haltung, Kopf, Zähler, Zeigen, Profile, Tiefe,
Entprellen, Zonen, Schalter, REST-Anbindung, Konfiguration).

Alle Programme zeigen mit `--help` ihre Optionen. Die meisten laufen ohne Kamera mit
`--quelle testdaten/vtest.avi` oder einem Bilderordner wie `--quelle testdaten/rps/paper`.

## Lizenz

MIT, siehe [LICENSE](LICENSE). Die Modelle von Google stehen unter Apache 2.0 und werden
nicht mitgeliefert, sondern von `modelle_laden.sh` heruntergeladen.

## Unterstützen

Wenn Ihnen das Buch oder dieses Repository hilft, freue ich mich über einen Kaffee:
[buymeacoffee.com/Michdo93](https://buymeacoffee.com/Michdo93)
