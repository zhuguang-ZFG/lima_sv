#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KvEnjoy Font Downloader
A tool to download font packages from kvenjoy.com

Author: Claude Code
Version: 1.0
"""

import os
import sys
import json
import time
import requests
import threading
from pathlib import Path
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

class FontDownloader:
    def __init__(self, base_url: str = "http://www.kvenjoy.com/", download_dir: str = "fonts"):
        self.base_url = base_url
        self.download_dir = Path(download_dir)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

        # Setup logging
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)

        # Create download directory
        self.download_dir.mkdir(exist_ok=True)

        # Font categories
        self.font_categories = {
            'chinese': [],
            'english': [],
            'mixed': []
        }

    def discover_font_links(self) -> List[Dict]:
        """Discover available font download links from the website"""
        font_links = []

        try:
            # Get main page content
            response = self.session.get(self.base_url)
            response.raise_for_status()

            # Look for font-related content and links
            content = response.text

            # Search for common font file extensions and download patterns
            import re
            font_patterns = [
                r'href=["\']([^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']',
                r'src=["\']([^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']',
                r'["\'](/fonts/[^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']',
                r'["\'](/download/[^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']',
                r'["\']([^"\']*font[^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']',
                r'["\']([^"\']*[字][体][^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']',
                r'["\']([^"\']*download[^"\']*\.(?:ttf|otf|woff|woff2|eot|zip|rar))["\']'
            ]

            for pattern in font_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if not match.startswith(('http://', 'https://')):
                        full_url = urljoin(self.base_url, match)
                    else:
                        full_url = match

                    # Only add if it looks like a real font file
                    if self._is_valid_font_url(full_url):
                        font_links.append({
                            'url': full_url,
                            'source': 'main_page',
                            'type': self._categorize_font_url(full_url)
                        })

            # Try to find additional pages that might contain fonts
            additional_pages = self._find_additional_pages(content)

            for page_url in additional_pages:
                try:
                    page_response = self.session.get(page_url, timeout=10)
                    if page_response.status_code == 200:
                        page_content = page_response.text

                        for pattern in font_patterns:
                            matches = re.findall(pattern, page_content, re.IGNORECASE)
                            for match in matches:
                                if not match.startswith(('http://', 'https://')):
                                    full_url = urljoin(page_url, match)
                                else:
                                    full_url = match

                                if self._is_valid_font_url(full_url) and full_url not in [f['url'] for f in font_links]:
                                    font_links.append({
                                        'url': full_url,
                                        'source': 'additional_page',
                                        'type': self._categorize_font_url(full_url)
                                    })
                except requests.RequestException:
                    continue

            # Remove duplicates
            unique_links = []
            seen_urls = set()
            for link in font_links:
                if link['url'] not in seen_urls:
                    unique_links.append(link)
                    seen_urls.add(link['url'])

            self.logger.info(f"Discovered {len(unique_links)} potential font links")
            return unique_links

        except Exception as e:
            self.logger.error(f"Error discovering font links: {e}")
            return []

    def _is_valid_font_url(self, url: str) -> bool:
        """Check if URL appears to be a valid font file"""
        url_lower = url.lower()

        # Must end with a font extension
        font_extensions = ['.ttf', '.otf', '.woff', '.woff2', '.eot', '.zip', '.rar']
        if not any(url_lower.endswith(ext) for ext in font_extensions):
            return False

        # Filter out common non-font URLs
        invalid_patterns = [
            'googleapis.com',
            'gstatic.com',
            'jquery',
            'bootstrap',
            'font-awesome',
            'fontawesome',
            'css',
            'js',
            'javascript',
            'analytics',
            'tracking'
        ]

        for pattern in invalid_patterns:
            if pattern in url_lower:
                return False

        return True

    def _find_additional_pages(self, content: str) -> List[str]:
        """Find additional pages that might contain font links"""
        import re
        pages = []

        # Look for links to other pages on the site
        page_patterns = [
            r'href=["\'](/[^"\']*\.html?)["\']',
            r'href=["\'](/[^"\']*\.php)["\']',
            r'href=["\'](/[^"\']*font[^"\']*)["\']',
            r'href=["\'](/[^"\']*[字][体][^"\']*)["\']',
            r'href=["\'](/[^"\']*download[^"\']*)["\']'
        ]

        for pattern in page_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                full_url = urljoin(self.base_url, match)
                if full_url not in pages and full_url != self.base_url:
                    pages.append(full_url)

        return pages[:10]  # Limit to first 10 additional pages
        """Categorize font URL as Chinese, English, or mixed"""
        url_lower = url.lower()

        # Chinese indicators
        chinese_indicators = ['chinese', 'ch', 'cn', '中文', '汉字', '字体']
        # English indicators
        english_indicators = ['english', 'en', 'latin', 'western', '英文字体']

        has_chinese = any(indicator in url_lower for indicator in chinese_indicators)
        has_english = any(indicator in url_lower for indicator in english_indicators)

        if has_chinese and has_english:
            return 'mixed'
        elif has_chinese:
            return 'chinese'
        elif has_english:
            return 'english'
        else:
            return 'unknown'

    def download_font(self, font_info: Dict, max_retries: int = 3) -> bool:
        """Download a single font file"""
        url = font_info['url']

        for attempt in range(max_retries):
            try:
                self.logger.info(f"Downloading: {url}")

                response = self.session.get(url, stream=True, timeout=30)
                response.raise_for_status()

                # Determine filename
                filename = self._get_filename_from_url(url)
                if not filename:
                    filename = f"font_{int(time.time())}_{hash(url) % 1000}"

                # Add appropriate extension if missing
                if not any(filename.lower().endswith(ext) for ext in ['.ttf', '.otf', '.woff', '.woff2', '.eot', '.zip', '.rar']):
                    content_type = response.headers.get('content-type', '')
                    if 'font' in content_type or 'application/octet-stream' in content_type:
                        filename += '.ttf'  # Default to TTF
                    elif 'zip' in content_type or 'compressed' in content_type:
                        filename += '.zip'

                # Create category subdirectory
                category_dir = self.download_dir / font_info['type']
                category_dir.mkdir(exist_ok=True)

                filepath = category_dir / filename

                # Download file
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0

                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)

                            # Progress reporting
                            if total_size > 0:
                                progress = (downloaded / total_size) * 100
                                if downloaded % (1024 * 1024) == 0:  # Report every MB
                                    self.logger.info(f"Progress: {progress:.1f}% ({downloaded // 1024}KB / {total_size // 1024}KB)")

                self.logger.info(f"Successfully downloaded: {filepath}")
                return True

            except Exception as e:
                self.logger.error(f"Download attempt {attempt + 1} failed for {url}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    self.logger.error(f"Failed to download {url} after {max_retries} attempts")
                    return False

    def _get_filename_from_url(self, url: str) -> Optional[str]:
        """Extract filename from URL"""
        parsed = urlparse(url)
        path = parsed.path
        filename = os.path.basename(path)
        return filename if filename else None

    def download_all_fonts(self, max_workers: int = 5) -> Dict[str, int]:
        """Download all discovered fonts using multiple threads"""
        font_links = self.discover_font_links()

        if not font_links:
            self.logger.warning("No font links discovered")
            return {'total': 0, 'successful': 0, 'failed': 0}

        results = {'total': len(font_links), 'successful': 0, 'failed': 0}

        self.logger.info(f"Starting download of {len(font_links)} fonts with {max_workers} workers")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_font = {executor.submit(self.download_font, font_info): font_info for font_info in font_links}

            for future in as_completed(future_to_font):
                font_info = future_to_font[future]
                try:
                    success = future.result()
                    if success:
                        results['successful'] += 1
                    else:
                        results['failed'] += 1
                except Exception as e:
                    self.logger.error(f"Unexpected error downloading {font_info['url']}: {e}")
                    results['failed'] += 1

        self.logger.info(f"Download completed: {results['successful']} successful, {results['failed']} failed")
        return results

    def create_manifest(self, font_links: List[Dict]):
        """Create a manifest file with information about downloaded fonts"""
        manifest = {
            'download_date': time.strftime('%Y-%m-%d %H:%M:%S'),
            'base_url': self.base_url,
            'total_fonts': len(font_links),
            'categories': {},
            'fonts': []
        }

        # Count by category
        for font_info in font_links:
            category = font_info['type']
            if category not in manifest['categories']:
                manifest['categories'][category] = 0
            manifest['categories'][category] += 1

            manifest['fonts'].append({
                'url': font_info['url'],
                'category': category,
                'source': font_info['source'],
                'filename': self._get_filename_from_url(font_info['url']) or 'unknown'
            })

        manifest_path = self.download_dir / 'font_manifest.json'
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

        self.logger.info(f"Manifest created: {manifest_path}")

def main():
    import argparse

    parser = argparse.ArgumentParser(description='Download fonts from kvenjoy.com')
    parser.add_argument('--url', default='http://www.kvenjoy.com/', help='Base URL to download fonts from')
    parser.add_argument('--output', default='fonts', help='Output directory for downloaded fonts')
    parser.add_argument('--workers', type=int, default=5, help='Number of concurrent download workers')
    parser.add_argument('--list-only', action='store_true', help='Only list available fonts, don\'t download')

    args = parser.parse_args()

    downloader = FontDownloader(args.url, args.output)

    print("KvEnjoy Font Downloader")
    print("=" * 50)
    print(f"Target URL: {args.url}")
    print(f"Output directory: {args.output}")
    print(f"Workers: {args.workers}")
    print()

    # Discover fonts
    font_links = downloader.discover_font_links()

    if not font_links:
        print("No fonts found to download.")
        return

    print(f"Found {len(font_links)} font files:")

    # Group by category
    categories = {}
    for font in font_links:
        category = font['type']
        if category not in categories:
            categories[category] = []
        categories[category].append(font)

    for category, fonts in categories.items():
        print(f"\n{category.upper()} fonts ({len(fonts)}):")
        for font in fonts:
            url_display = font['url'][:80] + "..." if len(font['url']) > 80 else font['url']
            try:
                print(f"  - {url_display}")
            except UnicodeEncodeError:
                print(f"  - [URL with special characters] {font['url'][:50].encode('ascii', 'ignore').decode()}...")

    if args.list_only:
        print("\nList-only mode: No downloads performed.")
        return

    # Confirm before downloading
    print(f"\nReady to download {len(font_links)} fonts to '{args.output}'.")
    response = input("Continue? (y/N): ")

    if response.lower() != 'y':
        print("Download cancelled.")
        return

    # Start download
    print("\nStarting download...")
    results = downloader.download_all_fonts(args.workers)

    # Create manifest
    downloader.create_manifest(font_links)

    print("\nDownload Summary:")
    print(f"Total: {results['total']}")
    print(f"Successful: {results['successful']}")
    print(f"Failed: {results['failed']}")

    if results['successful'] > 0:
        print(f"\nFonts saved to: {Path(args.output).resolve()}")
        print("Manifest file: font_manifest.json")

if __name__ == '__main__':
    main()