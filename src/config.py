# src/config.py — единственное место с «магическими числами»
BOARD = "esp32c3_supermini"

PINS = {
    "sck": 4, "mosi": 6, "miso": -1,      # дисплей write-only -> MISO не нужен
    "dc": 5, "rst": 7, "cs": 10, "bl": 3,
    "enc_a": 0, "enc_b": 1, "enc_sw": 21,
    "buzzer": 8,                          # на GPIO8 ещё и синий LED платы
    # резерв: 9 = кнопка BOOT, 20 = UART RX / будущий SD MISO, 2 = strapping (не трогать)
}

DISPLAY = {
    "width": 240, "height": 240,
    "spi_id": 1, "baudrate": 40_000_000,  # артефакты/полосы -> 20_000_000
    "rotation": 0,                        # 0..3
    "invert": True,                       # IPS ST7789 обычно требует инверсии
    "xstart": 0, "ystart": 0,
    "bands": 2,                           # 4 полосы по 60 строк = 28.8 КБ; 1 = полный буфер 115 КБ
    "backlight": 90,
}

INPUT = {"long_ms": 700, "dbl_ms": 250, "debounce_ms": 3, "invert_dir": False}

ECONOMY = {"start": 1000, "goal": 10000,
           "bet_default": 10, "bet_min": 10, "bet_max": 500,
           "bet_step": 10, "bet_step_fast": 100}

TIMING = {"fps": 25, "splash_ms": 2600, "result_ms": 800, "gameover_ms": 3000}

AUDIO = {"enabled": True, "passive": True, "duty": 512}   # passive=False для активного бузера

FEATURES = {"persist_balance": False, "sd": False, "web": False,
            "loans": False, "log_fps": True}

INPUT = {"long_ms": 700, "debounce_ms": 3, "invert_dir": False, "enc_steps": 4}
AUDIO = {"enabled": True, "passive": True, "duty": 512, "ui_ticks": True}