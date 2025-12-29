#!/usr/bin/env python3
"""
Quick test of the installed package using Python API
"""

from mcdfgme_reader import MCDFGMEf06Reader

# Test with actual file
f06_file = "/home/rfsilva/Downloads/neon_analysis_tomas/data_MCDFGME_FROZEN-CORE/nonradtrans_neon.f06"

print("Testing MCDFGME Reader Package")
print("=" * 60)

# Create reader
reader = MCDFGMEf06Reader(f06_file, verbose=False)

# Read data
levels_df = reader.read()

print("\n📊 Levels Summary:")
print(f"  Total levels: {len(levels_df)}")
print(f"  Configurations: {levels_df['configuration'].unique()}")
print(
    f"  Energy range: {levels_df['energy_eV'].min():.2f} to {levels_df['energy_eV'].max():.2f} eV"
)

print("\n✅ First 3 levels:")
print(
    levels_df[["level_id", "configuration", "term_symbol", "2J", "energy_eV"]].head(3)
)

print("\n✨ Package test successful!")
