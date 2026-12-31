# Pico Throttle Logger

A lightweight data logger for the Raspberry Pi Pico running MicroPython. It samples
temperature and throttle percentage at a fixed interval, records button-press events,
and appends each reading as a row to `flight.csv`.

## Features

- Fixed-interval sampling of temperature and throttle percentage
- Button-press events recorded in the same row as the reading
- Timestamps that continue across reboots using a stored offset
- Runs standalone on the Pico with no host computer required

## Output format

Each row in `flight.csv` has four columns:

| Column         | Description                                  |
|----------------|----------------------------------------------|
| `t_s`          | Elapsed time in seconds, continuous across power cycles |
| `temp_c`       | Temperature in degrees Celsius               |
| `throttle_pct` | Throttle position, 0–100                     |
| `event`        | Press flag (`CHECK`) or blank                |

Example rows:
​```
t_s,temp_c,throttle_pct,event
1.0,14.6,22,
2.0,15.6,23,
3.0,18.1,22,CHECK
4.0,19.7,22,
5.0,17.4,21,
6.0,19.7,22,
​```
