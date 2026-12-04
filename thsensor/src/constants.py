# device
DEVICE_TYPE     = 'thsensor'  # type of the device (e.g. default prefix of MQTT topics)
CPU_FREQ        = 125_000_000  # working frequency of the microcontroller in Hz (works on RP2040 and RP2350)

# pins configuration
DHT_PIN         = 3
BTN_PIN         = 20
DIAG_LED_PIN    = 18
SVC_PIN         = 15

I2C_ID          = 0  # I2C bus (must match the SDA/SCL pins)
I2C_SDA_PIN     = 4  # I2C data line (SDA)
I2C_SCL_PIN     = 5  # I2C clock line (SCL)
RTC_ALARM_PIN   = 2  # GPIO pin for RTC alarm signal

# service terminal
UART_ID         = 0  # UART bus (must match the TX/RX pins)
UART_TX_PIN     = 16
UART_RX_PIN     = 17
UART_BAUDRATE   = 115200

# paths
DATA_FOLDER     = '/data/'
SETTINGS_FILE   = DATA_FOLDER + 'settings.json'
METRICS_FILE    = DATA_FOLDER + 'metrics.csv'
SALT_FILE       = DATA_FOLDER + '.salt'

# device aliases
ALIAS_WIFI        = 'wifi'
ALIAS_AP          = 'ap'
ALIAS_DIAG_LED    = 'diag_led'
ALIAS_CONTROL_BTN = 'control_btn'
ALIAS_SERVICE_BTN = 'service_btn'
ALIAS_POWER       = 'power'
ALIAS_RTC         = 'rtc'
ALIAS_TEMP        = 'temp'
ALIAS_HUMIDITY    = 'humidity'
ALIAS_SERIAL      = 'serial'

# durations
SHORT_PRESS_DURATION = 2 * 1000
LONG_PRESS_DURATION  = 6 * 1000

# mqtt
MQTT_KEEPALIVE = 60  # seconds; the broker publishes the last will after ~1.5x without a message
