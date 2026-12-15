import csv
import time
from datetime import datetime
import serial

SERIAL_PORT = "COM3"
BAUD_RATE = 9600

timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
OUTPUT_FILE = f"valve_data_{timestamp}.csv"

def main():
    arduino = None
    try:
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # Wait for Arduino auto-reset
        print(f"Connected to {SERIAL_PORT} at {BAUD_RATE} bps.")

        input("\nPress Enter to send 'S' trigger and start automated sweep...")
        arduino.reset_input_buffer()
        arduino.write(b"S")

        print(f"\n[RECORDING] Sweep started. Logging telemetry to: {OUTPUT_FILE}\n")

        with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["Time(ms)", "Pressure(kPa)", "DeltaP(kPa)", "Flow(L/min)", "Opening(deg)"])

            while True:
                line = arduino.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue

                fields = line.split(",")
                if len(fields) == 5 and fields[0] != "Time(ms)":
                    writer.writerow(fields)
                    print(f"P: {fields[1]} kPa | dP: {fields[2]} kPa | Q: {fields[3]} L/min | Angle: {fields[4]} deg")

    except KeyboardInterrupt:
        print(f"\nAcquisition stopped by user. Data saved to {OUTPUT_FILE}.")
    except Exception as exc:
        print(f"Serial error: {exc}")
    finally:
        if arduino is not None and arduino.is_open:
            arduino.close()
            print("Serial port closed.")

if __name__ == "__main__":
    main()
