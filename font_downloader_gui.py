#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KvEnjoy Font Downloader - GUI Version
A graphical interface for downloading fonts from kvenjoy.com
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import threading
import sys
import os
from pathlib import Path

# Import our main downloader
from font_downloader import FontDownloader

class FontDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("KvEnjoy Font Downloader")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.downloader = None
        self.download_thread = None
        self.is_downloading = False

        self.setup_ui()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # URL input
        ttk.Label(main_frame, text="Website URL:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.url_var = tk.StringVar(value="http://www.kvenjoy.com/")
        url_entry = ttk.Entry(main_frame, textvariable=self.url_var, width=50)
        url_entry.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        # Output directory
        ttk.Label(main_frame, text="Output Directory:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_var = tk.StringVar(value="fonts")
        output_entry = ttk.Entry(main_frame, textvariable=self.output_var, width=50)
        output_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        browse_btn = ttk.Button(main_frame, text="Browse...", command=self.browse_output)
        browse_btn.grid(row=1, column=2, sticky=tk.W, padx=(5, 0), pady=5)

        # Workers
        ttk.Label(main_frame, text="Concurrent Downloads:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.workers_var = tk.IntVar(value=5)
        workers_spinbox = ttk.Spinbox(main_frame, from_=1, to=20, textvariable=self.workers_var, width=10)
        workers_spinbox.grid(row=2, column=1, sticky=tk.W, pady=5)

        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)

        self.discover_btn = ttk.Button(button_frame, text="Discover Fonts", command=self.discover_fonts)
        self.discover_btn.pack(side=tk.LEFT, padx=5)

        self.download_btn = ttk.Button(button_frame, text="Download All", command=self.start_download, state=tk.DISABLED)
        self.download_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(button_frame, text="Stop", command=self.stop_download, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # Progress
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="5")
        progress_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        progress_frame.columnconfigure(0, weight=1)
        progress_frame.rowconfigure(1, weight=1)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, mode='determinate')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)

        # Log area
        self.log_area = scrolledtext.ScrolledText(progress_frame, height=15, wrap=tk.WORD)
        self.log_area.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)

        # Font list
        list_frame = ttk.LabelFrame(main_frame, text="Discovered Fonts", padding="5")
        list_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        list_frame.columnconfigure(0, weight=1)

        columns = ('category', 'url', 'filename')
        self.font_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=8)

        self.font_tree.heading('category', text='Category')
        self.font_tree.heading('url', text='URL')
        self.font_tree.heading('filename', text='Filename')

        self.font_tree.column('category', width=100)
        self.font_tree.column('url', width=400)
        self.font_tree.column('filename', width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.font_tree.yview)
        self.font_tree.configure(yscrollcommand=scrollbar.set)

        self.font_tree.grid(row=0, column=0, sticky=(tk.W, tk.E))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        self.font_links = []

    def browse_output(self):
        directory = filedialog.askdirectory(title="Select Output Directory")
        if directory:
            self.output_var.set(directory)

    def log_message(self, message):
        """Add message to log area"""
        self.log_area.insert(tk.END, f"{message}\n")
        self.log_area.see(tk.END)
        self.root.update_idletasks()

    def update_status(self, status):
        """Update status bar"""
        self.status_var.set(status)
        self.root.update_idletasks()

    def discover_fonts(self):
        """Start font discovery in background thread"""
        if self.is_downloading:
            return

        url = self.url_var.get().strip()
        output_dir = self.output_var.get().strip()

        if not url:
            messagebox.showerror("Error", "Please enter a valid URL")
            return

        # Clear previous results
        for item in self.font_tree.get_children():
            self.font_tree.delete(item)
        self.font_links = []

        self.discover_btn.config(state=tk.DISABLED)
        self.download_btn.config(state=tk.DISABLED)
        self.update_status("Discovering fonts...")

        def discover_thread():
            try:
                self.downloader = FontDownloader(url, output_dir)
                self.downloader.logger.info = self.log_message

                font_links = self.downloader.discover_font_links()

                self.root.after(0, self.update_font_list, font_links)

            except Exception as e:
                self.root.after(0, self.handle_error, f"Discovery failed: {e}")
            finally:
                self.root.after(0, self.reset_discover_button)

        threading.Thread(target=discover_thread, daemon=True).start()

    def update_font_list(self, font_links):
        """Update the font list display"""
        self.font_links = font_links

        for font_info in font_links:
            filename = self.downloader._get_filename_from_url(font_info['url']) or 'unknown'
            self.font_tree.insert('', tk.END, values=(
                font_info['type'],
                font_info['url'],
                filename
            ))

        self.update_status(f"Found {len(font_links)} fonts")
        self.download_btn.config(state=tk.NORMAL if font_links else tk.DISABLED)

    def handle_error(self, error_message):
        """Handle errors in GUI thread"""
        messagebox.showerror("Error", error_message)
        self.update_status("Error occurred")

    def reset_discover_button(self):
        """Reset discover button state"""
        self.discover_btn.config(state=tk.NORMAL)

    def start_download(self):
        """Start downloading fonts"""
        if not self.font_links:
            messagebox.showwarning("Warning", "No fonts to download")
            return

        if self.is_downloading:
            return

        self.is_downloading = True
        self.download_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.discover_btn.config(state=tk.DISABLED)

        max_workers = self.workers_var.get()

        def download_thread():
            try:
                self.update_status("Starting download...")
                results = self.downloader.download_all_fonts(max_workers)

                self.root.after(0, self.download_complete, results)

            except Exception as e:
                self.root.after(0, self.handle_error, f"Download failed: {e}")
            finally:
                self.is_downloading = False
                self.root.after(0, self.reset_download_buttons)

        self.download_thread = threading.Thread(target=download_thread, daemon=True)
        self.download_thread.start()

    def stop_download(self):
        """Stop the download process"""
        if self.is_downloading:
            self.is_downloading = False
            self.update_status("Download stopped by user")
            self.reset_download_buttons()

    def reset_download_buttons(self):
        """Reset download button states"""
        self.download_btn.config(state=tk.NORMAL if self.font_links else tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)
        self.discover_btn.config(state=tk.NORMAL)

    def download_complete(self, results):
        """Handle download completion"""
        self.update_status(f"Download complete: {results['successful']}/{results['total']} successful")

        if results['successful'] > 0:
            messagebox.showinfo("Success",
                f"Successfully downloaded {results['successful']} fonts\n"
                f"Saved to: {Path(self.output_var.get()).resolve()}")
        else:
            messagebox.showwarning("Warning", "No fonts were downloaded successfully")


def main():
    root = tk.Tk()
    app = FontDownloaderGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()