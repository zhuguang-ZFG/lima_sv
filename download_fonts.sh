#!/bin/bash
# KvEnjoy Font Downloader - Unix Shell Script
# Usage: ./download_fonts.sh [options]

# Default values
URL="http://www.kvenjoy.com/"
OUTPUT="fonts"
WORKERS=5
MODE="download"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --url)
            URL="$2"
            shift 2
            ;;
        --output)
            OUTPUT="$2"
            shift 2
            ;;
        --workers)
            WORKERS="$2"
            shift 2
            ;;
        --list-only)
            MODE="list"
            shift
            ;;
        --gui)
            MODE="gui"
            shift
            ;;
        --help)
            show_help
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

show_help() {
    echo "KvEnjoy Font Downloader - Unix Version"
    echo
    echo "Usage: $0 [options]"
    echo
    echo "Options:"
    echo "  --url URL         Website URL (default: http://www.kvenjoy.com/)"
    echo "  --output DIR      Output directory (default: fonts)"
    echo "  --workers NUM     Number of concurrent downloads (default: 5)"
    echo "  --list-only       Only list fonts, don't download"
    echo "  --gui             Start GUI version"
    echo "  --help            Show this help message"
    echo
    echo "Examples:"
    echo "  $0"
    echo "  $0 --output ~/Downloads/fonts --workers 10"
    echo "  $0 --list-only"
    echo "  $0 --gui"
}

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed or not in PATH${NC}"
    echo "Please install Python 3.6 or later"
    exit 1
fi

# Install requirements
echo -e "${GREEN}Installing required packages...${NC}"
python3 -m pip install -r requirements.txt

# Create output directory
mkdir -p "$OUTPUT"

# Run based on mode
case "$MODE" in
    "gui")
        echo -e "${GREEN}Starting GUI version...${NC}"
        python3 font_downloader_gui.py --url "$URL" --output "$OUTPUT" --workers $WORKERS
        ;;
    "list")
        echo -e "${GREEN}Listing available fonts...${NC}"
        python3 font_downloader.py --url "$URL" --output "$OUTPUT" --workers $WORKERS --list-only
        ;;
    "download")
        echo -e "${GREEN}Starting font download...${NC}"
        python3 font_downloader.py --url "$URL" --output "$OUTPUT" --workers $WORKERS
        ;;
    *)
        echo -e "${RED}Unknown mode: $MODE${NC}"
        exit 1
        ;;
esac