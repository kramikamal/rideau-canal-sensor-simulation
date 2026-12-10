"""
Rideau Canal Skateway - IoT sensor simulator.

This script simulates 3 IoT sensors (Dow's Lake, Fifth Avenue, NAC).
Every 10 seconds, each sensor sends one JSON reading to Azure IoT Hub:
ice thickness, surface temperature, snow accumulation and external temperature.

Each device uses its own device connection string from the .env file.
Press Ctrl + C to stop the simulator.
"""

import json
import os
import random
import time
from datetime import datetime, timezone

from azure.iot.device import IoTHubDeviceClient, Message
from dotenv import load_dotenv

# How often each sensor sends a reading (in seconds).
SEND_INTERVAL_SECONDS = 10

# One profile per location. The starting values are different on purpose,
# so the dashboard shows different safety statuses:
#   - Dow's Lake: thick ice and cold      -> usually "Safe"
#   - Fifth Avenue: a bit thinner, milder -> usually "Caution"
#   - NAC: thinner ice and warmer         -> often "Unsafe"
SENSORS = [
    {
        "device_id": "dows-lake",
        "location": "dows-lake",
        "env_var": "DOWS_LAKE_CONNECTION_STRING",
        "ice": 33.0, "surface": -6.0, "snow": 3.0, "external": -10.0,
    },
    {
        "device_id": "fifth-avenue",
        "location": "fifth-avenue",
        "env_var": "FIFTH_AVENUE_CONNECTION_STRING",
        "ice": 28.0, "surface": -1.5, "snow": 5.0, "external": -5.0,
    },
    {
        "device_id": "nac",
        "location": "nac",
        "env_var": "NAC_CONNECTION_STRING",
        "ice": 24.0, "surface": 0.5, "snow": 7.0, "external": -1.0,
    },
]


def drift(value, step, low, high):
    """Move a value a little up or down (random walk) and keep it in a range.

    A random walk looks more like a real sensor than a new random number
    every time, because real ice and temperature change slowly.
    """
    value += random.uniform(-step, step)
    return max(low, min(high, value))


def next_reading(sensor):
    """Update the sensor values and return one reading as a dictionary."""
    sensor["ice"] = drift(sensor["ice"], 0.4, 18.0, 40.0)
    sensor["surface"] = drift(sensor["surface"], 0.3, -15.0, 3.0)
    sensor["snow"] = drift(sensor["snow"], 0.3, 0.0, 20.0)
    sensor["external"] = drift(sensor["external"], 0.4, -25.0, 5.0)

    return {
        "deviceId": sensor["device_id"],
        "location": sensor["location"],
        # UTC time in ISO 8601 format. Stream Analytics uses it with TIMESTAMP BY.
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "iceThickness": round(sensor["ice"], 1),
        "surfaceTemperature": round(sensor["surface"], 1),
        "snowAccumulation": round(sensor["snow"], 1),
        "externalTemperature": round(sensor["external"], 1),
    }


def connect_devices():
    """Create and connect one IoT Hub client for each sensor."""
    clients = {}
    for sensor in SENSORS:
        connection_string = os.getenv(sensor["env_var"])
        if not connection_string:
            raise SystemExit(f"Missing {sensor['env_var']} in the .env file.")
        client = IoTHubDeviceClient.create_from_connection_string(connection_string)
        client.connect()
        clients[sensor["device_id"]] = client
        print(f"Connected: {sensor['device_id']}")
    return clients


def send_reading(client, reading):
    """Send one reading to IoT Hub as a JSON message."""
    message = Message(json.dumps(reading))
    # These two settings tell IoT Hub (and Stream Analytics) that the body is JSON.
    message.content_type = "application/json"
    message.content_encoding = "utf-8"
    client.send_message(message)


def main():
    load_dotenv()  # Read the connection strings from the .env file.
    clients = connect_devices()
    print(f"Sending data every {SEND_INTERVAL_SECONDS} seconds. Press Ctrl + C to stop.\n")

    try:
        while True:
            for sensor in SENSORS:
                reading = next_reading(sensor)
                send_reading(clients[sensor["device_id"]], reading)
                print(f"Sent: {json.dumps(reading)}")
            print()
            time.sleep(SEND_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\nStopping the simulator...")
    finally:
        # Always close the connections, even after an error.
        for client in clients.values():
            client.shutdown()
        print("All devices disconnected.")


if __name__ == "__main__":
    main()
