
import subprocess
import json
import time
import paho.mqtt.client as mqtt
import os
from dotenv import load_dotenv

load_dotenv()

SENSORS = []

BROKER = os.getenv("BROKER")
PORT = int(os.getenv("PORT", "1883"))
TOPIC = os.getenv("TOPIC")

DEVICE_ID = "huawei_phone"
PUBLISH_INTERVAL = 5


def get_sensors():
    """Retrieve the list of available sensors."""
    global SENSORS

    if not SENSORS:
        try:
            res = subprocess.run(
                ["termux-sensor", "-l"],
                capture_output=True,
                text=True,
                check=True
            )

            if res.stdout:
                sensor_data = json.loads(res.stdout.strip())
                SENSORS = sensor_data.get("sensors", [])

        except (subprocess.SubprocessError, json.JSONDecodeError) as e:
            print(f"Error retrieving sensors: {e}")

    return SENSORS


def get_sensor_data(sensor):
    """Retrieve readings from a specific sensor."""
    try:
        res = subprocess.run(
            [
                "termux-sensor",
                "-s", sensor,
                "-n", "1"
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=15
        )

        if res.stdout:
            return json.loads(res.stdout.strip())

    except subprocess.TimeoutExpired:
        print(f"Timeout reading sensor: {sensor}")

    except (subprocess.SubprocessError, json.JSONDecodeError) as e:
        print(f"Error reading {sensor}: {e}")

    return None


def on_connect(client, userdata, flags, reason_code, properties):
    """Callback when connected to MQTT broker."""
    if reason_code == 0:
        print("Connected to broker!")
        client.subscribe(TOPIC)
    else:
        print(f"Failed to connect: {reason_code}")


def on_message(client, userdata, msg):
    """Callback when a message is received."""
    print(
        f"Received '{msg.payload.decode(errors='replace')}' "
        f"from '{msg.topic}'"
    )


def connect_mqtt():
    """Connect to MQTT broker."""
    if not BROKER or not TOPIC:
        raise ValueError("BROKER and TOPIC must be configured in .env")

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, 60)
    client.loop_start()

    return client


def close_mqtt(client):
    """Disconnect MQTT client safely."""
    client.loop_stop()
    client.disconnect()


def publish(client, data):
    """Publish JSON data to MQTT broker."""
    payload = json.dumps(data)

    result = client.publish(TOPIC, payload)

    if result.rc != mqtt.MQTT_ERR_SUCCESS:
        print(f"Failed to publish: {result.rc}")


def main():
    client = None

    try:
        client = connect_mqtt()

        sensors = get_sensors()

        if not sensors:
            print("No sensors available.")
            return

        print(f"Available sensors: {sensors}")

        while True:
            readings = {}

            for sensor in sensors:
                result = get_sensor_data(sensor)

                if result is not None:
                    readings.update(result)

            data = {
                "timestamp": time.time(),
                "device_id": DEVICE_ID,
                "readings": readings
            }

            publish(client, data)

            print(f"Published: {data}")

            time.sleep(PUBLISH_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopping sensor monitoring...")

    except Exception as e:
        print(f"Unexpected error: {e}")

    finally:
        if client:
            close_mqtt(client)
            print("MQTT connection closed.")


if __name__ == "__main__":
    main()
