"""Find the earliest feasible onward departure in a one-day timetable."""

import argparse
import csv
from datetime import datetime
from heapq import nsmallest


def read_time(value):
    parsed = datetime.strptime(value, "%H:%M")
    return parsed.hour * 60 + parsed.minute


def timetable_rows(source):
    reader = csv.DictReader(source, strict=True)
    if reader.fieldnames != ["route", "departure"]:
        raise ValueError("expected route,departure columns")
    for line, row in enumerate(reader, start=2):
        if None in row or not row["route"] or not row["departure"]:
            raise ValueError(f"invalid timetable row {line}")
        yield row["route"], read_time(row["departure"])


def feasible_departures(source, route, earliest, limit, latest=None):
    departures = set()
    for route_name, departure in timetable_rows(source):
        if route_name != route or departure < earliest:
            continue
        if latest is None or departure <= latest:
            departures.add(departure)
    return nsmallest(limit, departures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timetable")
    parser.add_argument("route", nargs="?")
    parser.add_argument("arrival", nargs="?", help="arrival time in HH:MM")
    parser.add_argument("minimum_transfer", nargs="?", type=int, help="transfer time in minutes")
    parser.add_argument("--limit", type=int, default=1, help="number of departure times to show")
    parser.add_argument("--max-wait", type=int, help="maximum minutes from arrival to departure")
    parser.add_argument("--list-routes", action="store_true", help="list route names in the timetable")
    args = parser.parse_args()
    if args.list_routes:
        if any(value is not None for value in (args.route, args.arrival, args.minimum_transfer)):
            parser.error("--list-routes takes only the timetable path")
        try:
            with open(args.timetable, encoding="utf-8", newline="") as source:
                routes = sorted({route for route, _ in timetable_rows(source)})
        except (OSError, ValueError, csv.Error) as error:
            parser.exit(2, f"{error}\n")
        for route in routes:
            print(route)
        return
    if any(value is None for value in (args.route, args.arrival, args.minimum_transfer)):
        parser.error("provide route, arrival, and minimum transfer time or use --list-routes")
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
