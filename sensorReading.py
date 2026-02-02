import time
import smbus2
import bme280
import RPi.GPIO as GPIO
from sqlalchemy import false

#I2C config
port = 1
address = 0x76
bus = smbus2.SMBus(port)

#GPIO config (BCM numbering)
Buzzer_GPIO = 17
Relay_GPIO = 23
Fire_GPIO = 22

def read_bme280(port: int=port, address: int=address) -> dict:
    #Read one sample from BME280 and return as a dictionary
    bus = smbus2.SMBus(port)
    try:
        calib = bme280.load_calibration_params(bus, address)
        data = bme280.sample(bus, address, calib)

        return{
            "timestamp" : data.timestamp,
            "temperature" : float(data.temperature),
            "humidity" : float(data.humidity),
            "pressure" : float(data.pressure),
        }
    finally:
        bus.close()

def setup_gpio():
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    GPIO.setup(Buzzer_GPIO,GPIO.OUT)
    GPIO.setup(Relay_GPIO, GPIO.OUT)
    GPIO.setup(Fire_GPIO, GPIO.IN)
    GPIO.output(Buzzer_GPIO,GPIO.LOW)
    GPIO.output(Relay_GPIO,GPIO.LOW)

def check_fire_alert():
    fire_state = GPIO.input(Fire_GPIO)
    if fire_state == GPIO.LOW:
        return True
    else:
        return False

def control_buzzer_fan(temp,threshold):
    fire_status = check_fire_alert()
    if temp>threshold:
        GPIO.output(Buzzer_GPIO, GPIO.HIGH)
        GPIO.output(Relay_GPIO, GPIO.HIGH)
        return "ALARM ON"
    elif fire_status:
        GPIO.output(Buzzer_GPIO, GPIO.HIGH)
        return "ALARM ON"
    else:
        GPIO.output(Buzzer_GPIO, GPIO.LOW)
        GPIO.output(Relay_GPIO, GPIO.LOW)
        return "NORMAL"

def get_threshold():
    while True:
        user_input=input("Enter temperature threshold in degC: ")
        try:
            return float(user_input)

        except:
            print("Please enter a valid number.")

def main():
    threshold = get_threshold()
    print("Monitoring Started. Threshold=", threshold, "degC")
    print("Buzzer and fan will turn ON when temperature exceeds threshold.\n")

    setup_gpio()

    try:
        while True:
            sensor_data = read_bme280()

            temp = sensor_data["temperature"]
            hum = sensor_data["humidity"]
            ts = sensor_data["timestamp"]

            status = control_buzzer_fan(temp,threshold)


            print("Time: ", ts)
            print("Temperature: ", round(temp,2), "degC")
            print("Humidity: ", round(hum,2), "%")
            print("Status: ", status)
            print("")

            time.sleep(2)

    except KeyboardInterrupt:
        print("Program stopped by user.")

    finally:
        GPIO.output(Buzzer_GPIO, GPIO.LOW)
        GPIO.output(Relay_GPIO, GPIO.LOW)
        GPIO.cleanup()

if __name__=="__main__":
    main()