# SPDX-FileCopyrightText: Copyright (c) 2026 Joshua Raja
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path

import pandas as pd


def load_uploaded_data(file):
    """Read a CSV or Excel upload into the data-analysis agent's DataFrame."""
    suffix = Path(file.name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file)
    if suffix == ".xlsx":
        return pd.read_excel(file, engine="openpyxl")
    if suffix == ".xls":
        return pd.read_excel(file, engine="xlrd")
    raise ValueError(f"Unsupported file type: {suffix or 'none'}")
