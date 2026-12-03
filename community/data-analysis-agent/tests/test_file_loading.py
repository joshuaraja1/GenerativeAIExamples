import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from file_loading import load_uploaded_data


class NamedBytesIO(io.BytesIO):
    def __init__(self, name, content):
        super().__init__(content)
        self.name = name


class FileLoadingTests(unittest.TestCase):
    def test_csv_upload(self):
        data = load_uploaded_data(NamedBytesIO("sales.csv", b"region,count\nWest,3\n"))
        self.assertEqual(data.to_dict("records"), [{"region": "West", "count": 3}])

    def test_xlsx_upload_reads_first_sheet(self):
        workbook = io.BytesIO()
        with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
            pd.DataFrame({"count": [3]}).to_excel(writer, index=False, sheet_name="Data")
            pd.DataFrame({"count": [9]}).to_excel(writer, index=False, sheet_name="Other")
        data = load_uploaded_data(NamedBytesIO("sales.XLSX", workbook.getvalue()))
        self.assertEqual(data.to_dict("records"), [{"count": 3}])

    def test_xls_uses_xlrd(self):
        file = NamedBytesIO("legacy.xls", b"sample")
        with patch("file_loading.pd.read_excel", return_value="loaded") as read_excel:
            self.assertEqual(load_uploaded_data(file), "loaded")
        read_excel.assert_called_once_with(file, engine="xlrd")

    def test_unsupported_type_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported file type"):
            load_uploaded_data(NamedBytesIO("data.txt", b"x"))


if __name__ == "__main__":
    unittest.main()
