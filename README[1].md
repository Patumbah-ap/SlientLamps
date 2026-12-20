# SilentLamps

Steuere deine **TP-Link Tapo L530E** (und andere Tapo-Lampen) über eine Webseite – am Computer und am Handy.
Funktionen: an/aus, Helligkeit, warm-/kaltweiß, Farbe, „Alle an/aus“.

## Einmalig vorbereiten

1. **Python 3.11 oder neuer** installieren: https://www.python.org/downloads/
   (Windows: beim Installieren **„Add python.exe to PATH“** ankreuzen.)
2. In der **Tapo-App** auf dem Handy: *Ich → Drittanbieter-Dienste (Third-Party Services)* → **Drittanbieter-Kompatibilität** einschalten.
   Ohne diesen Schalter lassen sich manche Lampen nicht von außerhalb der App steuern.
3. Computer und Lampen müssen im **selben WLAN** sein.

## Starten

- **Windows:** Doppelklick auf `start.bat`
- **Mac / Linux:** Terminal öffnen, `bash ` tippen, die Datei `start.sh` ins Fenster ziehen, Enter.

Beim ersten Start wird alles automatisch installiert (dauert ca. eine Minute). Danach öffnet sich der Browser.

## Erste Einrichtung

1. E-Mail und Passwort deines **Tapo-Kontos** eingeben (genau wie in der App, Groß-/Kleinschreibung beachten).
2. SilentLamps sucht deine Lampen automatisch. Fertig.

Am **Handy**: Im Startfenster steht eine Adresse wie `http://192.168.1.20:5000`. Diese im Handy-Browser öffnen (gleiches WLAN) und als Lesezeichen speichern.

## Wenn etwas nicht klappt

- **Keine Lampe gefunden:** Lampe an den Strom, in der Tapo-App prüfen, dass sie online ist. Dann „Lampen suchen“ erneut drücken, oder die IP-Adresse der Lampe (Tapo-App → Lampe → Einstellungen → Geräteinfo) unter „Lampe per IP-Adresse hinzufügen“ eintragen.
- **„Nicht erreichbar“ / Anmeldefehler:** Passwort prüfen, Drittanbieter-Kompatibilität (siehe oben) einschalten. Tipp: Im Router den Lampen feste IP-Adressen geben.
- **Passwort ändern / anderes Konto:** Oben rechts „Abmelden“.

## Wichtig zur Sicherheit

- Deine Tapo-Zugangsdaten liegen nur lokal in der Datei `config.json` (sie wird **nicht** zu GitHub hochgeladen).
- Die Webseite hat keinen eigenen Passwortschutz: Jeder in deinem WLAN, der die Adresse kennt, kann die Lampen steuern. Nicht ins Internet freigeben.

## Technik

Python + [python-kasa](https://github.com/python-kasa/python-kasa) + Flask. Die Lampen werden lokal im Heimnetz angesprochen.
