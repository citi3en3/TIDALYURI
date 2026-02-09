#!/usr/bin/env python3
"""
Tidal Album Downloader GUI - Multiple Album Queue Support
Uses proven PowerShell script (not broken tiddl)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
from pathlib import Path
from queue import Queue

OUTPUT_DIR = r"B:\4. MUSIC\NEW DOWNLOADS\Albums"
PS_SCRIPT = r"F:\GITHUB\Tools\TIDALDOWNLOAD\tidal-convert.ps1"


class TidalDownloadGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tidal Album Downloader")
        self.root.geometry("800x750")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(True, True)
        
        self.processing = False
        self.process = None
        self.download_queue = Queue()
        self.queue_running = False
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the GUI"""
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=15, pady=15)
        
        ttk.Label(header_frame, text="🎵 Tidal Album Downloader", 
                  font=("Segoe UI", 16, "bold")).pack(anchor=tk.W)
        ttk.Label(header_frame, text="Download multiple albums and convert to MP3 320k", 
                  font=("Segoe UI", 9), foreground="gray").pack(anchor=tk.W)
        
        # URL Input
        url_frame = ttk.LabelFrame(self.root, text="Album URL", padding=10)
        url_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.url_entry = ttk.Entry(url_frame, font=("Segoe UI", 10))
        self.url_entry.pack(fill=tk.X, pady=(0, 5))
        # Start with an empty URL field (no pre-populated text)
        
        ttk.Label(url_frame, text="Paste Tidal album URL and click 'Add to Queue' to add multiple albums", 
                  font=("Segoe UI", 9), foreground="blue").pack(anchor=tk.W)
        
        link_label = tk.Label(url_frame, text="🔑 Need login token? Open Tidal", 
                              font=("Segoe UI", 9), fg="blue", cursor="hand2")
        link_label.pack(anchor=tk.W, pady=(5, 0))
        link_label.bind("<Button-1>", lambda e: self._open_tidal_link())
        
        # Buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.add_btn = ttk.Button(btn_frame, text="➕ Add to Queue", 
                                  command=self._add_to_queue)
        self.add_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.download_btn = ttk.Button(btn_frame, text="⬇ Download & Convert", 
                                       command=self._start_queue_download)
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        self.flac_btn = ttk.Button(btn_frame, text="⬇ FLAC Only", 
                                   command=self._start_queue_flac)
        self.flac_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(btn_frame, text="⏹ Stop", 
                                   command=self._stop, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        self.open_btn = ttk.Button(btn_frame, text="📁 Open Folder", 
                                   command=self._open_folder)
        self.open_btn.pack(side=tk.LEFT, padx=5)
        
        # Queue Display
        queue_frame = ttk.LabelFrame(self.root, text="Download Queue", padding=10)
        queue_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.queue_label = ttk.Label(queue_frame, text="Queue is empty", 
                                     font=("Segoe UI", 9), foreground="gray")
        self.queue_label.pack(anchor=tk.W)
        
        self.queue_listbox = tk.Listbox(queue_frame, height=5, font=("Segoe UI", 9))
        self.queue_listbox.pack(fill=tk.X, pady=(5, 0))
        
        # Progress
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        # Status
        status_frame = ttk.LabelFrame(self.root, text="Status", padding=10)
        status_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.status_label = ttk.Label(status_frame, text="Ready", 
                                      font=("Segoe UI", 10), foreground="green")
        self.status_label.pack(anchor=tk.W)
        
        # Output
        log_frame = ttk.LabelFrame(self.root, text="Output Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        self.log = scrolledtext.ScrolledText(log_frame, height=15, 
                                             font=("Courier New", 9),
                                             bg="#1e1e1e", fg="#d4d4d4")
        self.log.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags
        self.log.tag_config("info", foreground="#4ec94e")
        self.log.tag_config("error", foreground="#f44747")
        self.log.tag_config("warn", foreground="#ffd480")
        self.log.tag_config("success", foreground="#44ff44")
        
        self._add_log("Ready to download albums", "success")
        self._add_log("1. Paste album URL above", "info")
        self._add_log("2. Click 'Add to Queue' (repeat for multiple albums)", "info")
        self._add_log("3. Click 'Download & Convert' to start processing queue\n", "info")
    
    def _add_log(self, msg, tag="info"):
        """Add message to log"""
        self.log.insert(tk.END, msg + "\n", tag)
        self.log.see(tk.END)
        self.root.update_idletasks()
    
    def _add_to_queue(self):
        """Add album URL to download queue"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showerror("Error", "Please paste a Tidal album URL")
            return
        
        if "tidal.com/album" not in url:
            messagebox.showerror("Error", "Invalid URL. Must be from tidal.com/album/")
            return
        
        # Check for duplicates
        if url in [self.queue_listbox.get(i) for i in range(self.queue_listbox.size())]:
            messagebox.showwarning("Duplicate", "This album is already in the queue")
            return
        
        self.queue_listbox.insert(tk.END, url)
        self.url_entry.delete(0, tk.END)
        # Leave the field empty after adding to queue
        self._update_queue_label()
        self._add_log(f"✓ Added to queue: {url}", "success")
    
    def _update_queue_label(self):
        """Update queue label with count"""
        count = self.queue_listbox.size()
        if count == 0:
            self.queue_label.config(text="Queue is empty", foreground="gray")
        else:
            self.queue_label.config(text=f"Queue: {count} album{'s' if count != 1 else ''} pending", 
                                   foreground="blue")
    
    def _start_queue_download(self):
        """Start downloading queue with MP3 conversion"""
        if self.queue_listbox.size() == 0:
            messagebox.showerror("Error", "Queue is empty. Add albums first.")
            return
        
        self._start_queue_processing(convert=True)
    
    def _start_queue_flac(self):
        """Start downloading queue as FLAC only"""
        if self.queue_listbox.size() == 0:
            messagebox.showerror("Error", "Queue is empty. Add albums first.")
            return
        
        self._start_queue_processing(convert=False)
    
    def _start_queue_processing(self, convert=True):
        """Start processing the queue"""
        # Populate queue
        for i in range(self.queue_listbox.size()):
            url = self.queue_listbox.get(i)
            self.download_queue.put((url, convert))
        
        self.queue_running = True
        self.processing = True
        self.add_btn.config(state=tk.DISABLED)
        self.download_btn.config(state=tk.DISABLED)
        self.flac_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.progress.start()
        self.log.delete("1.0", tk.END)
        self.status_label.config(text="Processing queue...", foreground="orange")
        
        thread = threading.Thread(target=self._process_queue, daemon=True)
        thread.start()
    
    def _process_queue(self):
        """Process all items in the download queue"""
        completed = 0
        failed = 0
        total = self.download_queue.qsize()
        
        self._add_log(f"📋 Starting queue processing: {total} album(s)\n", "info")
        
        while not self.download_queue.empty() and self.queue_running:
            url, convert = self.download_queue.get()
            completed += 1
            
            self._add_log(f"\n═══════════════════════════════════", "info")
            self._add_log(f"Album {completed}/{total}", "info")
            self._add_log(f"═══════════════════════════════════\n", "info")
            
            try:
                self._download_single_album(url, convert)
                self.status_label.config(text=f"Processing {completed}/{total}", foreground="orange")
            except Exception as e:
                failed += 1
                self._add_log(f"✗ Album {completed} failed: {str(e)}", "error")
        
        # Summary
        self._add_log(f"\n\n{'═'*50}", "info")
        self._add_log(f"QUEUE PROCESSING COMPLETE", "success")
        self._add_log(f"{'═'*50}", "info")
        self._add_log(f"✓ Completed: {completed - failed}/{total}", "success")
        if failed > 0:
            self._add_log(f"✗ Failed: {failed}", "error")
        self._add_log(f"Location: {OUTPUT_DIR}\n", "info")
        
        if self.queue_running:
            self.status_label.config(text="✓ Queue Complete!", foreground="green")
            self.queue_listbox.delete(0, tk.END)
            self._update_queue_label()
        
        self._stop_queue()
    
    def _download_single_album(self, url, convert=True):
        """Download a single album"""
        self._add_log(f"🎵 Downloading: {url}", "info")
        if convert:
            self._add_log("Converting to MP3 320k\n", "info")
        else:
            self._add_log("Keeping as FLAC\n", "info")
        
        # Build PowerShell command
        cmd = [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy", "Bypass",
            "-File", PS_SCRIPT,
            "-AlbumUrl", url
        ]
        
        if not convert:
            cmd.extend(["-ConvertToMp3", "$false"])
        
        # Run PowerShell script
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace',
            bufsize=1,
            creationflags=0x08000000
        )
        
        # Stream output
        while True:
            if not self.queue_running:
                process.terminate()
                self._add_log("⏹ Stopped by user", "warn")
                break
            
            line = process.stdout.readline()
            if not line:
                if process.poll() is not None:
                    break
                continue
            
            line = line.rstrip()
            if line:
                if "error" in line.lower() or "failed" in line.lower():
                    self._add_log(line, "error")
                elif "✓" in line or "complete" in line.lower():
                    self._add_log(line, "success")
                elif "warning" in line.lower() or "⚠" in line:
                    self._add_log(line, "warn")
                else:
                    self._add_log(line, "info")
        
        stderr_output = process.stderr.read().strip()
        if stderr_output:
            self._add_log("⚠ " + stderr_output, "warn")
        
        process.wait()
    
    def _stop(self):
        """Stop the process"""
        self.processing = False
        self.queue_running = False
        
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=3)
            except:
                try:
                    self.process.kill()
                except:
                    pass
        
        self.progress.stop()
        self.add_btn.config(state=tk.NORMAL)
        self.download_btn.config(state=tk.NORMAL)
        self.flac_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
    
    def _stop_queue(self):
        """Stop queue processing and reset UI"""
        self.queue_running = False
        self.processing = False
        self.progress.stop()
        self.add_btn.config(state=tk.NORMAL)
        self.download_btn.config(state=tk.NORMAL)
        self.flac_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
    
    def _open_tidal_link(self):
        """Open Tidal login page"""
        import webbrowser
        webbrowser.open("https://tidal.com/login")
    
    def _open_folder(self):
        """Open music folder"""
        import os
        if Path(OUTPUT_DIR).exists():
            os.startfile(OUTPUT_DIR)
        else:
            messagebox.showerror("Error", f"Folder not found: {OUTPUT_DIR}")


if __name__ == "__main__":
    root = tk.Tk()
    app = TidalDownloadGUI(root)
    root.mainloop()
