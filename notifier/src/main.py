# 1. Notifier connects to broker (mother)
# 2. message (created by me for now, later maybe by sensor) is pushed by MQTT client
# (MQTT Explorer) to mother (automatically, I do nothing here) and mother sends it to all
# subscribers (such as Notifier)
# 3. Notifier accepts and check message
# 4. Notifier sends notification (created from parts of message) to all receivers through sender
# (sender gets receivers' urls from message)
# 5. receivers get message

# gives every string timestamp
from loguru import logger
# modulr for making mqtt client
import paho.mqtt.client as mqtt
from models import get_settings
import json
import apprise
from models import get_settings, Notification


def shutdown(client: mqtt.Client):
    logger.info('Shutting down the service.')
    # publish "offline"
    base = get_settings().base_topic()
    client.publish(f'{base}/status', json.dumps({'status': 'offline'}), qos=1, retain=True)
    # loop_forever() ends
    client.disconnect()

# dictionary of commands
COMMANDS = {
    'shutdown': shutdown,
}


def handle_notification(client: mqtt.Client, userdata, msg: mqtt.MQTTMessage):
    logger.debug(f'Notification message: {msg.topic}: {msg.payload}')

    # create Notification object with its fields populated from msg, validated and unpacked from
    # byte string
    notification = Notification.model_validate_json(msg.payload)

    # urls should be in list even if only one url
    urls = [notification.urls] if isinstance(notification.urls, str) else notification.urls

    # create sender object
    sender = apprise.Apprise()
    for url in urls:
        # add receivers to sender
        if not sender.add(url):
            logger.error(f'Invalid notification URL "{url}", notification not sent.')
            return

    # sender sends messages to all receivers
    if sender.notify(title=notification.title, body=notification.body):
        logger.info(f'Notification "{notification.title}" sent to {len(urls)} recipient(s).')
    else:
        logger.error(f'Sending of notification "{notification.title}" failed.')


def handle_command(client: mqtt.Client, userdata, msg: mqtt.MQTTMessage):
    # skip empty message
    if not msg.payload:
        return
    logger.debug(f'Command message: {msg.topic}: {msg.payload}')
    # remove commands from broker after they're received
    # publish only "retain" messages, because sensor sleeps most of the time and messages without
    # "retain" broker sends only to those that are subscribed at that very moment. With "retain"
    # flag broker saves the last message in this topic and sends it to new subscriber immediately
    # when it subscribes
    client.publish(msg.topic, b'', retain=True)
    # turns byte string into list of commands
    commands = json.loads(msg.payload)
    for name in commands:
        # get handler func from dictionary
        action = COMMANDS.get(name)
        # if unknown command
        if action is None:
            logger.warning(f'Unknown command "{name}".')
            continue
        action(client)
    logger.info(f'Received commands: {commands}')

# callback function - mqtt client calls it by itself when it needs it
# userdata - any data associated with client
# flags - broker flags
# reason_code - result of connection
def on_connect(client: mqtt.Client, userdata, flags, reason_code, properties):
    # write into logger
    logger.debug(f"Connected with result code {reason_code}")
    if reason_code.is_failure:
        logger.error(f'Connection failed: {reason_code}')
        return
    base = get_settings().base_topic()
    # client subscribes on different topics to get messages from these topics
    client.subscribe(f'{base}/notify')
    client.subscribe(f'{base}/cmd')
    logger.info(f'Subscribed to {base}/notify and {base}/cmd')
    # publish "online"
    client.publish(f'{base}/status', json.dumps({'status': 'online'}), qos=1, retain=True)
    logger.info('Service is online.')


# callback function
# Paho calls it each time receiving message from topics
# msg - what message came
# in this program it's only called if command doesn't have its handler
def on_message(client: mqtt.Client, userdata, msg: mqtt.MQTTMessage):
    logger.warning(f'Unhandled message: {msg.topic}: {msg.payload}')


def main():
    # load settings from models
    settings = get_settings()

    # create mqtt client. No connection yet
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, settings.uid)
    # set login and password
    client.username_pw_set(settings.username, settings.password)
    # if tls, connect certificate
    if settings.ssl:
        client.tls_set(ca_certs=settings.cafile)

    # register of callback functions
    # functions aren't called
    client.on_connect = on_connect
    client.on_message = on_message

    base = settings.base_topic()
    # give messages from THIS TOPIC to handle_command, instead of to on_message
    client.message_callback_add(f'{base}/cmd', handle_command)
    client.message_callback_add(f'{base}/notify', handle_notification)

    # set last will (only if connection dies unexpectedly ( this doesn't affect .disconnect() )
    client.will_set(
        f'{settings.base_topic()}/status',
        '{"status": "offline"}',
        qos=1,
        retain=True
    )

    # connect to broker
    # 60 - keepalive
    client.connect(settings.broker, settings.port, 60)

    logger.info('Waiting for messages.')
    # infinity loop - sends/receives packages from/to sockets
    # disconnects only if client.disconnect()
    client.loop_forever()
    logger.info('Service stopped.')


if __name__ == '__main__':
    main()