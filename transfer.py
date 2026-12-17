"""Find the earliest feasible onward departure in a one-day timetable."""

import argparse
import csv
from datetime import datetime


def read_time(value):
    parsed = datetime.strptime(value, "%H:%M")
    return parsed.hour * 60 + parsed.minute


def next_departure(source, route, earliest):
    reader = csv.DictReader(source, strict=True)
    if reader.fieldnames != ["route", "departure"]:
        raise ValueError("expected route,departure columns")
    departures = []
    for line, row in enumerate(reader, start=2):
        if None in row or not row["route"] or not row["departure"]:
            raise ValueError(f"invalid timetable row {line}")
        departure = read_time(row["departure"])
        if row["route"] == route and departure >= earliest:
            departures.append(departure)
    return min(departures, default=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timetable")
    parser.add_argument("route")
    parser.add_argument("arrival", help="arrival time in HH:MM")
    parser.add_argument("minimum_transfer", type=int, help="transfer time in minutes")
    args = parser.parse_args()
    if args.minimum_transfer < 0:
        parser.error("minimum transfer time must be non-negative")
    try:
        arrival = read_time(args.arrival)
        with open(args.timetable, encoding="utf-8", newline="") as source:
            departure = next_departure(source, args.route, arrival + args.minimum_transfer)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"{error}\n")
    if departure is None:
        print("No feasible departure")
    else:
        hours, minutes = divmod(departure, 60)
        print(f"{hours:02d}:{minutes:02d} ({departure - arrival} min after arrival)")


if __name__ == "__main__":
    main()
