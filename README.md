# KvEnjoy Font Downloader

A Python-based tool to download font packages from kvenjoy.com (奎享科技). This software supports downloading both Chinese and English fonts with concurrent downloads and progress tracking.

## Features

- 🔍 **Automatic Discovery**: Automatically discovers available font files on the website
- 📁 **Categorized Downloads**: Organizes fonts by category (Chinese, English, Mixed)
- 🚀 **Concurrent Downloads**: Downloads multiple fonts simultaneously for faster performance
- 📊 **Progress Tracking**: Real-time progress reporting during downloads
- 🖥️ **GUI Interface**: User-friendly graphical interface (optional)
- 📋 **Manifest Generation**: Creates a JSON manifest of downloaded fonts
- 🔄 **Resume Support**: Automatic retry on failed downloads
- 📱 **Cross-Platform**: Works on Windows, macOS, and Linux

## Installation

### Prerequisites

- Python 3.6 or later
- pip package manager

### Setup

1. Clone or download this repository
2. Install the required packages:

```bash
pip install -r requirements.txt
```

## Usage

### Command Line Interface

#### Basic Usage

```bash
# Download all fonts with default settings
python font_downloader.py

# Specify custom URL and output directory
python font_downloader.py --url http://www.kvenjoy.com/ --output my_fonts

# Use more concurrent workers for faster downloads
python font_downloader.py --workers 10

# Only list available fonts without downloading
python font_downloader.py --list-only
```

#### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--url URL` | Website URL to download fonts from | http://www.kvenjoy.com/ |
| `--output DIR` | Output directory for downloaded fonts | fonts |
| `--workers NUM` | Number of concurrent download workers | 5 |
| `--list-only` | Only list available fonts, don't download | false |

### Graphical User Interface

```bash
# Start the GUI version
python font_downloader_gui.py

# Or use the batch/shell script
./download_fonts.sh --gui  # Unix/Linux/macOS
download_fonts.bat --gui  # Windows
```

### Batch/Shell Scripts

For convenience, batch files are provided:

#### Windows
```batch
# Run with default settings
download_fonts.bat

# Custom output directory and workers
download_fonts.bat --output "C:\MyFonts" --workers 10

# List only, don't download
download_fonts.bat --list-only

# Start GUI version
download_fonts.bat --gui
```

#### Unix/Linux/macOS
```bash
# Make script executable
chmod +x download_fonts.sh

# Run with default settings
./download_fonts.sh

# Custom settings
./download_fonts.sh --output ~/Downloads/fonts --workers 10

# List only
./download_fonts.sh --list-only

# GUI version
./download_fonts.sh --gui
```

## Output Structure

The downloaded fonts are organized in the following structure:

```
fonts/
├── chinese/          # Chinese fonts
├── english/          # English/Latin fonts
├── mixed/            # Mixed language fonts
├── unknown/          # Uncategorized fonts
└── font_manifest.json # Download manifest with metadata
```

### Manifest File

The `font_manifest.json` file contains:
- Download timestamp
- Source URL
- Font categorization
- File metadata
- Download statistics

## How It Works

1. **Discovery Phase**: The tool scans the website for font-related links using multiple patterns
2. **Categorization**: Fonts are categorized based on URL patterns and naming conventions
3. **Concurrent Download**: Multiple fonts are downloaded simultaneously using thread pools
4. **Progress Tracking**: Real-time progress updates during downloads
5. **Error Handling**: Automatic retry on failed downloads with exponential backoff
6. **Organization**: Fonts are saved in categorized directories

## Supported Font Formats

- TrueType Fonts (.ttf)
- OpenType Fonts (.otf)
- Web Open Font Format (.woff, .woff2)
- Embedded OpenType (.eot)
- Font archives (.zip, .rar)

## Troubleshooting

### Common Issues

1. **No fonts found**: The website structure may have changed. Try updating the discovery patterns.
2. **Download failures**: Check your internet connection and try reducing the number of workers.
3. **Permission errors**: Ensure you have write permissions to the output directory.

### Debug Mode

For debugging, you can enable verbose logging:

```bash
# Set logging level to DEBUG
export LOGLEVEL=DEBUG
python font_downloader.py
```

## Legal and Ethical Considerations

⚠️ **Important**: Before downloading fonts:

- Check the website's Terms of Service
- Respect copyright and licensing restrictions
- Only download fonts you have permission to use
- Consider supporting font creators by purchasing licenses when required

## Contributing

Contributions are welcome! Please feel free to:

1. Report bugs or issues
2. Suggest improvements
3. Submit pull requests
4. Add support for additional font sources

## License

This tool is provided for educational and research purposes. Use responsibly and respect intellectual property rights.

## Support

If you encounter issues or have questions:

1. Check the troubleshooting section
2. Review the source code for understanding
3. Test with the `--list-only` option first
4. Try reducing the number of concurrent workers

---

**Note**: This tool is designed to work with publicly accessible font resources. Always ensure you have the right to download and use any fonts you acquire.