import csv
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from musicmod import viewlist


class _EncodedStringIO(io.StringIO):
    encoding = "utf-8"


class TestViewList(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.tmpdir.name)

    def tearDown(self):
        self.tmpdir.cleanup()

    def _capture_stdout(self, func, *args, **kwargs) -> str:
        buf = _EncodedStringIO()
        with patch("sys.stdout", buf):
            func(*args, **kwargs)
        return buf.getvalue()

    def test_encode_decode_screen_utf8(self):
        with patch("sys.stdout", _EncodedStringIO()):
            self.assertEqual(viewlist.encode_decode_screen("Artista Ñ"), "Artista Ñ")

    def test_db_list_missing_file(self):
        output = self._capture_stdout(
            viewlist.db_list, str(self.base_path / "missing.db")
        )
        self.assertIn("Database does not exist", output)

    def test_db_list_reads_rows(self):
        db_path = self.base_path / "music.db"
        conn = sqlite3.connect(str(db_path))
        try:
            cur = conn.cursor()
            cur.execute("CREATE TABLE music (artist text, album text, track text)")
            cur.execute(
                "INSERT INTO music VALUES (?, ?, ?)",
                ("Artist 1", "Album 1", "Track 1"),
            )
            conn.commit()
        finally:
            conn.close()

        output = self._capture_stdout(viewlist.db_list, str(db_path))
        self.assertIn("Artist 1   |   Album 1   |   Track 1", output)

    def test_csv_list_missing_file(self):
        output = self._capture_stdout(
            viewlist.csv_list, str(self.base_path / "missing.csv")
        )
        self.assertIn("CSV file does not exist", output)

    def test_csv_list_reads_rows(self):
        csv_path = self.base_path / "music.csv"
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Artist 1", "Album 1", "Track 1"])

        output = self._capture_stdout(viewlist.csv_list, str(csv_path))
        self.assertIn("Artist 1, Album 1, Track 1", output)

    def test_json_list_missing_file(self):
        output = self._capture_stdout(
            viewlist.json_list, str(self.base_path / "missing.json")
        )
        self.assertIn("JSON file does not exist", output)

    def test_json_list_unknown_format(self):
        json_path = self.base_path / "unknown.json"
        json_path.write_text(
            json.dumps({"format": "other-format", "music": []}),
            encoding="utf-8",
        )

        output = self._capture_stdout(viewlist.json_list, str(json_path))
        self.assertIn("JSON file does not match a JSON music file", output)

    def test_json_list_music_format(self):
        json_path = self.base_path / "music_list.json"
        payload = {
            "format": "music-list",
            "music": [
                {
                    "artists": [
                        {
                            "name": "author-1",
                            "albums": [
                                {
                                    "title": "album-1_1",
                                    "tracks": [
                                        {"title": "track_1_1_1"},
                                        {"title": "track_1_1_2"},
                                    ],
                                }
                            ],
                        }
                    ]
                }
            ],
        }
        json_path.write_text(json.dumps(payload), encoding="utf-8")

        output = self._capture_stdout(viewlist.json_list, str(json_path))
        self.assertIn("Artist:  author-1", output)
        self.assertIn("Album:  album-1_1", output)
        self.assertIn("Track:  track_1_1_1", output)

    def test_json_list_tracks_format(self):
        json_path = self.base_path / "tracks_list.json"
        payload = {
            "format": "tracks-list",
            "music": [
                {
                    "artist": "author-1",
                    "album": "album-1_1",
                    "track": "track_1_1_1",
                }
            ],
        }
        json_path.write_text(json.dumps(payload), encoding="utf-8")

        output = self._capture_stdout(viewlist.json_list, str(json_path))
        self.assertIn("Artist: author-1", output)
        self.assertIn("Album: album-1_1", output)
        self.assertIn("Track: track_1_1_1", output)

    def test_xml_list_missing_file(self):
        output = self._capture_stdout(
            viewlist.xml_list, str(self.base_path / "missing.xml")
        )
        self.assertIn("XML file does not exist", output)

    def test_xml_list_unknown_format(self):
        xml_path = self.base_path / "unknown.xml"
        xml_path.write_text('<music format="other"></music>', encoding="utf-8")

        output = self._capture_stdout(viewlist.xml_list, str(xml_path))
        self.assertIn("XML file does not match an XML music file", output)

    def test_xml_list_music_format(self):
        xml_path = self.base_path / "music_list.xml"
        xml_path.write_text(
            '<music format="music-list">'
            '<artist name="author-1">'
            '<album title="album-1_1">'
            "<track>track_1_1_1</track>"
            "</album>"
            "</artist>"
            "</music>",
            encoding="utf-8",
        )

        output = self._capture_stdout(viewlist.xml_list, str(xml_path))
        self.assertIn("Format: music-list", output)
        self.assertIn("artist :  author-1", output)
        self.assertIn("album :  album-1_1", output)
        self.assertIn("track :  track_1_1_1", output)

    def test_xml_list_tracks_format(self):
        xml_path = self.base_path / "tracks_list.xml"
        xml_path.write_text(
            '<music format="tracks-list">'
            "<item>"
            "<artist>author-1</artist>"
            "<album>album-1_1</album>"
            "<track>track_1_1_1</track>"
            "</item>"
            "</music>",
            encoding="utf-8",
        )

        output = self._capture_stdout(viewlist.xml_list, str(xml_path))
        self.assertIn("Format: tracks-list", output)
        self.assertIn("artist :  author-1", output)
        self.assertIn("album :  album-1_1", output)
        self.assertIn("track :  track_1_1_1", output)

    def test_html_list_missing_file(self):
        output = self._capture_stdout(
            viewlist.html_list, str(self.base_path / "missing.html")
        )
        self.assertIn("HTML file does not exist", output)

    def test_html_list_parses_headings_and_tracks(self):
        html_path = self.base_path / "music.html"
        html_path.write_text(
            "<html><body>"
            "<h1>MUSIC LIST</h1>"
            "<h2>author-1</h2>"
            "<h3>album-1_1</h3>"
            "<ul><li>track_1_1_1</li></ul>"
            "</body></html>",
            encoding="utf-8",
        )

        output = self._capture_stdout(viewlist.html_list, str(html_path))
        self.assertIn("MUSIC LIST", output)
        self.assertIn("Artist: author-1", output)
        self.assertIn("Album: album-1_1", output)
        self.assertIn("Track: track_1_1_1", output)


if __name__ == "__main__":
    unittest.main()
    