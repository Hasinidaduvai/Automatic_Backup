import os
import time
import threading
import zipfile
from datetime import datetime
import customtkinter as ctk
from tkinter import filedialog
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class SentinelHandler(FileSystemEventHandler):
    def __init__(self, dest_dir, callback):
        self.dest_dir = dest_dir
        self.callback = callback

    def on_modified(self, event):
        if not event.is_directory and "~$" not in event.src_path:
            time.sleep(1)
            self.process(event.src_path)

    def process(self, path):
        try:
            name = os.path.basename(path)
            ts = datetime.now().strftime('%H%M%S')
            target = os.path.join(self.dest_dir, f"{name}_{ts}.zip")
            with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
                z.write(path, arcname=name)
            self.callback(name)
        except Exception as e:
            print(f"Error: {e}")

class AnimatedSentinel(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🚀 SENTINEL ULTRA | V3.0")
        self.geometry("800x650")
        
        # --- THEME COLORS ---
        self.bg_color = "#0B0E14"
        self.accent_blue = "#00D2FF"
        self.accent_red = "#FF3131"
        self.configure(fg_color=self.bg_color)
        
        self.is_running = False
        self.count = 0

        # --- HEADER SECTION ---
        self.status_emoji = ctk.CTkLabel(self, text="🛰️", font=("Segoe UI Emoji", 60))
        self.status_emoji.pack(pady=(40, 10))

        self.title_lbl = ctk.CTkLabel(self, text="SENTINEL ARCHIVE", 
                                      font=("Impact", 40), text_color=self.accent_blue)
        self.title_lbl.pack()

        # --- DATA CARDS (The Stats) ---
        self.stats_frame = ctk.CTkFrame(self, fg_color="#161B22", corner_radius=20)
        self.stats_frame.pack(pady=30, padx=50, fill="x")
        
        self.stat_label = ctk.CTkLabel(self.stats_frame, text="READY TO PROTECT", 
                                       font=("Courier New", 18, "bold"), text_color="white")
        self.stat_label.pack(pady=15)

        # --- SELECTION ZONE ---
        self.path_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.path_frame.pack(pady=10)

        self.btn_src = self.create_neon_btn("📂 SOURCE", self.set_src, 0)
        self.btn_dst = self.create_neon_btn("📦 ARCHIVE", self.set_dst, 1)

        # --- MASTER CONTROL ---
        self.main_btn = ctk.CTkButton(self, text="ACTIVATE CORE", height=60, width=350,
                                      corner_radius=30, fg_color=self.accent_blue,
                                      hover_color="#008CBA", font=("Impact", 22),
                                      command=self.toggle_system)
        self.main_btn.pack(pady=40)

        # --- HACKER CONSOLE ---
        self.console = ctk.CTkTextbox(self, height=120, fg_color="black", 
                                      text_color="#39FF14", font=("Consolas", 12))
        self.console.pack(pady=10, padx=50, fill="x")
        self.console.insert("0.0", ">>> INITIALIZING SECURITY PROTOCOLS...\n")

    def create_neon_btn(self, text, cmd, row):
        btn = ctk.CTkButton(self.path_frame, text=text, command=cmd, 
                            width=160, height=45, corner_radius=10,
                            border_width=2, border_color=self.accent_blue,
                            fg_color="transparent", hover_color="#161B22")
        btn.grid(row=row, column=0, padx=20, pady=10)
        
        lbl = ctk.CTkLabel(self.path_frame, text="Disconnected...", text_color="gray50")
        lbl.grid(row=row, column=1, sticky="w")
        setattr(self, f"label_{row}", lbl)
        return btn

    def set_src(self):
        p = filedialog.askdirectory()
        if p: self.label_0.configure(text=p, text_color=self.accent_blue)

    def set_dst(self):
        p = filedialog.askdirectory()
        if p: self.label_1.configure(text=p, text_color=self.accent_blue)

    def on_backup(self, filename):
        self.count += 1
        self.stat_label.configure(text=f"🔥 TOTAL BACKUPS: {self.count} 🔥", text_color="#39FF14")
        self.console.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] >> UPLOAD SUCCESS: {filename}\n")
        self.console.see("end")

    def toggle_system(self):
        src, dst = self.label_0.cget("text"), self.label_1.cget("text")
        if "Disconnected" in [src, dst]: 
            self.console.insert("end", ">>> ERROR: LINK FOLDERS FIRST!\n")
            return

        if not self.is_running:
            self.handler = SentinelHandler(dst, self.on_backup)
            self.observer = Observer()
            self.observer.schedule(self.handler, src, recursive=False)
            self.observer.start()
            
            self.is_running = True
            self.status_emoji.configure(text="🛡️")
            self.main_btn.configure(text="DEACTIVATE CORE", fg_color=self.accent_red)
            self.console.insert("end", ">>> CORE ONLINE. MONITORING ACTIVE...\n")
        else:
            self.observer.stop()
            self.is_running = False
            self.status_emoji.configure(text="🛰️")
            self.main_btn.configure(text="ACTIVATE CORE", fg_color=self.accent_blue)
            self.console.insert("end", ">>> CORE OFFLINE. STANDBY MODE.\n")

if __name__ == "__main__":
    app = AnimatedSentinel()
    app.mainloop()