"""Find the earliest feasible onward departure in a one-day timetable."""

import argparse
import csv
from datetime import datetime
from heapq import nsmallest


def read_time(value):
    parsed = datetime.strptime(value, "%H:%M")
    return parsed.hour * 60 + parsed.minute


def feasible_departures(source, route, earliest, limit, latest=None):
    reader = csv.DictReader(source, strict=True)
    if reader.fieldnames != ["route", "departure"]:
        raise ValueError("expected route,departure columns")
    departures = set()
    for line, row in enumerate(reader, start=2):
        if None in row or not row["route"] or not row["departure"]:
            raise ValueError(f"invalid timetable row {line}")
        departure = read_time(row["departure"])
        if row["route"] != route or departure < earliest:
            continue
        if latest is None or departure <= latest:
            departures.add(departure)
    return nsmallest(limit, departures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timetable")
    parser.add_argument("route")
    parser.add_argument("arrival", help="arrival time in HH:MM")
    parser.add_argument("minimum_transfer", type=int, help="transfer time in minutes")
    parser.add_argument("--limit", type=int, default=1, help="number of departure times to show")
    parser.add_argument("--max-wait", type=int, help="maximum minutes from arrival to departure")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("limit must be a positive integer")
    if args.minimum_transfer < 0:
        parser.error("minimum transfer time must be non-negative")
    if args.max_wait is not None and args.max_wait < args.minimum_transfer:
        parser.error("maximum wait must be at least the minimum transfer time")
    try:
        arrival = read_time(args.arrival)
        latest = None if args.max_wait is None else arrival + args.max_wait
        with open(args.timetable, encoding="utf-8", newline="") as source:
            departures = feasible_departures(
                source, args.route, arrival + args.minimum_transfer, args.limit, latest=latest
            )
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"{error}\n")
    if not departures:
        print("No feasible departure")
    for departure in departures:
        hours, minutes = divmod(departure, 60)
        print(f"{hours:02d}:{minutes:02d} ({departure - arrival} min after arrival)")


if __name__ == "__main__":
    main()
