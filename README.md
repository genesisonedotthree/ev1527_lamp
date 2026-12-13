<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/ev1527_lamp/brand/dark_logo@2x.png" width="300">
  <img alt="EV1527 24-Key RGB+CCT Lamp Logo" src="custom_components/ev1527_lamp/brand/logo@2x.png" width="300">
</picture>

# EV1527 24-Key RGB+CCT Lamp for Home Assistant

[![Öffne EV1527 24-Key RGB+CCT Lamp im Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=genesisonedotthree&repository=ev1527_lamp&category=integration)

Eine Home Assistant Custom Integration für 433-MHz-Akkulampen und LED-Controller, die mit der weit verbreiteten **24-Tasten EV1527 RGB+CCT Funkfernbedienung** gesteuert werden.

Statt 24 einzelne Taster-Entitäten verwalten zu müssen, bündelt diese Integration alle Befehle in einer einzigen, vollwertigen **Light-Entität** inklusive Zustandsspeicherung, 6-Stufen-Dimmer, 15 Farben, 3 Weißtönen und Kalibrierung nach manuellem Wiedereinschalten.

## ✨ Funktionen

* **Einheitliche Licht-Entität:** Ein/Aus, Farbauswahl (15 Farben der Fernbedienung), 3 Weißtöne (2700 K Warmweiß, 4000 K Tagweiß/M, 6500 K Kaltweiß) und „Auto Loop“-Effekt.
* **Intelligenter 6-Stufen-Dimmer:** Berechnet die Differenz zwischen aktueller und gewünschter Helligkeitsstufe (1–6) und sendet automatisch die exakt benötigte Anzahl an `Heller`- oder `Dunkler`-Impulsen.
* **Zustandsspeicherung (`RestoreEntity`):** Merkt sich Ein/Aus-Zustand, Helligkeit, Farbe und Farbtemperatur dauerhaft über Home-Assistant-Neustarts hinweg und verhindert versehentliches Toggeln beim doppelten Ein- oder Ausschalten.
* **Kalibrierungs-Button:** Jedes Gerät bringt einen Button *„Kalibrieren (Startzustand)“* mit, der die internen Werte ohne Funksignal auf **An, Warmweiß, Stufe 3** zurücksetzt (praktisch nach leerem Akku und manuellem Wiedereinschalten).
* **Multi-Sender-Unterstützung:** Funktioniert out-of-the-box ohne Anlernen einer Fernbedienung mit:
  * **Radio Frequency Integration (Home Assistant 2026.5+):** Nutzt das offizielle `rf_protocols`-Protokollpaket für native RF-Transmitter (z. B. ESPHome RF-Proxys oder native Broadlink-RF-Transmitter).
  * **RFLink UI (HACS):** Sendet über `rflink_ui.send_command`.
  * **Broadlink RM4 Pro (über Remote-Entität):** Generiert automatisch die passenden 433-MHz-Base64-Pakete für `remote.send_command`.
  * **RFLink (Legacy YAML):** Sendet über `rflink.send_command`.

---

## 📦 Installation

### Option 1: One-Click-Installation über Home Assistant Marketplace / HACS (Empfohlen)
1. Klicke oben auf das Badge **„Open your Home Assistant instance“**:
   [![Öffne EV1527 24-Key RGB+CCT Lamp im Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=genesisonedotthree&repository=ev1527_lamp&category=integration)
2. Bestätige in deiner Home Assistant Instanz das Hinzufügen des Repositories und klicke auf **Herunterladen**.
3. Starte Home Assistant neu.

### Option 2: Manuelles Hinzufügen in HACS
1. Öffne **HACS** in Home Assistant.
2. Klicke oben rechts auf das Drei-Punkte-Menü (`⋮`) → **Benutzerdefinierte Repositories**.
3. Füge die URL dieses GitHub-Repositories hinzu (`https://github.com/genesisonedotthree/ev1527_lamp`) und wähle als Kategorie **Integration**.
4. Suche nach **EV1527 24-Key RGB+CCT Lamp** und klicke auf **Herunterladen**.
5. Starte Home Assistant neu.

### Option 3: Manuelle Datei-Installation
1. Kopiere den Ordner `custom_components/ev1527_lamp` in dein Home Assistant Verzeichnis `/config/custom_components/`.
2. Starte Home Assistant neu.

---

## ⚙️ Einrichtung

1. Gehe in Home Assistant zu **Einstellungen → Geräte & Dienste → Integration hinzufügen**.
2. Suche nach **EV1527 24-Key RGB+CCT Lamp**.
3. Vergib einen Namen für deine Lampe und wähle deinen 433-MHz-Sender aus:
   * **Radio Frequency Integration (ab Release 2026.5):** Die empfohlene, moderne Methode. Wähle im zweiten Schritt einfach deine native `radio_frequency`-Transmitter-Entität aus (funktioniert sowohl mit ESPHome-basierten RF-Transceivern als auch mit dem nativen Broadlink RM4 Pro).
   * **RFLink UI (HACS):** Wähle deinen RFLink-UI-Transmitter (`radio_frequency.*`) aus.
   * **Broadlink RM4 Pro (über Remote-Entität):** Klassischer Weg über die Broadlink `remote.*`-Entität mit automatisch generierten Raw-Base64-Befehlen.
   * **RFLink (Legacy YAML):** Nutzt die klassische `rflink.send_command`-Aktion ohne weitere Entitätsauswahl.

> **Hinweis zur Basis-Adresse:** Viele dieser Akku-Lampen werten ausschließlich die letzten 5 Bit des Tastenbefehls aus und ignorieren die individuelle Fernbedienungs-ID. Die voreingestellte Standard-Adresse (`015130`) funktioniert daher bei den meisten baugleichen Lampen direkt ohne Anpassung.

---

## 🔋 Nutzung der Kalibrierung nach leerem Akku

Wenn der Akku der Lampe vollständig entladen war, muss sie nach dem Aufladen meist einmal manuell über den Taster an der Lampe eingeschaltet werden. Dabei startet die Lampe immer im Zustand **Ein, Warmweiß (2700 K), Helligkeitsstufe 3**.

Drücke in diesem Fall einfach auf den Button **Kalibrieren (Startzustand)** am jeweiligen Gerät in Home Assistant. Dadurch synchronisiert sich Home Assistant sofort wieder mit der Lampe, ohne ein erneutes Funksignal zu senden.
