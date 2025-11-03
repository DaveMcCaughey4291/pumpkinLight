#!/usr/bin/env python3

from os import stat_result
import unicornhat as uh
import time
import paho.mqtt.client as mqtt
import signal
import sys
import json

GREEN = [0, 255, 0]
ORANGE = [253, 106, 2]
DELAY = 0.01
MIN_BRIGHTNESS = 20
MAX_BRIGHTNESS = 50
HOST = "192.168.1.14"
CONTROL_TOPIC = "house/lights/pumpkinlight/set"
STATE_TOPIC = "house/lights/pumpkinlight/state"
DISCOVER_TOPIC = "homeassistant/switch/pumpkinlight/config"
DISCOVER_PAYLOAD = {
    "name": "Pumpkin Light",
    "state_topic": STATE_TOPIC,
    "command_topic": CONTROL_TOPIC,
    "unique_id": "pumpkin_light"
}
STATUS = "ON"

def SetColour(col):
    """
    Set the colour of the entire pHAT.

    Parameters
    ----------
    col: list of int
        A list of 3 integers for the red, green and blue values
    """
    uh.set_all(col[0], col[1], col[2])
    
def LightsOut():
    """ Switch off all lights on the pHAT
    """
    uh.off()

def CleanExit(num, frame):
    """
    Cleanly exit the script by turning the lights off and publishing an empty config on MQTT
    """
    global broker
    broker.publish(DISCOVER_TOPIC, "")
    broker.stop_loop()
    LightsOut()
    sys.exit

def on_message(client, userdata, message):
    """
    Handle MQTT messages received through the broker
    
    Parameters
    ----------
    
    client: MQTT client object
    
    userdata: MQTT user data
    
    message: MQTT message
    """
    global STATUS
    global broker
    msg = str(message.payload.decode('utf-8'))
    if msg=="ON" or msg=="OFF":
        if msg != STATUS:
            STATUS = msg
            broker.publish(STATE_TOPIC, STATUS)
            
broker = mqtt.Client("unicornPi")
broker.on_message = on_message
broker.connect(HOST)
broker.loop_start()
broker.publish(DISCOVER_TOPIC, json.dumps(DISCOVER_PAYLOAD))
broker.publish(STATE_TOPIC, "ON")
broker.subscribe(CONTROL_TOPIC)
broker.publish(CONTROL_TOPIC, "ON")

uh.set_layout(uh.PHAT)
uh.brightness(0.5)
signal.signal(signal.SIGTERM, CleanExit)

while True:
    if STATUS == "ON":
        SetColour(GREEN)
        uh.show()
        for x in range(MAX_BRIGHTNESS, MIN_BRIGHTNESS, -1):
            bright = 0.5 / 50 * x
            uh.brightness(bright)
            uh.show()
            time.sleep(DELAY)
        for x in range(MIN_BRIGHTNESS, MAX_BRIGHTNESS, 1):
            bright = 0.5 / 50 * x
            uh.brightness(bright)
            uh.show()
            time.sleep(DELAY)
    else:
        LightsOut()
