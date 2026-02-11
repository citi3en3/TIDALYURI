#!/usr/bin/env python3
"""
Tidal Album Downloader GUI - Multiple Album Queue Support
Uses proven PowerShell script (not broken tiddl)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
import sys
import os
import webbrowser
from pathlib import Path
from queue import Queue

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

OUTPUT_DIR = r"B:\4. MUSIC\NEW DOWNLOADS\Albums"
PS_SCRIPT = r"F:\GITHUB\Tools\TIDALDOWNLOAD\tidal-convert.ps1"


class TidalDownloadGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tidal Album Downloader")
        self.root.geometry("800x750")
        
        # Modern Dark Theme Colors
        self.colors = {
            "bg": "#121212",        # Very dark gray (almost black)
            "fg": "#e0e0e0",        # Off-white text
            "card": "#1e1e1e",      # Slightly lighter for panels
            "accent": "#00ffff",    # Cyan accent
            "accent_dim": "#00cccc",
            "success": "#00e676",
            "warning": "#ffd740",
            "error": "#ff5252",
            "button": "#333333",
            "button_hover": "#444444"
        }
        
        self.root.configure(bg=self.colors["bg"])
        try:
            self.root.iconbitmap(resource_path(os.path.join('resources', 'icon.ico')))
        except Exception:
            pass # Icon not found or issue setting it
        self.root.resizable(True, True)
        
        self._setup_style()
        
        self.processing = False
        self.process = None
        self.download_queue = Queue()
        self.queue_running = False
        
        self._build_ui()
    
    def _setup_style(self):
        """Configure modern dark theme styles"""
        style = ttk.Style()
        style.theme_use('clam')  # 'clam' works well for custom coloring
        
        # General configurations
        style.configure(".", 
            background=self.colors["bg"], 
            foreground=self.colors["fg"], 
            font=("Segoe UI", 10),
            borderwidth=0
        )
        
        # Frames and LabelFrames
        style.configure("TFrame", background=self.colors["bg"])
        style.configure("Card.TFrame", background=self.colors["card"])
        style.configure("Card.TLabel", background=self.colors["card"])
        
        style.configure("TLabelframe", 
            background=self.colors["card"], 
            foreground=self.colors["accent"],
            bordercolor=self.colors["card"],
            borderwidth=1,
            darkcolor=self.colors["card"],
            lightcolor=self.colors["card"]
        )
        style.configure("TLabelframe.Label", 
            background=self.colors["card"], 
            foreground=self.colors["accent"],
            font=("Segoe UI", 11, "bold")
        )
        
        # Buttons (Modern Flat)
        style.configure("TButton",
            background=self.colors["button"],
            foreground=self.colors["accent"],
            borderwidth=0,
            focuscolor="none",
            padding=(15, 8),
            font=("Segoe UI", 10, "bold")
        )
        style.map("TButton",
            background=[("active", self.colors["button_hover"]), ("disabled", "#222222")],
            foreground=[("active", "#ffffff"), ("disabled", "#555555")]
        )
        
        # Accent Button Style
        style.configure("Accent.TButton",
            background=self.colors["accent_dim"],
            foreground="#000000"
        )
        style.map("Accent.TButton",
            background=[("active", self.colors["accent"])],
            foreground=[("active", "#000000")]
        )

        # Entry
        style.configure("TEntry",
            fieldbackground="#2d2d2d",
            foreground="#ffffff",
            padding=8,
            borderwidth=0,
            insertcolor="white" # Cursor color
        )
        
        # Progressbar
        style.configure("Horizontal.TProgressbar",
            background=self.colors["accent"],
            troughcolor="#333333",
            borderwidth=0
        )
        
        # Labels
        style.configure("Header.TLabel",
            font=("Segoe UI", 22, "bold"),
            foreground="#ffffff",
            background=self.colors["bg"]
        )
        style.configure("Subheader.TLabel",
            font=("Segoe UI", 10),
            foreground="#aaaaaa",
            background=self.colors["bg"]
        )
        style.configure("Status.TLabel",
            font=("Consolas", 10),
            background=self.colors["bg"]
        )

    def _build_ui(self):
        """Build the GUI"""
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        icon_lbl = ttk.Label(header_frame, text="🎵", font=("Segoe UI Emoji", 24), background=self.colors["bg"], foreground=self.colors["accent"])
        icon_lbl.pack(side=tk.LEFT, padx=(0, 10))
        
        title_frame = ttk.Frame(header_frame)
        title_frame.pack(side=tk.LEFT, fill=tk.BOTH)
        
        ttk.Label(title_frame, text="Tidal Downloader", style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(title_frame, text="Bulk Album Downloader & Converter", style="Subheader.TLabel").pack(anchor=tk.W)
        
        # Content Container (for spacing)
        content = ttk.Frame(self.root)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # URL Input Section
        url_frame = ttk.LabelFrame(content, text=" Add Albums ", padding=15)
        url_frame.pack(fill=tk.X, pady=(0, 15))
        
        input_row = ttk.Frame(url_frame, style="Card.TFrame")
        input_row.pack(fill=tk.X)
        
        self.url_entry = ttk.Entry(input_row, font=("Consolas", 11))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        self.add_btn = ttk.Button(input_row, text="Generate Queue", style="Accent.TButton", 
                                  command=self._add_to_queue)
        self.add_btn.pack(side=tk.RIGHT)
        
        # Helper text below input
        help_frame = ttk.Frame(url_frame, style="Card.TFrame")
        help_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(help_frame, text="Paste 'tidal.com/album/...' link", 
                  font=("Segoe UI", 9), foreground="#666666", style="Card.TLabel").pack(side=tk.LEFT)
        
        link_label = tk.Label(help_frame, text="Open Tidal Web ↗", 
                              font=("Segoe UI", 9, "underline"), 
                              bg=self.colors["card"], fg=self.colors["accent"], cursor="hand2")
        link_label.pack(side=tk.RIGHT)
        link_label.bind("<Button-1>", lambda e: self._open_tidal_link())
        
        # Queue Section
        queue_outer = ttk.LabelFrame(content, text=" Download Queue ", padding=15)
        queue_outer.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Queue Toolbar
        q_tools = ttk.Frame(queue_outer, style="Card.TFrame")
        q_tools.pack(fill=tk.X, pady=(0, 10))
        
        self.queue_label = ttk.Label(q_tools, text="0 albums pending", 
                                     font=("Segoe UI", 10, "bold"), foreground="#888888", style="Card.TLabel")
        self.queue_label.pack(side=tk.LEFT)
        
        # Action Buttons
        tools_right = ttk.Frame(q_tools, style="Card.TFrame")
        tools_right.pack(side=tk.RIGHT)
        
        self.download_btn = ttk.Button(tools_right, text="Start Download (MP3)", style="Accent.TButton",
                                       command=self._start_queue_download)
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        self.flac_btn = ttk.Button(tools_right, text="FLAC Only", 
                                   command=self._start_queue_flac)
        self.flac_btn.pack(side=tk.LEFT, padx=5)
        
        self.open_btn = ttk.Button(tools_right, text="Open Folder", 
                                   command=self._open_folder)
        self.open_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(tools_right, text="STOP", 
                                   command=self._stop, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # Listbox with Scrollbar
        list_frame = ttk.Frame(queue_outer, style="Card.TFrame")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        sb = ttk.Scrollbar(list_frame)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.queue_listbox = tk.Listbox(list_frame, height=6, font=("Consolas", 10),
                                        bg="#262626", fg="#dddddd", 
                                        selectbackground=self.colors["accent_dim"], selectforeground="black",
                                        borderwidth=0, highlightthickness=0,
                                        yscrollcommand=sb.set)
        self.queue_listbox.pack(fill=tk.BOTH, expand=True)
        sb.config(command=self.queue_listbox.yview)

        # Progress Section
        progress_frame = ttk.Frame(content)
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.status_label = ttk.Label(progress_frame, text="Ready", style="Status.TLabel")
        self.status_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.progress = ttk.Progressbar(progress_frame, mode='indeterminate', style="Horizontal.TProgressbar")
        self.progress.pack(fill=tk.X)
        
        # Log Section
        log_frame = ttk.LabelFrame(content, text=" Process Log ", padding=1) # Padding 1 for thin border effect
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log = scrolledtext.ScrolledText(log_frame, height=10, 
                                             font=("Consolas", 9),
                                             bg="#141414", fg="#cccccc",
                                             borderwidth=0, highlightthickness=0)
        self.log.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Configure tags
        self.log.tag_config("info", foreground="#80cbc4") # Soft teal
        self.log.tag_config("error", foreground="#ef5350") # Soft red
        self.log.tag_config("warn", foreground="#ffd54f") # Soft amber
        self.log.tag_config("success", foreground="#69f0ae") # Soft green
        
        self._add_log("Ready to download albums", "success")
        self._add_log("1. Paste album URL above", "info")
        self._add_log("2. Click 'Generate Queue' to add albums", "info")
        self._add_log("3. Click 'Start Download' to begin\n", "info")
        
    def _add_log(self, msg, tag="info"):
        """Add message to log"""
        try:
            self.log.insert(tk.END, msg + "\n", tag)
            self.log.see(tk.END)
            self.root.update_idletasks()
        except Exception:
            pass # Handle detailed logging error gracefully
    
    def _add_to_queue(self):
        """Add album URL to download queue"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showerror("Error", "Please paste a Tidal album URL")
            return
        
        # Basic check
        if "tidal.com" not in url:
             pass # Let script validate more strictly if needed, but warning is better
        
        # Check for duplicates
        if url in [self.queue_listbox.get(i) for i in range(self.queue_listbox.size())]:
            messagebox.showwarning("Duplicate", "This album is already in the queue")
            return
        
        self.queue_listbox.insert(tk.END, url)
        self.url_entry.delete(0, tk.END)
        self._update_queue_label()
        self._add_log(f"✓ Added to queue: {url}", "success")
    
    def _update_queue_label(self):
        """Update queue label with count"""
        count = self.queue_listbox.size()
        if count == 0:
            self.queue_label.config(text="Queue is empty", foreground="#888888")
        else:
            self.queue_label.config(text=f"{count} album{'s' if count != 1 else ''} pending", 
                                   foreground=self.colors["accent"])
    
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
        self.status_label.config(text="Processing queue...", foreground=self.colors["warning"])
        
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
                self.status_label.config(text=f"Processing {completed}/{total}", foreground=self.colors["warning"])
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
            self.status_label.config(text="✓ Queue Complete!", foreground=self.colors["success"])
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
        self.process = process
        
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
        
        self._stop_queue()
    
    def _stop_queue(self):
        """Stop queue processing and reset UI"""
        self.queue_running = False
        self.processing = False
        self.progress.stop()
        self.add_btn.config(state=tk.NORMAL)
        self.download_btn.config(state=tk.NORMAL)
        self.flac_btn.config(state=tk.DISABLED)  # Oops, logic error in original? 
        # Wait, if stop is disabled, enable buttons.
        self.flac_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
    
    def _open_folder(self):
        """Open export folder"""
        try:
            os.startfile(OUTPUT_DIR)
        except Exception as e:
             messagebox.showerror("Error", f"Could not open folder:\n{e}")
    
    def _open_tidal_link(self):
        """Open Tidal login page"""
        webbrowser.open("https://login.tidal.com")


if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = TidalDownloadGUI(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Crash", f"Application crashed:\n{e}")
