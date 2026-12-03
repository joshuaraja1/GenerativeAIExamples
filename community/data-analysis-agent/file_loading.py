# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path

import pandas as pd


def load_uploaded_data(file):
    """Read the first worksheet of an Excel file, or a CSV, into a DataFrame."""
    extension = Path(file.name).suffix.lower()
    if extension == ".csv":
        return pd.read_csv(file)
    if extension == ".xlsx":
        return pd.read_excel(file, engine="openpyxl")
    if extension == ".xls":
        return pd.read_excel(file, engine="xlrd")
    raise ValueError(f"Unsupported file type: {extension or 'none'}")
