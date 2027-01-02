# src/config.py — единственное место с «магическими числами»
BOARD = "esp32c3_supermini"

PINS = {
    "sck": 4, "mosi": 6, "miso": 20,        # было -1: теперь общая шина с SD
    "dc": 5, "rst": 7, "cs": 10, "bl": 3,
    "enc_a": 0, "enc_b": 1, "enc_sw": 21,
    "buzzer": 8, "sd_cs": 9,
}

DISPLAY = {
    "width": 240, "height": 240,
    "spi_id": 1, "baudrate": 40_000_000,  # артефакты/полосы -> 20_000_000
    "rotation": 0,                        # 0..3
    "invert": True,                       # IPS ST7789 обычно требует инверсии
    "xstart": 0, "ystart": 0,
    "bands": 4,                           # 4 полосы по 60 строк = 28.8 КБ; 1 = полный буфер 115 КБ
    "backlight": 90,
}

INPUT = {"long_ms": 700, "debounce_ms": 3, "invert_dir": False, "enc_steps": 4}

ECONOMY = {"start": 1000, "goal": 5000,
           "bet_default": 10, "bet_min": 10, "bet_max": 500,
           "bet_step": 10, "bet_step_fast": 100,
           "mode": "arcade"}                # arcade | career

TIMING = {"fps": 25, "splash_ms": 2600, "result_ms": 800, "gameover_ms": 3000}

AUDIO = {"enabled": True, "passive": True, "duty": 512, "ui_ticks": True}

FEATURES = {"persist_balance": False, "sd": False, "web": False,
            "loans": False, "log_fps": True,
            "rot_text": False, "wheel_zero_fill": False, "log_events": False}

STORAGE = {"dir": "/data", "sd_dir": "/sd/casino",
           "use_sd": True, "flush_every": 1000,
           "journal_buf": 64, "debug": False}