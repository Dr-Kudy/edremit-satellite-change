"""Run the frozen analysis without network access."""
import argparse
from .analysis import ROOT, DATA, analyse, verify, write


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--derived", action="store_true", help="Use fresh local measurements from tools/derive.py")
    args = cli.parse_args()
    verify()
    folder = ROOT / "build/derived" if args.derived else DATA
    report, tables = analyse(folder)
    output = ROOT / "build" / ("replay" if args.derived else "offline")
    write(output, report, tables)
    print(f'{report["common"]:,} common cells -> {report["both_august"]:,} August matches -> '
          f'{report["also_spring"]} spring repeats -> {report["selected"]} radar matches')
    for k, values in report["landsat_ndvi"].items():
        print(f'Landsat 8, {k}: mean NDVI change {values["mean"]:+.4f}')
    print("Further review:", ", ".join(report["priority"]))
    print("Exploratory screen. No verified land-cover labels or area estimate.")
    for name in ("summary.json", *tables):
        if (output / name).read_bytes() != (ROOT / "results" / name).read_bytes():
            raise SystemExit(f"Mismatch in {name}. Inspect {output}")
    print("PASS: four result files match.", output)


if __name__ == "__main__":
    main()
