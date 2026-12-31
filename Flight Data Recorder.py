import math
import os
import time
from machine import ADC, Pin


period = 1000                      # sample every one second
last = time.ticks_ms()
boot = time.ticks_ms()             # reference point for this session

button = Pin(15, Pin.IN)           # external pull-up
fileName = "flight.csv"


def read_last_line(path): #For the flight.csv file, if already pre-existing file, take time off last line, else create new file
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            pos = f.tell() - 1
            if pos < 0:
                return None
            f.seek(pos)
            if f.read(1) == b"\n":
                pos -= 1
            while pos >= 0:
                f.seek(pos)
                if f.read(1) == b"\n":
                    break
                pos -= 1
            f.seek(pos + 1)
            return f.readline().decode().strip()
    except OSError:
        return None


def log_line(line): #Adding in the data to the file
    try:
        with open(fileName, "a") as f:
            f.write(line + "\n")
    except OSError:
        print("write failed")
        
if fileName not in os.listdir(): #Only if the file is new
    log_line("t_s,temp_c,throttle_pct,event") #Creatse heading


offset = 0.0
lastLine = read_last_line(fileName)
if lastLine and not lastLine.startswith("#") and not lastLine.startswith("t_s"):
    try:
        offset = float(lastLine.split(",")[0]) #To get the last timing if possible
    except ValueError:
        offset = 0.0


def elapsed(): #measures time against itself
    return offset + time.ticks_diff(time.ticks_ms(), boot) / 1000

adc = ADC(26)                      # thermistor divider on GP26
R_fixed, Beta, R0, T0, Vcc = 10000, 3950, 10000, 298.15, 3.3


def read_temp(): #Get temperature reading
    raw = adc.read_u16()
    v = raw / 65535 * Vcc
    if v <= 0.01 or v >= 3.29:     # open or shorted sensor
        return None
    r = R_fixed * (Vcc - v) / v
    return 1 / (1/T0 + (1/Beta) * math.log(r / R0)) - 273.15


pot = ADC(27)                      # potentiometer on GP27


def read_throttle(): #Get voltage from potentiometer reading
    """Throttle position 0-100%."""
    return pot.read_u16() * 100 // 65535


def read_all(): #Getting both temp + pot data at once
    return read_temp(), read_throttle()

while True:
    # latch the button on every pass so quick taps aren't missed
    
    button_pressed = False
    
    if not button.value():
        button_pressed = True

    now = time.ticks_ms()
    
    if time.ticks_diff(now, last) >= period: #Cooperative syncing instead of using time.sleep
        last = now
        temp, throttle = read_all()

        temp_str = f"{temp:.1f}" if temp is not None else "ERR" #If issue with temp, it's brought up

        
        flag = "CHECK" if button_pressed else "" #If button is pressed, it should be mentioned

        line = f"{elapsed():.1f},{temp_str},{throttle},{flag}"
        print(line)
        log_line(line)

        button_pressed = False    