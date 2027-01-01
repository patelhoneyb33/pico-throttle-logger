import math
from machine import ADC, Pin
import time
import os

boot = time.ticks_ms() #Starting time in case the flight.csv file is empty

period, last = 1000, time.ticks_ms() #For cooperative scheduling

button = Pin(15, Pin.IN)

fileName = "flight.csv"

def checksum(text): #Get a checksum for every row
    return sum(text.encode()) & 0xFF #We get 2 digits for the checksum 

def verify(line):
    line = line.split()
    parts = line.split(",")
    check = parts[-1]
    body = ",".join(parts[:-1]) #Verify checksum by redoing it for the original data, minus the checksum
    
    if len(parts) < 2:
        return False
    try:
        checkConvert = int(check, 16)
        
    except ValueError:
        return False
    
    if checksum(body) == checkConvert:
        return True
    return False

def read_last_line(path):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)                 # jump to end of file
            pos = f.tell() - 1
            if pos < 0:
                return None

            f.seek(pos)
            if f.read(1) == b"\n":       # skip trailing newline
                pos -= 1

            while pos >= 0:              # walk back to previous newline
                f.seek(pos)
                if f.read(1) == b"\n":
                    break
                pos -= 1

            f.seek(pos + 1)
            return f.readline().decode().strip()
    except OSError:
        return None

def log_line(line):
    try:
        with open("flight.csv", "a") as f:
            f.write(line + "\n")
    except OSError:
        print("write failed")
        
offset = 0.0
lastLine = read_last_line(fileName)
if lastLine and not lastLine.startswith("#"):
    try:
        offset = float(lastLine.split(",")[0])
    except (ValueError, IndexError):
        offset = 0.0

if fileName not in os.listdir():
    log_line("t_s,temp_c,throttle_pct,event")


def read_temp(): #Gets temperature reading
    raw = adc.read_u16()
    v = raw / 65535 * Vcc
    if v <= 0.01 or v >= 3.29:
        return None
    r = R_fixed * (Vcc - v) / v
    return 1 / (1/T0 + (1/Beta) * math.log(r / R0)) - 273.15

pot = ADC(27) #Potentiometer

def read_throttle(): #Gets potentiameter reading
    throttle = (pot.read_u16() * 100 // 65535)
    return throttle

def read_all(): #Returns both temp and potentiameter at once
    return read_temp(), read_throttle()


        
def elapsed():
    return offset + time.ticks_diff(time.ticks_ms(), boot) / 1000

adc = ADC(26)
R_fixed, Beta, R0, T0, Vcc = 10000, 3950, 10000, 298.15, 3.3

while True: #Displaying data
    now = time.ticks_ms() #To ensure the timing between updates
    
    button_pressed = False
    
    if not button.value():
        button_pressed = True
        
    if time.ticks_diff(now, last) >= period: #To ensure data is collected/displayed every 1 second
        
        last = now #update
        temp, throttle = read_all()
        
        temp_str = f"{temp:.1f}" if temp is not None else "ERR" #If issue with temp, it's brought up
        
        flag = "CHECK" if button_pressed else ""

       
        
        line = f"{elapsed():.1f},{temp_str},{throttle}{flag}"
        
        finalLine = f"{line},{checksum(line):02X}"
                
        print(finalLine) #Display data + timestamp
        
        log_line(finalLine)
        
