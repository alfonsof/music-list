import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import musiclist


class TestMusicListCLI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.tmpdir.name)

    def tearDown(self):
        self.tmpdir.cleanup()

    def _run_main(self, argv):
        buf = io.StringIO()
        with patch("sys.argv", ["musiclist.py"] + argv), contextlib.redirect_stdout(buf):
            musiclist.main()
        return buf.getvalue()

    def test_is_dir_empty_returns_cwd(self):
        self.assertEqual(musiclist.is_dir(""), os.getcwd())

    def test_is_dir_valid_directory(self):
        valid_dir = str(self.base_path)
        self.assertEqual(musiclist.is_dir(valid_dir), valid_dir)

    def test_is_dir_invalid_exits_with_error(self):
        missing = str(self.base_path / "no_existe")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit) as cm:
            musiclist.is_dir(missing)
        self.assertEqual(cm.exception.code, 1)
        self.assertIn(f"Error, directory '{missing}' does not exist", buf.getvalue())

    def test_main_no_args_prints_usage(self):
        output = self._run_main([])
        self.assertIn("usage: musiclist.py", output)
        self.assertIn("--htmlview HTML_VIEW", output)

    @patch("musiclist.createlist")
    def test_main_print_option_loads_and_prints(self, mock_create):
        music_dir = str(self.base_path)
        self._run_main(["--path", music_dir, "-p"])
        mock_create.load_music_list.assert_called_once_with(music_dir)
        mock_create.print_list.assert_called_once_with()

    @patch("musiclist.createlist")
    def test_main_create_all_output_formats(self, mock_create):
        music_dir = str(self.base_path)
        argv = [
            "--path", music_dir,
            "-f", "out.txt",
            "-d", "out.db",
            "-c", "out.csv",
            "-j", "music.json",
            "-j2", "tracks.json",
            "-x", "music.xml",
            "-x2", "tracks.xml",
            "--html", "out.html",
        ]
        self._run_main(argv)

        mock_create.load_music_list.assert_called_once_with(music_dir)
        mock_create.file_list.assert_called_once_with("out.txt")
        mock_create.db_list.assert_called_once_with("out.db")
        mock_create.csv_list.assert_called_once_with("out.csv")
        mock_create.json_list_music.assert_called_once_with("music.json")
        mock_create.json_list_tracks.assert_called_once_with("tracks.json")
        mock_create.xml_list_music.assert_called_once_with("music.xml")
        mock_create.xml_list_tracks.assert_called_once_with("tracks.xml")
        mock_create.html_list.assert_called_once_with("out.html")

    @patch("musiclist.createlist")
    @patch("musiclist.viewlist")
    def test_main_view_options_do_not_load_music_dir(self, mock_view, mock_create):
        argv = [
            "--dbview", "in.db",
            "--csvview", "in.csv",
            "--jsonview", "in.json",
            "--xmlview", "in.xml",
            "--htmlview", "in.html",
        ]
        self._run_main(argv)

        mock_create.load_music_list.assert_not_called()
        mock_view.db_list.assert_called_once_with("in.db")
        mock_view.csv_list.assert_called_once_with("in.csv")
        mock_view.json_list.assert_called_once_with("in.json")
        mock_view.xml_list.assert_called_once_with("in.xml")
        mock_view.html_list.assert_called_once_with("in.html")


if __name__ == "__main__":
    unittest.main()
    