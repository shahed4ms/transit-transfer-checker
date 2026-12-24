# Transit Transfer Checker

Find the first onward departure that gives you enough time to transfer. This Python CLI validates a CSV timetable and scans unsorted departures for the selected route in one pass.

## Run

Requires Python 3.10 or newer. The sample timetable is synthetic.

```sh
python3 transfer.py timetable.csv B12 09:20 6
```

```text
09:26 (6 min after arrival)
```

The arguments specify the timetable path, onward route, arrival time, and minimum transfer time in minutes. A departure at the exact transfer threshold is eligible.

Add `--limit 3` to see up to three feasible departure times, earliest first. Repeated copies of the same departure time appear once. The default shows the first departure.

```sh
python3 transfer.py timetable.csv B12 09:20 6 --limit 3
```

```text
09:26 (6 min after arrival)
09:42 (22 min after arrival)
```

Use `--max-wait` to cap the total time from arrival to departure. A departure exactly at the cap is eligible. The cap must be at least the minimum transfer time.

```sh
python3 transfer.py timetable.csv B12 09:20 6 --limit 3 --max-wait 10
```

```text
09:26 (6 min after arrival)
```

The tool checks one service day in local time. It does not account for delays, midnight rollover, or walking routes.

## Resume bullet

Built a dependency-free Python CLI that validates transit timetable data and finds feasible connections in a single pass.


## List timetable routes

```sh
python3 transfer.py timetable.csv --list-routes
```

This prints the distinct route names in alphabetical order, one per line. It validates the entire timetable before printing.
