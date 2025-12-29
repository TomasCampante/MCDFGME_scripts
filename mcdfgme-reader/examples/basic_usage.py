#!/usr/bin/env python3
"""
Example: Basic usage of MCDFGME reader
"""

from mcdfgme_reader import MCDFGMEf06Reader
from pathlib import Path


def main():
    """Demonstrate basic usage of the MCDFGME reader."""

    # Example 1: Read a file and display basic info
    print("=" * 60)
    print("Example 1: Reading .f06 file")
    print("=" * 60)

    # Note: Update this path to point to your actual .f06 file
    f06_file = "path/to/your/nonradtrans.f06"

    if not Path(f06_file).exists():
        print(f"⚠️  File not found: {f06_file}")
        print("Please update the path in this example to point to a real .f06 file")
        return

    # Create reader instance
    reader = MCDFGMEf06Reader(f06_file, verbose=False)

    # Read and parse the file
    levels_df = reader.read()

    print("\n" + "=" * 60)
    print("Example 2: Exploring level data")
    print("=" * 60)

    # Display first few levels
    print("\nFirst 5 levels:")
    print(levels_df.head())

    # Display level statistics
    print(f"\nTotal levels: {len(levels_df)}")
    print(f"Unique configurations: {levels_df['configuration'].nunique()}")
    print(
        f"Energy range: {levels_df['energy_eV'].min():.2f} to {levels_df['energy_eV'].max():.2f} eV"
    )

    print("\n" + "=" * 60)
    print("Example 3: Filtering data")
    print("=" * 60)

    # Find specific term symbols
    term = "2S1/2"
    matching_levels = levels_df[levels_df["term_symbol"] == term]
    print(f"\nLevels with term symbol {term}:")
    print(matching_levels[["level_id", "configuration", "term_symbol", "energy_eV"]])

    print("\n" + "=" * 60)
    print("Example 4: Saving to CSV")
    print("=" * 60)

    # Save to custom output files
    levels_output = "example_levels.csv"
    levels_df.to_csv(levels_output, index=False)

    print(f"\n✓ Saved levels to: {levels_output}")
    print("✓ No transition data exported (disabled)")


if __name__ == "__main__":
    main()
