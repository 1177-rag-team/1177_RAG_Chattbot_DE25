import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, call, patch

import ingestion


class IngestionTests(unittest.TestCase):
    def run_ingestion(self, raw_path):
        table = MagicMock()
        table.count_rows.return_value = 2
        with (
            patch.object(ingestion, "RAW_DATA_PATH", raw_path),
            patch.object(ingestion.time, "sleep"),
            redirect_stdout(StringIO()) as output,
        ):
            ingestion.ingest_pages(table)
        return table, output.getvalue()

    def test_ingests_json_pages_and_preserves_source_information(self):
        body = "Här finns information om hur du hittar rätt i vården. " * 4
        pages = [
            {
                "url": "https://www.1177.se/test-page/",
                "title": "Första sidan",
                "text": "## Information\n" + body,
            },
            {
                "url": "https://www.1177.se/another-page/",
                "title": "Andra sidan",
                "text": "## Information\n" + body,
            },
        ]
        with TemporaryDirectory() as folder:
            raw_path = Path(folder)
            for number, page in enumerate(pages):
                (raw_path / f"{number}.json").write_text(
                    json.dumps(page), encoding="utf-8"
                )
            (raw_path / "ignored.txt").write_text("This is not JSON.", encoding="utf-8")
            table, _ = self.run_ingestion(raw_path)

        self.assertEqual(table.add.call_count, 2)
        self.assertEqual(
            table.delete.call_args_list,
            [
                call("doc_id = 'test-page'"),
                call("doc_id = 'another-page'"),
            ],
        )
        records = [
            record for batch in table.add.call_args_list for record in batch.args[0]
        ]
        self.assertEqual(len(records), 2)
        for record, page in zip(records, pages):
            self.assertEqual(record["url"], page["url"])
            self.assertEqual(record["title"], page["title"])
            self.assertEqual(record["section"], "Information")
            self.assertIn(body.strip(), record["text"])

    def test_empty_folder_does_not_write_to_table(self):
        with TemporaryDirectory() as folder:
            table, output = self.run_ingestion(Path(folder))
        table.add.assert_not_called()
        table.delete.assert_not_called()
        self.assertIn("No json files", output)


if __name__ == "__main__":
    unittest.main()
