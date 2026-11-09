# THSensor – riešenie lab 1–6 (nad kostrou 2026.13)

Smart device based on Raspberry Pi Pico 2 WH board written in MicroPython.

* `src/` – nahráva sa na dosku (Source Mapping `src/` → `/`)
* `stubs/umqtt/simple.py` – zdroják knižnice pre PyCharm (lab 5, úloha 1.2);
  označte `stubs/` ako *Sources Root*, na dosku sa nenahráva
* `lab1/main.py` – naivná implementácia z 1. cvičenia, nie je súčasťou projektu

Na dosku treba ešte nainštalovať `umqtt.simple` (lab 5, úloha 1.1), napr.
v servisnom termináli: `net connect <ssid> <heslo>` a `pip install umqtt.simple`.

## Čo je v ktorej lab
| lab | súbory |
|---|---|
| 1 | `lab1/main.py` |
| 2 | `context.py`, `main.py`, `identity.py`, `log.py`, `hw/manager.py`, `hw/button.py`, `hw/dht11.py`, `hw/dht22.py`, `hw/ws2812b.py`, `hw/ds3231.py`, `states/init.py`, `states/measurement.py`, `states/sleep.py` |
| 3 | `hw/serial_port.py`, `states/service_terminal.py`, `commands/{version,devices,uptime,reset,measure,commands,help}.py` |
| 4 | `models/settings.py` (WiFi, NTP), `states/factory_reset.py`, `commands/{settings,net,rtc,pip}.py`, `hw/cyw43439.py`, `states/{connect,disconnect}_network.py` |
| 5 | `models/settings.py` (MQTT, `base_topic()`), `models/status.py`, `models/validators.py` (doplnené kontroly), `commands/mqtt.py`, `states/publish_data.py` |
| 6 | `hw/cyw43439_ap.py`, `commands/ap.py`, `models/settings.py` (AP, Admin), `states/{configuration,commissioning}.py`, `web/routes.py`, `web/templates/*` |

Súbory sú vo finálnej podobe po lab 6 (napr. `Init` obsahuje zmeny z lab 2, 3, 4 aj 6).

## Pred prvým spustením
1. `src/identity.py` – nastavte svoj `DEVICE_ID`.
2. Ak máte DHT22, v `main.py` zameňte `DHT11` za `DHT22`.
3. Zariadenie pri prvom štarte nemá nastavenia → prejde do stavu `Configuration`
   (oranžová LED), pripojte sa na WiFi `thsensor-<DEVICE_ID>` a otvorte `http://192.168.4.1/`.
4. Nastavenia MQTT pre cvičenie (lab 5, úloha 2.4): broker `mother.fei.tuke.sk`,
   port `8883`, TLS áno, prefix `kpi/caprica/thsensor`.

## Logic of this device:

THSensor - smart temperature and humidity sensor on Raspberry Pi Pico 2 W. It measures and sends data on
MQTT broker, then falls asleep. Settings can be accessed via web-interface or service terminal.

- Context - the main management of Device. Includes devices, settings, MQTT client, measurements etc., and
runs state machine.
- states/ - each state is a stage of Device's life
- hw/ - classes of hardware and their interfaces. Each class has its own methods they can do and mixins which
guarantees that each device with this mixin has the same function.
- mixins are useful because we can find device by its capabilities, f.e. "I need smth that can glow".
- DeviceManager - register devices with their aliases
- commands/ - commands of service terminal. The original command is parsed with Parser.
- models/ - data models (f.e. settings) with validators
- web/ - web-server Microdot

## How web interface works:

- in Init state routes.py is imported and executes the top part of file, which runs Microdot app, which
creates заготовку of web app but doesn't run it yet
- Python reads all funcs with decorators and puts them in a table: which are GET and which are POST
- goes to Configuration (if button was pressded), which gives app access to Device's context, then runs
web app
- routes decides WHAT to show, templates decides HOW it looks; they're connected with only one function:
Template: Template('index.html').render(title='Smart device', items=items), where Template() - which file to
open, render() - which vars to give
- routes.py process each request and decides which page to choose: setup, settings, commissioning or index;
each of these files has magic lines {% include "header.html" title %} and {% include "footer.html" %}, which
asks for header and footer, and in the end the page like a sandwich is built: header -> given page -> footer