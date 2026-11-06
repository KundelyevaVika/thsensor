import sys
import ssl
import json
from umqtt.simple import MQTTClient
from identity import DEVICE_ID
from exceptions import MQTTError, NetworkError
from .base import BaseCommand
from models.status import Status


class MQTT(BaseCommand):
    name = 'mqtt'
    description = 'Manage MQTT client.'

    def connect(self) -> None:
        # only if wifi is connected
        wifi = self.context.devices.get('wifi')
        if wifi and not wifi.isconnected():
            raise NetworkError("Not connected to network.")

        # if already connected to broker
        if self.context.mqtt is not None:
            raise MQTTError("Already connected to broker.")

        # if no info about broker
        cfg = self.context.settings.mqtt
        if not cfg.broker:
            raise MQTTError("MQTT broker is not configured.")

        # TLS - Transport Layer Security
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT) if cfg.tls else None

        # create mqtt client
        client = MQTTClient(
            client_id=DEVICE_ID,
            server=cfg.broker,
            port=cfg.port,
            user=cfg.username,
            password=cfg.password,
            keepalive=60,
            ssl=ssl_context
        )

        # set last will
        will_status = Status(dt=None, status='offline')
        client.set_last_will(
            topic=f"{self.context.settings.base_topic()}/status",
            msg=json.dumps(will_status.model_dump()),
            retain=True,
            qos=0
        )

        try:
            client.connect()
            self.context.mqtt = client
        except (OSError, Exception) as e:
            raise MQTTError(f"Connection failed: {e}")

    def disconnect(self) -> None:
        if self.context.mqtt is None:
            raise MQTTError("Not connected to broker.")
        try:
            self.context.mqtt.disconnect()
        except OSError as e:
            raise MQTTError(f"Disconnect error: {e}")
        finally:
            self.context.mqtt = None

    # publish message
    def pub(self, topic: str, message: dict, retain: bool = False, qos: int = 0) -> None:
        if self.context.mqtt is None:
            raise MQTTError("Not connected to broker.")
        # QoS - Quality of Service - how strictly the sender needs to be certain that the message has
        # reached the recipient
        # 0 - no more than once
        # 1 - at least once
        if qos not in (0, 1):
            raise ValueError("QoS must be 0 or 1.")

        try:
            # turn Python list into json str
            payload = json.dumps(message)
            self.context.mqtt.publish(topic, payload, retain=retain, qos=qos)
        except OSError as e:
            raise MQTTError(f"Publish failed: {e}")

    def __call__(self, params: list, out=sys.stdout) -> None:
        if not params:
            print("Error: Wrong usage.", file=out)
            return

        subcmd = params[0]
        try:
            if subcmd == 'connect':
                if len(params) > 1:
                    print("Error: 'connect' takes no arguments. Configure broker in settings.json.", file=out)
                    return
                print(f"Connecting to {self.context.settings.mqtt.broker}...", file=out)
                self.connect()
                print("Connected.", file=out)
            elif subcmd == 'disconnect':
                self.disconnect()
                print("Disconnected.", file=out)
            elif subcmd == 'pub':
                if len(params) < 3:
                    print("Error: Wrong usage.", file=out)
                    return
                topic = params[1]
                msg_str = " ".join(params[2:])
                try:
                    message = json.loads(msg_str)
                except Exception:
                    print("Error: Message is not a valid JSON object.", file=out)
                    return
                self.pub(topic, message)
                print(f"Published to {topic}.", file=out)
            else:

                print("Error: Wrong usage.", file=out)
        except (MQTTError, NetworkError, ValueError, OSError) as e:
            print(f"Error: {e}", file=out)
        except Exception as e:
            print(f"Error: An unexpected error occurred: {e}", file=out)