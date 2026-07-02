"""CLI: python -m src.run data/sample_sales.csv --title "Q2 Sales Review" """
import argparse
import pathlib

from .agent import generate_brief


def main():
    ap = argparse.ArgumentParser(description="Generate an executive brief from a CSV.")
    ap.add_argument("csv", help="Path to the CSV file")
    ap.add_argument("--title", default="Data Brief", help="Report title")
    ap.add_argument("--outdir", default="output", help="Output directory")
    args = ap.parse_args()

    brief = generate_brief(args.csv, args.title)

    outdir = pathlib.Path(args.outdir)
    outdir.mkdir(exist_ok=True)
    slug = args.title.replace(" ", "-")
    out = outdir / f"{slug}.md"
    out.write_text(f"# {args.title}\n\n{brief}\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
