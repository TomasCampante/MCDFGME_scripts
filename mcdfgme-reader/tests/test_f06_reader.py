#!/usr/bin/env python3
"""
Tests for MCDFGME f06 reader
"""

import pytest
import pandas as pd
from pathlib import Path
from mcdfgme_reader import MCDFGMEf06Reader


class TestMCDFGMEf06Reader:
    """Test suite for MCDFGMEf06Reader class."""

    def test_initialization(self):
        """Test reader initialization."""
        # Test with non-existent file should raise error
        with pytest.raises(FileNotFoundError):
            reader = MCDFGMEf06Reader("nonexistent.f06")

    def test_extract_2J_from_term(self):
        """Test 2J extraction from term symbols."""
        reader = MCDFGMEf06Reader.__new__(MCDFGMEf06Reader)

        # Test simple terms
        assert reader._extract_2J_from_term("1S0") == 0
        assert reader._extract_2J_from_term("3P1") == 2
        assert reader._extract_2J_from_term("3P2") == 4

        # Test half-integer J (2S1/2 means J=1/2, so 2J=1)
        assert reader._extract_2J_from_term("2S1/2") == 1
        assert reader._extract_2J_from_term("2P1/2") == 1
        assert reader._extract_2J_from_term("2P3/2") == 3

    def test_compute_parity(self):
        """Test parity computation from configurations."""
        reader = MCDFGMEf06Reader.__new__(MCDFGMEf06Reader)

        # Even parity configurations
        assert reader._compute_parity("1s2") == 0  # l=0, n=2: (0*2) mod 2 = 0
        assert reader._compute_parity("1s2 2s2") == 0  # (0*2 + 0*2) mod 2 = 0
        assert reader._compute_parity("1s2 2p2") == 0  # (0*2 + 1*2) mod 2 = 0

        # Odd parity configurations
        assert reader._compute_parity("1s2 2p1") == 1  # (0*2 + 1*1) mod 2 = 1
        assert reader._compute_parity("2p1") == 1  # (1*1) mod 2 = 1
        assert reader._compute_parity("1s2 2p3") == 1  # (0*2 + 1*3) mod 2 = 1

        # With asterisk notation
        assert reader._compute_parity("1s*2 2p*1") == 1

    def test_extract_2j(self):
        """Test 2J extraction from term strings."""
        reader = MCDFGMEf06Reader.__new__(MCDFGMEf06Reader)

        # Test 2J= format
        assert reader._extract_2j("2J=1") == 1
        assert reader._extract_2j("2J=0") == 0
        assert reader._extract_2j("2J=3") == 3

        # Test fractional 2J
        assert reader._extract_2j("2J=1/2") == 0.5
        assert reader._extract_2j("2J=3/2") == 1.5


class TestDataFrameOutput:
    """Test DataFrame output structure and contents."""

    @pytest.fixture
    def sample_data(self, tmp_path):
        """Create a minimal sample .f06 file for testing."""
        sample_content = """
001  1s2 2s2 2p5    2P1/2    2J=1    neigv=1                                mdf 
 
 Configuration(s)
    1s2 2s2 2p5
    
  LSJ label:        [2P1/2]#1LS1     with weight:  0.99996758

  List of jj configurations with a weight >   1.000%
    1s2 2s2 2p*5                          99.997%

Etot_[StPtg]= -1.0000000000E+02 au      -2721.00000 eV

002  1s2 2s2 2p5    2P3/2    2J=3    neigv=1                                mdf 

  LSJ label:        [2P3/2]#1LS1     with weight:  0.99996758
  
  List of jj configurations with a weight >   1.000%
    1s2 2s2 2p*5                          99.997%

Etot_[StPtg]= -1.0100000000E+02 au      -2748.00000 eV

001  2P1/2 -> 1S0 1s2 2s2                                                   1st mdf 

For Auger transition of energy   5.0000000E+02 (eV)  Total rate is...

Tot Auger transition rate is    1.0000000E+13 (s-1)
"""
        f06_file = tmp_path / "test.f06"
        f06_file.write_text(sample_content)
        return f06_file

    def test_read_returns_dataframe(self, sample_data):
        """Test that read() returns a DataFrame."""
        reader = MCDFGMEf06Reader(str(sample_data))
        levels_df = reader.read()

        assert isinstance(levels_df, pd.DataFrame)

    def test_levels_dataframe_structure(self, sample_data):
        """Test that levels DataFrame has expected columns."""
        reader = MCDFGMEf06Reader(str(sample_data))
        levels_df = reader.read()

        expected_cols = [
            "level_id",
            "original_number",
            "neigv",
            "configuration",
            "configuration_detail",
            "term_symbol",
            "2J",
            "energy_eV",
            "parity",
            "jj_config_weights",
        ]

        for col in expected_cols:
            assert col in levels_df.columns

    def test_levels_data_content(self, sample_data):
        """Test that parsed level data is correct."""
        reader = MCDFGMEf06Reader(str(sample_data))
        levels_df = reader.read()

        # Should have 2 levels
        assert len(levels_df) == 2

        # Check first level
        level1 = levels_df[levels_df["original_number"] == "001"].iloc[0]
        assert level1["term_symbol"] == "2P1/2"
        assert level1["2J"] == 1
        assert abs(level1["energy_eV"] - (-2721.0)) < 0.1
        assert level1["parity"] == 1  # 2p5 should be odd

        # Check second level
        level2 = levels_df[levels_df["original_number"] == "002"].iloc[0]
        assert level2["term_symbol"] == "2P3/2"
        assert level2["2J"] == 3
        assert abs(level2["energy_eV"] - (-2748.0)) < 0.1

    def test_save_csv(self, sample_data, tmp_path):
        """Test saving to CSV files."""
        reader = MCDFGMEf06Reader(str(sample_data))

        levels_file = tmp_path / "levels_test.csv"

        reader.save_csv(str(levels_file))

        # Check file was created
        assert levels_file.exists()

        # Check file can be read back
        levels_df = pd.read_csv(levels_file)

        assert len(levels_df) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
