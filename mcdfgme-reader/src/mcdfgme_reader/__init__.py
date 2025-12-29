"""
MCDFGME Reader Package

A Python package for parsing MCDFGME output files (.f06 nonradtrans format).
Extracts energy levels, term symbols, and Auger transition data.

Author: RF Silva
Date: December 2025
"""

from .f06_reader import MCDFGMEf06Reader

__version__ = "0.1.0"
__all__ = ["MCDFGMEf06Reader"]
