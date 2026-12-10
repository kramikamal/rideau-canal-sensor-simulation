# Rideau Canal Sensor Simulation

This repo is part of my CST8916 final project: [Rideau Canal Skateway Monitoring System](https://github.com/kramikamal/rideau-canal-monitoring).

## Overview

### What the Simulator Does

The script simulates 3 IoT sensors on the Rideau Canal: Dow's Lake, Fifth Avenue, and the NAC. Every 10 seconds, each sensor sends a reading to Azure IoT Hub with the ice thickness, the surface temperature, the snow accumulation, and the external temperature.

### Technologies Used

- Python
- `azure-iot-device` (Azure IoT SDK for Python)
- `python-dotenv` (to read the `.env` file)

## Prerequisites

- Python 3.9 or newer
- An Azure IoT Hub with 3 devices: `dows-lake`, `fifth-avenue`, `nac`

## Installation

```bash
git clone https://github.com/kramikamal/rideau-canal-sensor-simulation.git
cd rideau-canal-sensor-simulation
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

On Windows, if `python` opens the Microsoft Store, use `py -m venv .venv`.

## Configuration

Copy `.env.example` to `.env` and add the connection string of each device:

```
DOWS_LAKE_CONNECTION_STRING=HostName=<hub>.azure-devices.net;DeviceId=dows-lake;SharedAccessKey=<key>
FIFTH_AVENUE_CONNECTION_STRING=HostName=<hub>.azure-devices.net;DeviceId=fifth-avenue;SharedAccessKey=<key>
NAC_CONNECTION_STRING=HostName=<hub>.azure-devices.net;DeviceId=nac;SharedAccessKey=<key>
```

You can find them in the Azure portal: IoT Hub → Devices → click a device → copy the Primary connection string.

The `.env` file is in `.gitignore`, so the keys are not pushed to GitHub.

## Usage

```bash
python sensor_simulator.py
```

Output:

```
Connected: dows-lake
Connected: fifth-avenue
Connected: nac
Sending data every 10 seconds. Press Ctrl + C to stop.

Sent: {"deviceId": "dows-lake", "location": "dows-lake", "timestamp": "2026-12-10T16:33:04Z", "iceThickness": 33.1, "surfaceTemperature": -6.0, "snowAccumulation": 3.0, "externalTemperature": -10.3}
```

Press Ctrl + C to stop it. To check that IoT Hub receives the data, look at the messages chart on the IoT Hub Overview page in the portal.

## Code Structure

```
rideau-canal-sensor-simulation/
├── sensor_simulator.py
├── requirements.txt
├── .env.example
└── .gitignore
```

### Main Components

- `SENSORS`: the list of the 3 sensors, with their device id, location, and starting values. The starting values are different, so each location gets a different safety status.
- `SEND_INTERVAL_SECONDS`: 10 seconds between readings.

### Key Functions

- `drift()`: changes a value a little up or down, so the data looks like a real sensor (it does not jump).
- `next_reading()`: creates one reading with the 4 values and the time.
- `connect_devices()`: connects the 3 devices to IoT Hub.
- `send_reading()`: sends one reading as a JSON message.
- `main()`: runs the loop every 10 seconds until Ctrl + C, then disconnects the devices.

## Sensor Data Format

### JSON Schema

| Field | Type | Description |
| --- | --- | --- |
| deviceId | string | device name in IoT Hub |
| location | string | `dows-lake`, `fifth-avenue`, or `nac` |
| timestamp | string | UTC time of the reading |
| iceThickness | number | ice thickness in cm |
| surfaceTemperature | number | ice surface temperature in °C |
| snowAccumulation | number | snow in cm |
| externalTemperature | number | air temperature in °C |

### Example Output

```json
{
  "deviceId": "nac",
  "location": "nac",
  "timestamp": "2026-12-10T16:33:04Z",
  "iceThickness": 24.1,
  "surfaceTemperature": 0.7,
  "snowAccumulation": 7.1,
  "externalTemperature": -0.9
}
```

## Troubleshooting

- **"Missing ... in the .env file":** create the `.env` file in the same folder as the script.
- **"Python was not found" on Windows:** use `py` instead of `python` to create the virtual environment.
- **"No module named azure":** the virtual environment is not active. Run `source .venv/Scripts/activate`.
- **Connection error:** make sure you used the device connection string (with `DeviceId=`), not the IoT Hub one.
- **Messages stop:** the Free tier has a limit of 8,000 messages per day.
