# music-list

Zero-dependency Python CLI tool to scan local music libraries and export or inspect the catalog across multiple formats.

Currently scans `.mp3` and `.m4a` files (case-insensitive).

## Supported Export Formats

- Plain Text
- CSV
- HTML
- JSON (`Music List` and `Tracks List` layouts)
- XML (`Music List` and `Tracks List` layouts)
- SQLite database

## Requirements

- **Python**: 3.x
- **Packages**: standard library only; no third-party Python packages or external binaries required.

## Setup (Optional Virtual Environment)

Using a virtual environment is optional since there are no external dependencies, though recommended if you want an isolated workspace:

```bash
python -m venv .venv
```

Activate it:
- **Windows:** `.venv\Scripts\activate`
- **macOS/Linux:** `source .venv/bin/activate`

To deactivate when finished:

```bash
deactivate
```

## Usage

The tool expects a directory structure organized by **artist / album / track**:

```text
music/
├── artist_1/
│   ├── album_1_1/
│   │   ├── track_1_1_1.mp3
│   │   ├── track_1_1_2.mp3
│   │   └── track_1_1_3.mp3
│   └── album_1_2/
│       ├── track_1_2_1.m4a
│       └── track_1_2_2.m4a
└── artist_2/
    └── album_2_1/
        ├── track_2_1_1.mp3
        └── track_2_1_2.mp3
```

Run the CLI with:

```bash
python musiclist.py <options>
```

### Options

| Flag | Description |
| :--- | :--- |
| `--path <dir>` | Directory where the music library is located (defaults to current directory) |
| `-p`, `--print` | Print the music list to the terminal |
| `-f`, `--file <name>` | Export music list to a plain text file |
| `-d`, `--db <name>` | Export music list to a SQLite database |
| `-c`, `--csv <name>` | Export music list to a CSV file |
| `-j`, `--json <name>` | Export music list (hierarchical `music-list` format) to JSON |
| `-j2`, `--json2 <name>` | Export music list (flat `tracks-list` format) to JSON |
| `-x`, `--xml <name>` | Export music list (hierarchical `music-list` format) to XML |
| `-x2`, `--xml2 <name>` | Export music list (flat `tracks-list` format) to XML |
| `--html <name>` | Export music list to an HTML file |
| `--dbview <name>` | View a music list stored in a SQLite database |
| `--csvview <name>` | View a music list stored in a CSV file |
| `--jsonview <name>` | View a music list stored in a JSON file |
| `--xmlview <name>` | View a music list stored in an XML file |
| `--htmlview <name>` | View a music list stored in an HTML file |
| `-h`, `--help` | Show CLI help message |

### Examples

```bash
# Scan a directory and export to SQLite and JSON
python musiclist.py --path ./music -d catalog.db -j catalog.json

# View an existing SQLite catalog
python musiclist.py --dbview catalog.db
```

## Project Structure

```text
musiclist.py
musicmod/
├── __init__.py
├── createlist.py
└── viewlist.py
```

- `musiclist.py`: Entry point handling CLI arguments and dispatching actions.
- `musicmod/__init__.py`: Package definition for `musicmod`.
- `musicmod/createlist.py`: Directory scanning, in-memory loading (`dict_artists`), and export functions.
- `musicmod/viewlist.py`: Parsers and display functions for reading exported files.

## Output Formats

- **Plain Text**: Formatted text list grouped by artist and album.
- **SQLite Database**: Table `music (artist text, album text, track text)` with index `idx_music (artist, album)`.
- **CSV**: Rows formatted as `artist, album, track`.
- **JSON (`music-list` format)**:

```json
{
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
                { "title": "track_1_1_1.mp3" },
                { "title": "track_1_1_2.mp3" }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

- **JSON (`tracks-list` format)**:

```json
{
  "format": "tracks-list",
  "music": [
    {
      "artist": "author-1",
      "album": "album-1_1",
      "track": "track_1_1_1.mp3"
    },
    {
      "artist": "author-1",
      "album": "album-1_1",
      "track": "track_1_1_2.mp3"
    }
  ]
}
```

- **XML (`music-list` format)**:

```xml
<music format="music-list">
  <artist name="author-1">
    <album title="album-1_1">
      <track>track_1_1_1.mp3</track>
      <track>track_1_1_2.mp3</track>
    </album>
  </artist>
</music>
```

- **XML (`tracks-list` format)**:

```xml
<music format="tracks-list">
  <item>
    <artist>author-1</artist>
    <album>album-1_1</album>
    <track>track_1_1_1.mp3</track>
  </item>
  <item>
    <artist>author-1</artist>
    <album>album-1_1</album>
    <track>track_1_1_2.mp3</track>
  </item>
</music>
```

- **HTML**:

```html
<!doctype html>
<html>
  <head>
    <meta charset="UTF-8" />
    <title>MUSIC LIST</title>
  </head>
  <body>
    <h1>MUSIC LIST</h1>
    <h2>author-1</h2>
    <h3>album-1_1</h3>
    <ul>
      <li>track_1_1_1.mp3</li>
      <li>track_1_1_2.mp3</li>
    </ul>
  </body>
</html>
```

## How It Works

**Exporting:**
1. Scans the target directory for artist/album folders and supported audio files (`.mp3`, `.m4a`).
2. Loads the hierarchy into an in-memory dictionary (`dict_artists`).
3. Writes the catalog in the selected format.

**Viewing:**
1. Reads the specified file.
2. Parses the format (SQLite, CSV, JSON, XML, or HTML).
3. Prints the catalog entries to stdout.

## Testing

Unit tests are built with Python's `unittest` module under the `tests/` directory, covering directory scanning and format exporters (`test_createlist.py`), format readers/parsers (`test_viewlist.py`), and CLI argument handling (`test_musiclist_cli.py`).

Run all tests:

```bash
python -m unittest discover -s tests -v
```

### Code Coverage (`coverage`)

To measure test coverage and generate the XML report required by SonarQube, install `coverage` in the same Python environment where you run your tests:

```bash
python -m pip install coverage
```

Run the test suite with coverage tracking:

```bash
python -m coverage run -m unittest discover -s tests -v
```

Inspect the coverage summary directly in the terminal (including line numbers of uncovered code):

```bash
python -m coverage report -m
```

Export the coverage report in Cobertura XML format (`coverage.xml`) for SonarQube:

```bash
python -m coverage xml -o coverage.xml
```

*(If `coverage` is already on your `PATH`, you can run `coverage` instead of `python -m coverage`.)*

## Code Quality and Coverage (SonarQube)

The repository includes `sonar-project.properties` for static analysis with **SonarQube** and **SonarScanner CLI**.

Static analysis and test coverage are configured via `sonar-project.properties`, separating production sources (`musiclist.py`, `musicmod`) from unit tests (`tests/`).

### 1. Configuration (`sonar-project.properties`)

Ensure the properties match your local SonarQube instance and Python paths:

```properties
sonar.projectKey=music-list
sonar.projectName=music-list
sonar.projectVersion=1.0

sonar.sources=musiclist.py,musicmod
sonar.tests=tests
sonar.test.inclusions=tests/test_*.py

sonar.exclusions=**/__pycache__/**,**/*.pyc,**/venv/**,**/myenv/**,coverage.xml

sonar.sourceEncoding=UTF-8
sonar.python.version=3.11

sonar.python.coverage.reportPaths=coverage.xml
```

### 2. Run Analysis

You can use **SonarScanner CLI**:

1. Execute the unit tests and generate `coverage.xml` (see the [Code Coverage](#code-coverage-coverage) section above for installation details):
   ```bash
   python -m coverage run -m unittest discover -s tests -v
   python -m coverage report -m
   python -m coverage xml -o coverage.xml
   ```
   If you only want to run the tests without coverage:
   ```bash
   python -m unittest discover -s tests -v
   ```
  
2. Run **SonarScanner CLI** pointing to your SonarQube server (`http://localhost:9000` by default) with your generated project token:

   ```bash
   sonar-scanner -Dsonar.host.url=http://localhost:9000 -Dsonar.token=<YOUR_SONAR_TOKEN>
   ```

   On Windows:
   ```powershell
   sonar-scanner "-Dsonar.host.url=http://localhost:9000" "-Dsonar.token=<YOUR_SONAR_TOKEN>"
   ```

or you can use **pysonar CLI**:

1. Install the Scanner for Python projects

    ```bash
    pip install pysonar
    ```
2. Execute the Scanner

    Running a SonarQube analysis with the Scanner for Python projects is straightforward. You just need to run the following command in your project's folder.

      ```bash
      pysonar --sonar-host-url=http://localhost:9000 --sonar-token=<YOUR_SONAR_TOKEN> --sonar-project-key=music-list
      ```

### 3. View Analysis
View the analysis report at `http://localhost:9000`.

## License

This code is released under the MIT License. See the `LICENSE` file for details.