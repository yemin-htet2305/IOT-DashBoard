from collections import deque
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import time
import paho.mqtt.client as mqtt
import subscribe


app = Flask(__name__)

mqtt_broker = "test.mosquitto.org"
topic_buzzer = "iotp/pe_03/buzzer"
topic_fun = "iotp/pe_03/fun"

data_history = deque(maxlen=50)

def publish(b_value,f_value):
    # Publish to MQTT when values change
    my_mqtt = mqtt.Client()
    print("\nCreated client object at " + time.strftime("%H:%M:%S"))
    try:
        my_mqtt.connect(mqtt_broker, port=1883)
        print("--connected to broker")

        my_mqtt.publish(topic_buzzer, b_value)
        print("BUZZER published: " + b_value)
        my_mqtt.publish(topic_fun, f_value)
        print("FUN published: " + f_value)

        my_mqtt.disconnect()
        print("--disconnected from broker")
    except Exception as e:
        print(f"--error publishing! {e}")


@app.route("/", methods=['POST', 'GET'])
def home():
    buzzer_value = "false"
    fun_value = "false"

    if request.method == "POST":
        buzzer_value = request.form.get("buzzer", "false")
        fun_value = request.form.get("fun", "false")
        print(f"Buzzer: {buzzer_value}, Fun: {fun_value}")
        publish(buzzer_value,fun_value)


    return render_template("BuzzerFunBtn.html",
                           buzzer=buzzer_value,
                           fun=fun_value,
                        )

@app.route("/api/sensor-data", methods=["GET"])
def api_sensor_data():

    data_raw = subscribe.get_sensor_data()
    temperature = data_raw['temperature']
    humidity = data_raw['humidity']
    fire_status = data_raw['fire_status']

    data = {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "temperature": temperature,
        "humidity": humidity
    }

    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)