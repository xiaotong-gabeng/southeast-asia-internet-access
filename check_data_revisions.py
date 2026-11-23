"""Check the World Bank's six-country series for new or revised observations."""
import argparse
import csv
import datetime
import json
import math
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT / "data" / "world_bank_internet_use.json"
COUNTRIES = {"IDN", "MYS", "PHL", "SGP", "THA", "VNM"}
INDICATOR = "IT.NET.USER.ZS"


def parse_snapshot(document):
    metadata, rows = document
    if metadata["pages"] != 1 or metadata["total"] != len(rows):
        raise ValueError("The snapshot must contain one complete API page.")
    values = {}
    for row in rows:
        key = (row["countryiso3code"], int(row["date"]))
        value = row["value"]
        if key in values or row["indicator"]["id"] != INDICATOR or key[0] not in COUNTRIES or key[1] < 2015:
            raise ValueError(f"Unexpected or duplicate entry: {key}")
        if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 100):
            raise ValueError(f"Invalid percentage for {key}.")
        values[key] = value
    if {country for country, _ in values} != COUNTRIES:
        raise ValueError("Snapshot must include all six countries.")
    return values


def compare(old, new):
    changes = []
    for country, year in sorted(old.keys() | new.keys()):
        before, after = old.get((country, year)), new.get((country, year))
        if before == after:
            continue
        kind = "added" if before is None else "withdrawn" if after is None else "revised"
        changes.append((country, year, kind, before, after))
    return changes


def common_year(values):
    years = {year for _, year in values}
    return max((y for y in years if all(values.get((c, y)) is not None for c in COUNTRIES)), default=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--candidate", type=Path, help="Check a saved response instead of fetching the API.")
    parser.add_argument("--output-dir", type=Path, help="Write the candidate snapshot, change log, and latest common-year table.")
    args = parser.parse_args()
    url = (
        "https://api.worldbank.org/v2/country/IDN;MYS;PHL;SGP;THA;VNM/"
        f"indicator/{INDICATOR}?date=2015:{datetime.date.today().year}&format=json&per_page=1000"
    )
    try:
        if args.candidate:
            document = json.loads(args.candidate.read_bytes())
        else:
            with urlopen(url, timeout=25) as response:
                document = json.load(response)
        old = parse_snapshot(json.loads(args.baseline.read_bytes()))
        new = parse_snapshot(document)
        latest = common_year(new)
        if latest is None:
            raise ValueError("No common comparison year is available.")
        changes = compare(old, new)
        print(f"Common year: {common_year(old)} -> {latest}. Changes: {len(changes)}.")
        for country, year, kind, before, after in changes:
            print(f"{country} {year}: {kind} ({before} -> {after})")
        if args.output_dir:
            directory = args.output_dir
            names = ("world-bank-candidate.json", "revisions.csv", "latest-common-year.csv")
            candidate, report, comparison = (directory / name for name in names)
            input_paths = {path.resolve() for path in (args.baseline, args.candidate) if path}
            if any(path.resolve() in input_paths for path in (candidate, report, comparison)):
                raise ValueError("Output paths overlap an input snapshot.")
            directory.mkdir(parents=True, exist_ok=True)
            candidate.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            for path, header, rows in (
                (report, ("iso3", "year", "change", "previous_pct", "candidate_pct"), changes),
                (comparison, ("iso3", "year", "internet_use_pct"),
                 [(country, latest, new[country, latest]) for country in sorted(COUNTRIES)]),
            ):
                with path.open("w", encoding="utf-8", newline="") as file:
                    writer = csv.writer(file, lineterminator="\n")
                    writer.writerow(header)
                    writer.writerows(rows)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(2, f"Could not check data revisions: {error}\n")


if __name__ == "__main__":
    main()
