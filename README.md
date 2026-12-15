<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/ev1527_lamp/brand/dark_logo@2x.png" width="300">
  <img alt="EV1527 24-Key RGB+CCT Lamp Logo" src="custom_components/ev1527_lamp/brand/logo@2x.png" width="300">
</picture>

# EV1527 24-Key RGB+CCT Lamp for Home Assistant

[![Open EV1527 24-Key RGB+CCT Lamp in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=genesisonedotthree&repository=ev1527_lamp&category=integration)

A Home Assistant custom integration for 433 MHz rechargeable lamps and LED controllers operated with the common **24-key EV1527 RGB+CCT RF remote control**.

Instead of managing 24 separate button entities, this integration bundles all commands into a single, full-featured **Light entity** including state persistence, 6-step dimming, 15 colors, 3 white tones, and state calibration after manually turning the lamp back on.

## ✨ Features

* **Unified Light Entity:** On/Off control, color selection (15 remote colors), 3 white temperatures (2700 K Warm White, 4000 K Neutral/Daylight White `M`, 6500 K Cool White), and the "Auto Loop" effect.
* **Smart 6-Step Dimmer:** Calculates the difference between the current and target brightness step (1–6) and automatically transmits the exact number of `Brightness +` or `Brightness -` pulses required.
* **State Persistence (`RestoreEntity`):** Retains On/Off state, brightness, color, and color temperature across Home Assistant restarts and prevents accidental toggling when turning the lamp on or off twice.
* **Calibration Button:** Each device provides a *"Calibrate (Default state)"* button that resets internal values without sending an RF signal to **On, Warm White, Step 3** (useful after the battery drains completely and the lamp is switched back on manually).
* **Multi-Transmitter Support:** Works out-of-the-box without learning a remote control using:
  * **Radio Frequency Integration (Home Assistant 2026.5+):** Uses the official `rf_protocols` library for native RF transmitters (e.g., ESPHome RF proxies or native Broadlink RF transmitters).
  * **RFLink UI (HACS):** Transmits via `rflink_ui.send_command`.
  * **Broadlink RM4 Pro (via Remote entity):** Automatically generates matching 433 MHz Base64 packets for `remote.send_command`.
  * **RFLink (Legacy YAML):** Transmits via `rflink.send_command`.

---

## 📦 Installation

### Option 1: One-Click Installation via Home Assistant Marketplace / HACS (Recommended)
1. Click the badge below:

[![Open EV1527 24-Key RGB+CCT Lamp in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=genesisonedotthree&repository=ev1527_lamp&category=integration)
   
2. Confirm adding the repository in your Home Assistant instance and click **Download**.
3. Restart Home Assistant.

### Option 2: Manual Addition in HACS
1. Open **HACS** in Home Assistant.
2. Click the three-dots menu (`⋮`) in the top right → **Custom repositories**.
3. Add the URL of this GitHub repository (`https://github.com/genesisonedotthree/ev1527_lamp`) and select **Integration** as the category.
4. Search for **EV1527 24-Key RGB+CCT Lamp** in HACS and click **Download**.
5. Restart Home Assistant.

### Option 3: Manual File Installation
1. Copy the `custom_components/ev1527_lamp` folder into your Home Assistant `/config/custom_components/` directory.
2. Restart Home Assistant.

---

## ⚙️ Configuration

1. In Home Assistant, go to **Settings → Devices & Services → Add Integration**.
2. Search for **EV1527 24-Key RGB+CCT Lamp**.
3. Enter a name for your lamp and select your 433 MHz transmitter method:
   * **Radio Frequency Integration (Release 2026.6+ / 2026.5+):** The recommended modern method. In the second step, select your native `radio_frequency` transmitter entity (works with both ESPHome-based RF transceivers like `https://github.com/genesisonedotthree/rflink`, and the native Broadlink RM4 Pro integration).
   * **RFLink UI (HACS):** Select your RFLink UI transmitter entity (`radio_frequency.*`).
   * **Broadlink RM4 Pro (via Remote entity):** Legacy method using your Broadlink `remote.*` entity with automatically generated raw Base64 commands.
   * **RFLink (Legacy YAML):** Uses the classic `rflink.send_command` action without requiring a target entity.

> **Note on Base Address:** Many of these rechargeable lamps only evaluate the last 5 bits of the button command and ignore the individual remote ID. Therefore, the default base address (`015130`) works out-of-the-box with most compatible lamps without adjustment.

---

## 🔋 Using Calibration After Battery Drain

When the lamp's battery has completely drained, it usually needs to be turned back on once manually via the physical button on the lamp after recharging. When powered on manually, the lamp always starts in the state **On, Warm White (2700 K), Brightness Step 3**.

In this case, simply press the **Calibrate (Default state)** button on the corresponding device in Home Assistant. This immediately re-synchronizes Home Assistant with the lamp without transmitting an RF command.
