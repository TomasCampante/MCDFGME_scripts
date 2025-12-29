#!/usr/bin/env python3
"""
MCDFGME .f06 File Reader

Parses MCDFGME nonradtrans*.f06 files and extracts:
- Energy levels with configurations, term symbols, and energies

Date: December 2025
"""

import re
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional


class MCDFGMEf06Reader:
    """
    Reader for MCDFGME .f06 output files (nonradtrans).

    Extracts atomic structure data organized by level blocks:
    - Configuration, term symbol, 2J, energy (Etot_[StPtg])
    """

    def __init__(self, filepath: str, verbose: bool = False):
        """
        Initialize reader.

        Parameters
        ----------
        filepath : str
            Path to .f06 file
        verbose : bool
            Print debug information
        """
        self.filepath = Path(filepath)
        self.verbose = verbose
        self.lines = self._read_file()
        self.levels = []

    def _read_file(self) -> List[str]:
        """Read file with proper encoding."""
        try:
            with open(self.filepath, "r", encoding="latin-1") as f:
                return f.readlines()
        except FileNotFoundError:
            raise FileNotFoundError(f"File not found: {self.filepath}")

    def _extract_2J_from_term(self, term: str) -> Optional[float]:
        """
        Extract 2J value from a term symbol like 3P1, 1S0, 2S1/2.
        Last character(s) give the J value.
        """
        term = term.strip()

        # Pattern: 3P1/2 or 3P1 or 2S1/2
        # Extract the J part (after the letter)
        match = re.search(r"[A-Z]+(\d+(?:/\d+)?)$", term)
        if match:
            j_str = match.group(1)
            if "/" in j_str:
                parts = j_str.split("/")
                return float(parts[0])
            return float(j_str) * 2

        return None

    def _compute_parity(self, config: str) -> Optional[int]:
        """Compute parity (0=even, 1=odd) from a configuration string."""
        if not config:
            return None

        l_map = {"s": 0, "p": 1, "d": 2, "f": 3, "g": 4}
        exponent_mod2 = 0

        for token in config.split():
            m = re.match(r"(\d+)([spdfg])\*?(\d+)?", token)
            if not m:
                continue
            orbital_l = l_map.get(m.group(2))
            if orbital_l is None:
                continue
            try:
                n_electrons = int(m.group(3)) if m.group(3) else 1
            except ValueError:
                continue
            exponent_mod2 = (exponent_mod2 + (orbital_l * n_electrons)) % 2

        if exponent_mod2 == 0:
            return 0
        return 1

    def _extract_2j(self, term_string: str) -> Optional[float]:
        """Extract 2J value from term symbol string."""
        match_slash = re.search(r"2J=(\d+/\d+)", term_string)
        if match_slash:
            parts = match_slash.group(1).split("/")
            return float(parts[0]) / float(parts[1])

        match_j = re.search(r"2J=(\d+)", term_string)
        if match_j:
            return float(match_j.group(1))

        return None

    def _parse_levels(self) -> List[Dict]:
        """
        Parse level blocks from file.

        Key insight: Each level block is delimited by "mdf" header lines and "Etot_[StPtg]" line.
        The actual LSJ levels appear BETWEEN these markers, not after.
        """
        levels = []
        i = 0

        while i < len(self.lines):
            line = self.lines[i]

            match = re.match(
                r"^\s*(\d+)\s+([\w\s*]+?)\s+([A-Z0-9,/]+)\s+2J=(\d+)\s+neigv=(\d+)",
                line,
            )

            if match:
                level_id = match.group(1)
                config_str = match.group(2).strip()
                term_header = match.group(3)
                header_j_value = float(match.group(4))
                neigv = int(match.group(5))

                if self.verbose:
                    print(
                        f"[LEVEL] ID={level_id}, neigv={neigv}, config={config_str}, term_header={term_header}, 2J={header_j_value}"
                    )

                config_line = None
                for j in range(i + 1, min(i + 100, len(self.lines))):
                    if "Configuration(s)" in self.lines[j]:
                        for k in range(j + 1, min(j + 10, len(self.lines))):
                            cfg_text = self.lines[k].strip()
                            if cfg_text and re.search(r"\d+[spdf]", cfg_text):
                                config_line = cfg_text
                                break
                        break

                dominant_lsj_term = None
                energy_ev = None
                contribs = {}
                jj_configs = []
                capturing_jj = False
                jj_captured = False

                for j in range(i + 1, min(i + 2000, len(self.lines))):
                    if "LSJ label:" in self.lines[j]:
                        match_lsj = re.search(
                            r"LSJ label:\s*\[([^\]]+)\]#", self.lines[j]
                        )
                        if match_lsj:
                            dominant_lsj_term = match_lsj.group(1)
                            if self.verbose:
                                print(f"  Found dominant LSJ term: {dominant_lsj_term}")

                    if (
                        "List of jj configurations with a weight" in self.lines[j]
                        and not jj_captured
                    ):
                        capturing_jj = True
                        continue

                    if capturing_jj:
                        jj_match = re.match(
                            r"\s*([\w*\s]+?)\s+([0-9]+\.[0-9]+)\s*%", self.lines[j]
                        )
                        if jj_match:
                            cfg = jj_match.group(1).strip()
                            try:
                                wt = float(jj_match.group(2))
                                jj_configs.append((cfg, wt))
                            except ValueError:
                                pass
                            continue
                        if not self.lines[j].strip() or self.lines[j].startswith(
                            "  LSJ label"
                        ):
                            capturing_jj = False
                            jj_captured = True

                    match_contrib = re.match(
                        r"\s*E[\[(]([^\]\)]+)[\]\)]\s*=\s*([-+]?[\d.E+-]+)\s+au\s+([-+]?[\d.E+-]+)\s+eV",
                        self.lines[j],
                    )
                    if match_contrib:
                        label = match_contrib.group(1).strip()
                        try:
                            contribs[label] = float(match_contrib.group(3))
                        except ValueError:
                            pass

                    if "Etot_[StPtg]=" in self.lines[j]:
                        match_energy = re.search(
                            r"Etot_\[StPtg\]=.*?au\s+([-+]?[\d.eE+-]+)\s+eV",
                            self.lines[j],
                        )
                        if match_energy:
                            try:
                                energy_ev = float(match_energy.group(1))
                                if self.verbose:
                                    print(f"  Found energy: {energy_ev} eV")
                            except ValueError:
                                pass
                        break

                if dominant_lsj_term:
                    term = dominant_lsj_term
                    if self.verbose:
                        print(f"  Using dominant LSJ term: {term}")
                else:
                    term = term_header.split(",")[0].strip()
                    if self.verbose:
                        print(f"  Using header term (fallback): {term}")

                config_for_parity = config_line or config_str
                parity = self._compute_parity(config_for_parity)

                composite_id = f"{level_id}_{neigv}"

                term_2j = self._extract_2J_from_term(term)
                if term_2j is None:
                    term_2j = header_j_value

                if not jj_configs:
                    primary_config = config_line or config_str
                    jj_configs = [(primary_config, 100.0)]

                total_weight = sum(w for _, w in jj_configs)
                if abs(total_weight - 100.0) > 0.01:
                    print(
                        f"Warning: Level {composite_id} jj config weights sum to {total_weight:.2f}%, not 100%"
                    )

                record = {
                    "level_id": composite_id,
                    "original_number": level_id,
                    "neigv": neigv,
                    "configuration": config_str,
                    "configuration_detail": config_line or "",
                    "term_symbol": term,
                    "2J": term_2j,
                    "energy_eV": energy_ev,
                    "parity": parity,
                    "jj_config_weights": json.dumps(jj_configs),
                }
                record.update(contribs)
                levels.append(record)

                i += 1
            else:
                i += 1

        return levels

    def read(self) -> pd.DataFrame:
        """Parse file and return the levels dataframe."""
        print(f"Reading {self.filepath}...")

        self.levels = self._parse_levels()

        seen_levels = set()
        unique_levels = []
        for level in self.levels:
            key = (level["original_number"], level["neigv"])
            if key not in seen_levels:
                unique_levels.append(level)
                seen_levels.add(key)

        self.levels = unique_levels

        levels_df = pd.DataFrame(self.levels)

        print("Results:")
        print(f"  Levels extracted: {len(levels_df)}")

        return levels_df

    def save_csv(self, levels_output: str = "levels.csv"):
        """Save levels dataframe to CSV."""
        levels_df = self.read()
        levels_df.to_csv(levels_output, index=False)

        print("Output files:")
        print(f"  Levels: {levels_output}")
