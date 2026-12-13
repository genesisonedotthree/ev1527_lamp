
import base64

DOMAIN = "ev1527_lamp"

CONF_SENDER_TYPE = "sender_type"
CONF_ENTITY_ID = "entity_id"
CONF_ESPHOME_SERVICE = "esphome_service"
CONF_BASE_ADDRESS = "base_address"

SENDER_RFLINK = "rflink"
SENDER_RFLINK_UI = "rflink_ui"
SENDER_BROADLINK = "broadlink"
SENDER_ESPHOME = "esphome"

DEFAULT_BASE_ADDRESS = 0x015130

KEY_OFFSETS = {
    "bright_up": 0x05,
    "bright_down": 0x06,
    "loop": 0x07,
    "power": 0x08,
    "red": 0x09,
    "green": 0x0A,
    "blue": 0x0B,
    "cw": 0x0C,
    "red_orange": 0x0D,
    "light_green": 0x0E,
    "light_blue": 0x0F,
    "ww": 0x10,
    "orange": 0x11,
    "turquoise": 0x12,
    "violet": 0x13,
    "nw": 0x14,
    "light_orange": 0x15,
    "petrol": 0x16,
    "magenta": 0x17,
    "ct_down": 0x18,
    "yellow": 0x19,
    "cyan": 0x1A,
    "pink": 0x1B,
    "ct_up": 0x1C,
}

HUE_TO_KEY = [
    (8, "red"),
    (20, "red_orange"),
    (32, "orange"),
    (45, "light_orange"),
    (75, "yellow"),
    (105, "light_green"),
    (135, "green"),
    (160, "turquoise"),
    (180, "petrol"),
    (195, "cyan"),
    (215, "light_blue"),
    (250, "blue"),
    (280, "violet"),
    (315, "magenta"),
    (350, "pink"),
    (361, "red"),
]

def get_24bit_code(key_name: str, base_address: int = DEFAULT_BASE_ADDRESS) -> int:
    """Berechnet den exakten 24-Bit EV1527 Integer-Code."""
    offset = KEY_OFFSETS[key_name]
    clean_base = base_address & 0xFFFFE
    return (clean_base << 4) | offset

def get_rflink_id(key_name: str, base_address: int = DEFAULT_BASE_ADDRESS) -> str:
    """Erzeugt die klassische RFLink Device-ID (z.B. ev1527_015130_08)."""
    code = get_24bit_code(key_name, base_address)
    addr_hex = f"{(code >> 4):06x}"
    btn_hex = f"{(code & 0x0F):02x}"
    return f"ev1527_{addr_hex}_{btn_hex}"

def get_rflink_ui_command(key_name: str, base_address: int = DEFAULT_BASE_ADDRESS) -> str:
    """Erzeugt den Command-String für rflink_ui.send_command (z.B. '015130;08;ON')."""
    code = get_24bit_code(key_name, base_address)
    addr_hex = f"{(code >> 4):06x}"
    btn_hex = f"{(code & 0x0F):02x}"
    return f"{addr_hex};{btn_hex};ON".upper()

def get_broadlink_b64(key_name: str, base_address: int = DEFAULT_BASE_ADDRESS, repeats: int = 5) -> str:
    """Generiert den exakt 264-Byte langen Broadlink RM4 Pro Sendestring (0xB0-Format)."""
    code = get_24bit_code(key_name, base_address)
    # Exakter 8-Byte-Header aus dem funktionierenden RM4-Pro-Mitschnitt (264 Bytes Gesamtlänge)
    packet = bytearray([0xB0, 0xC0, 0x04, 0x01, 0x68, 0x9B, 0x06, 0x00])

    for rep in range(5):
        # Frame 0 startet bei Bit 21 (22 Bits), Frames 1-4 starten bei Bit 23 (24 Bits)
        start_bit = 21 if rep == 0 else 23
        for b in range(start_bit, -1, -1):
            if (code >> b) & 1:
                packet.extend([0x27, 0x0E])  # Bit 1: Lang (~1280us), Kurz (~460us)
            else:
                packet.extend([0x0E, 0x27])  # Bit 0: Kurz (~460us), Lang (~1280us)

        if rep < 4:
            packet.extend([0x0E, 0x00, 0x01, 0x9F])  # Sync-Impuls + Pause (~13.6ms)
        else:
            packet.extend([0x0E, 0x00, 0x05, 0xDC])  # Sync-Impuls + Broadlink End-Marker

    return base64.b64encode(packet).decode("ascii")

def encode_ev1527_rf_protocol(key_name: str, base_address: int = DEFAULT_BASE_ADDRESS):
    """Erzeugt ein natives EV1527Command (kompensiert das interne LSB-Reversing)."""
    from rf_protocols.commands.ev1527 import EV1527Command

    code = get_24bit_code(key_name, base_address)
    raw_device_id = (code >> 4) & 0xFFFFF  # 20-Bit Adresse (MSB)
    raw_data = code & 0x0F                 # 4-Bit Tastencode (MSB)

    # EV1527Command kehrt device_id (20 Bit) und data (4 Bit) intern um ([::-1]).
    # Deshalb spiegeln wir beide Werte vorher, damit MSB-first gesendet wird:
    device_id_lsb = int(f"{raw_device_id:020b}"[::-1], 2)
    data_lsb = int(f"{raw_data:04b}"[::-1], 2)

    return EV1527Command(
        device_id=device_id_lsb,
        data=data_lsb,
        timebase_us=450,
        frame_repeats=6,
    )
