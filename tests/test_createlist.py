import csv
import io
import json
import os
import sqlite3
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from musicmod import createlist


class _EncodedStringIO(io.StringIO):
    encoding = "utf-8"


class TestCreateList(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.tmpdir.name)

        self.original_dict_artists = dict(createlist.dict_artists)
        createlist.dict_artists.clear()

        self.sample_data = {
            "Artist B": {
                "Album 2": ["Track B1.mp3"],
                "Album 1": ["Track A1.mp3", "Track A2.mp3"],
            },
            "Artist A": {
                "Album 0": ["Track 0.m4a"],
            },
        }

    def tearDown(self):
        createlist.dict_artists.clear()
        createlist.dict_artists.update(self.original_dict_artists)
        self.tmpdir.cleanup()

    def _build_music_tree(self) -> Path:
        root = self.base_path / "music"
        (root / "Artist 1" / "Album 1").mkdir(parents=True)
        (root / "Artist 1" / "Album 1" / "song1.mp3").touch()
        (root / "Artist 1" / "Album 1" / "song2.M4A").touch()
        (root / "Artist 1" / "Album 1" / "notes.txt").touch()
        (root / "Artist 1" / "EmptyAlbum").mkdir(parents=True)
        return root

    def test_load_music_list_filters_extensions(self):
        music_dir = self._build_music_tree()

        createlist.load_music_list(str(music_dir) + os.sep)

        self.assertIn("Artist 1", createlist.dict_artists)
        albums = createlist.dict_artists["Artist 1"]
        self.assertEqual(albums["Album 1"], ["song1.mp3", "song2.M4A"])
        self.assertEqual(albums["EmptyAlbum"], [])

    def test_write_file_and_file_list(self):
        createlist.dict_artists.update(self.sample_data)
        out_txt = self.base_path / "list.txt"

        createlist.file_list(str(out_txt))

        self.assertTrue(out_txt.exists())
        content = out_txt.read_text(encoding="utf-8")
        self.assertIn("MUSIC", content)
        self.assertIn("ARTIST: Artist A", content)
        self.assertIn("ALBUM: Album 0", content)
        self.assertIn("Track 0.m4a", content)

    def test_write_json_file_and_json_formats(self):
        createlist.dict_artists.update(self.sample_data)

        json_music = self.base_path / "music_list.json"
        createlist.json_list_music(str(json_music))
        self.assertTrue(json_music.exists())
        parsed_music = json.loads(json_music.read_text(encoding="utf-8"))
        self.assertEqual(parsed_music["format"], "music-list")

        json_tracks = self.base_path / "tracks_list.json"
        createlist.json_list_tracks(str(json_tracks))
        self.assertTrue(json_tracks.exists())
        parsed_tracks = json.loads(json_tracks.read_text(encoding="utf-8"))
        self.assertEqual(parsed_tracks["format"], "tracks-list")

    def test_xml_list_music_and_tracks(self):
        createlist.dict_artists.update(self.sample_data)

        xml_music = self.base_path / "music_list.xml"
        createlist.xml_list_music(str(xml_music))
        self.assertTrue(xml_music.exists())
        root_music = ET.fromstring(xml_music.read_text(encoding="utf-8"))
        self.assertEqual(root_music.attrib.get("format"), "music-list")

        xml_tracks = self.base_path / "tracks_list.xml"
        createlist.xml_list_tracks(str(xml_tracks))
        self.assertTrue(xml_tracks.exists())
        root_tracks = ET.fromstring(xml_tracks.read_text(encoding="utf-8"))
        self.assertEqual(root_tracks.attrib.get("format"), "tracks-list")

    def test_html_list_creates_document(self):
        createlist.dict_artists.update(self.sample_data)
        out_html = self.base_path / "music.html"

        createlist.html_list(str(out_html))

        self.assertTrue(out_html.exists())
        html = out_html.read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("MUSIC LIST", html)
        self.assertIn("Artist A", html)

    def test_print_list_outputs_sorted_hierarchy(self):
        createlist.dict_artists.update(self.sample_data)
        buf = _EncodedStringIO()

        with patch("sys.stdout", buf):
            createlist.print_list()

        output = buf.getvalue()
        self.assertIn("ARTIST:  Artist A", output)
        self.assertIn("ARTIST:  Artist B", output)
        self.assertLess(output.index("Artist A"), output.index("Artist B"))

    def test_csv_list_writes_rows(self):
        createlist.dict_artists.update(self.sample_data)
        out_csv = self.base_path / "music.csv"

        createlist.csv_list(str(out_csv))

        self.assertTrue(out_csv.exists())
        with out_csv.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        self.assertIn(["Artist A", "Album 0", "Track 0.m4a"], rows)

    def test_db_list_creates_sqlite_database(self):
        createlist.dict_artists.update(self.sample_data)
        out_db = self.base_path / "music.db"

        createlist.db_list(str(out_db))

        self.assertTrue(out_db.exists())
        conn = sqlite3.connect(str(out_db))
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {r[0] for r in cur.fetchall()}
            self.assertIn("music", tables)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
    