# from platform import android_ver
#
# import bluetooth
# from bthome import BTHome
# from identity import DEVICE_ID
#
# beacon = BTHome.Beacon(DEVICE_ID)
#
# beacon.temperature = 23.6
# beacon.humidity = 80
#
# advert = beacon.pack_advertisement(
#     BTHome.TEMPERATURE_SINT16,
#     BTHome.HUMIDITY_UINT16
# )
#
# aioble.advertise(100 000, adv_data=advert, connectable=False)