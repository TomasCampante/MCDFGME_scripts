# MCDFGME Reader

A Python package for parsing MCDFGME .f06 output files (nonradtrans format).

## Features

- **Level extraction**: Parses energy levels with configurations, term symbols, J values, and energies
- **jj configuration weights**: Captures configuration mixing percentages
- **Energy contributions**: Stores individual energy term contributions (Coulomb, Breit, etc.)
- **Parity computation**: Automatically computes parity from electronic configurations

## Installation

### From source (development mode)

```bash
cd mcdfgme-reader
pip install -e .
```

### With development dependencies

```bash
pip install -e ".[dev]"
```

## Usage

### As a Python package

```python
from mcdfgme_reader import MCDFGMEf06Reader

# Read .f06 file
reader = MCDFGMEf06Reader('path/to/nonradtrans.f06', verbose=False)
levels_df = reader.read()

# Save to CSV
reader.save_csv('levels.csv')

# Access dataframe directly
print(levels_df.head())
```

### Command-line interface

```bash
# Basic usage
mcdfgme-read input.f06

# Custom output file
mcdfgme-read input.f06 -l my_levels.csv

# Verbose mode
mcdfgme-read input.f06 -v
```

## Output Data

### Levels DataFrame

Columns:
- `level_id`: Unique identifier (number_neigv)
- `original_number`: Original level number from file
- `neigv`: Eigenvector index
- `configuration`: Configuration string from header
- `configuration_detail`: Detailed configuration (if available)
- `term_symbol`: Term symbol (e.g., "2S1/2", "3P0")
- `2J`: Two times the total angular momentum J
- `energy_eV`: Total energy in eV
- `parity`: Parity (0=even, 1=odd)
- `jj_config_weights`: JSON array of (configuration, weight%) tuples
- Additional energy contribution columns (e.g., "Coul", "Breit", etc.)

## File Format

This package parses MCDFGME `.f06` output files with the following structure:

```
001  1s1 2s2 2p6    2S1/2    2J=1    neigv=1                                mdf 
...
LSJ label:        [2S1/2]#1LS1     with weight:  0.99996758
...
Etot_[StPtg]= -9.6714748047E+01 au      -2631.74225 eV
```

## Requirements

- Python >= 3.8
- pandas >= 1.3.0

## Development

### Running tests

```bash
pytest
```

### Running tests with coverage

```bash
pytest --cov=mcdfgme_reader --cov-report=html
```

## License

MIT License

## Author

RF Silva, December 2025
