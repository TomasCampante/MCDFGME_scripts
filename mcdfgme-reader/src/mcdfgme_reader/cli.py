#!/usr/bin/env python3
"""
Command-line interface for MCDFGME reader.
"""

import argparse
from .f06_reader import MCDFGMEf06Reader


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Parse MCDFGME .f06 (nonradtrans) files"
    )
    parser.add_argument("input_file", help="Input .f06 file")
    parser.add_argument(
        "-l",
        "--levels",
        default="levels.csv",
        help="Output CSV for levels (default: levels.csv)",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    reader = MCDFGMEf06Reader(args.input_file, verbose=args.verbose)
    reader.save_csv(args.levels)


if __name__ == "__main__":
    main()
