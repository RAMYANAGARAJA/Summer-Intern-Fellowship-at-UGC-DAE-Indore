import time
import random

def analog_to_pressure(analog_input, pmin, pmax):
    pact = ((pmax - pmin) / 819.0) * analog_input
    return pact

def monitor_pressure(pmin, pmax):
    print("Range = {pmin} to {pmax} bar")


    while True:
        analog_input = random.randint(204, 1023)  

        pressure = analog_to_pressure(analog_input, pmin, pmax)
        print(f"Analog Input: {analog_input} | Pressure: {pressure:.2f} bar")

        if  pressure > 8:
            print("Pressure exceeded 8 bar. Please STOP the system.") #pressure exceeds 8 bar
            if pressure < 4:
               print("Pressure dropped below 4 bar. Please ON the system.") #pressure drops below 4 bar5

        time.sleep(1)

def select_range():
    return 0,10
    
pmin, pmax = select_range()
monitor_pressure(pmin, pmax)
