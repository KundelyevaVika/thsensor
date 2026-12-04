#!/usr/bin/env python
import json
import sys
import threading

import paho.mqtt.client as mqtt
from loguru import logger
from pydantic import ValidationError

from models import get_settings

TIMEOUT = 5  # seconds to wait for the status message


def main() -> int:
    # 1. load configuration
    try:
        settings = get_settings()
    except ValidationError as ex:
        logger.error(f'Invalid configuration: {ex}')
        return 1

    topic = f'{settings.base_topic()}/status'
    done = threading.Event()
    state = {'healthy': False}

    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            logger.error(f'Connection refused: {reason_code}')
            done.set()
            return
        client.subscribe(topic)

    def on_message(client, userdata, message: mqtt.MQTTMessage):
        try:
            status = json.loads(message.payload).get('status')
            if status == 'online':
                state['healthy'] = True
            else:
                logger.error(f'Service status is "{status}"')
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
            logger.error(f'Invalid status message: {message.payload!r}')
        done.set()

    # different client ID than the service, otherwise the broker
    # would disconnect the running service
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        f'notifier-healthcheck-{settings.uid}'
    )
    client.username_pw_set(settings.username, settings.password)
    if settings.ssl:
        client.tls_set(ca_certs=settings.cafile)
    client.on_connect = on_connect
    client.on_message = on_message

    # 2. connect and subscribe
    try:
        client.connect(settings.broker, settings.port, 60)
    except Exception as ex:  # DNS, refused connection, TLS errors...
        logger.error(f'Unable to connect to broker: {ex}')
        return 1

    client.loop_start()
    if not done.wait(TIMEOUT):
        logger.error(f'No message received from "{topic}"')

    # 3. disconnect
    client.disconnect()
    client.loop_stop()

    return 0 if state['healthy'] else 1


if __name__ == '__main__':
    sys.exit(main())