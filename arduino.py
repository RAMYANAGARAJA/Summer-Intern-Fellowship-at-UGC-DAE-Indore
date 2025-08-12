import serial
import time

print(" Starting script...")

try:
    ser = serial.Serial('COM4', 9600, timeout=1)
    time.sleep(2)
    print("Connected to Arduino on COM4")

    while True:
        if ser.in_waiting:
            line = ser.readline().decode('utf-8').strip()
            print(f"A0 analog value: {line}")
except KeyboardInterrupt:
    print("\n Stopped by user.")
except serial.SerialException as e:
    print(f"Serial error: {e}")
except Exception as e:
    print(f" Unexpected error: {e}")
finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("Serial port closed.")
