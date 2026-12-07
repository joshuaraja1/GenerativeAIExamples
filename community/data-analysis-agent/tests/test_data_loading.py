# SPDX-FileCopyrightText: Copyright (c) 2026 Joshua Raja
# SPDX-License-Identifier: Apache-2.0

import io
import sys
import unittest
from zipfile import BadZipFile
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loading import load_uploaded_data


class NamedBytesIO(io.BytesIO):
    def __init__(self, content, name):
        super().__init__(content)
        self.name = name


class DataLoadingTests(unittest.TestCase):
    def test_csv_upload(self):
        file = NamedBytesIO(b"name,score\nA,2\nB,3\n", "example.CSV")
        result = load_uploaded_data(file)
        self.assertEqual(result.to_dict("list"), {"name": ["A", "B"], "score": [2, 3]})

    def test_xlsx_upload(self):
        buffer = io.BytesIO()
        expected = pd.DataFrame({"name": ["A", "B"], "score": [2, 3]})
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            expected.to_excel(writer, index=False)
        result = load_uploaded_data(NamedBytesIO(buffer.getvalue(), "example.xlsx"))
        pd.testing.assert_frame_equal(result, expected)

    def test_xls_uses_legacy_excel_engine(self):
        file = NamedBytesIO(b"xls bytes", "example.xls")
        with patch("data_loading.pd.read_excel", return_value=pd.DataFrame()) as read_excel:
            load_uploaded_data(file)
        read_excel.assert_called_once_with(file, engine="xlrd")

    def test_rejects_unsupported_extension(self):
        with self.assertRaisesRegex(ValueError, "Unsupported file type"):
            load_uploaded_data(NamedBytesIO(b"not a dataset", "example.txt"))

    def test_malformed_xlsx_surfaces_parse_error(self):
        with self.assertRaises(BadZipFile):
            load_uploaded_data(NamedBytesIO(b"not a workbook", "broken.xlsx"))


if __name__ == "__main__":
    unittest.main()
