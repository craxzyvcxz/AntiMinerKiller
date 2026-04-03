import tkinter as tk
from tkinter import messagebox, scrolledtext
import psutil
import time
import os
import threading
import sys
from datetime import datetime

class AntiMinerKiller:
    def __init__(self):
        
        self.script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        os.chdir(self.script_dir)

        self.whitelist_file = os.path.join(self.script_dir, "whitelist.txt")
        self.whitelist = set()

        
        self.root = tk.Tk()
        self.root.title("ANTI BITCOIN MINER KILLER v1.2 - GHOST MODE")
        self.root.geometry("720x680")
        self.root.configure(bg="#0a0a0a")
        self.root.resizable(False, False)

        tk.Label(self.root, text="ANTI BITCOIN MINER KILLER v1.2", 
                 font=("Arial", 26, "bold"), fg="#ff0000", bg="#0a0a0a").pack(pady=15)

        self.status_label = tk.Label(self.root, text="Status: Ready", 
                                     font=("Arial", 14), fg="#00ff41", bg="#0a0a0a")
        self.status_label.pack(pady=8)

        self.log_text = scrolledtext.ScrolledText(self.root, height=24, bg="#111111", fg="#00ff41", font=("Consolas", 10))
        self.log_text.pack(pady=10, padx=20, fill="both", expand=True)

        btn_frame = tk.Frame(self.root, bg="#0a0a0a")
        btn_frame.pack(pady=12)

        tk.Button(btn_frame, text="START MONITORING", font=("Arial", 13, "bold"), bg="#00cc00", fg="black",
                  width=20, command=self.start_monitoring).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="STOP MONITORING", font=("Arial", 13, "bold"), bg="#cc0000", fg="white",
                  width=20, command=self.stop_monitoring).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="EDIT WHITELIST", font=("Arial", 13, "bold"), bg="#0088ff", fg="white",
                  width=20, command=self.edit_whitelist).grid(row=0, column=2, padx=10)

        self.monitoring = False
        self.monitor_thread = None

        
        self.load_or_create_whitelist_once()

        self.log("=== ANTI BITCOIN MINER KILLER v1.2 STARTED ===")
        self.log(f"Working folder: {self.script_dir}")
        self.log(f"Whitelist file: {'Already exists ✓' if os.path.exists(self.whitelist_file) else 'Created new one'}")
        self.log(f"Loaded {len(self.whitelist)} safe processes")

        self.root.mainloop()

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        try:
            self.root.update_idletasks()
        except:
            pass

    def load_or_create_whitelist_once(self):
        if os.path.exists(self.whitelist_file):
            with open(self.whitelist_file, "r", encoding="utf-8") as f:
                self.whitelist = {line.strip().lower() for line in f if line.strip()}
            return

        
        self.log("whitelist.txt not found → Creating default whitelist...")
        default = [
            "System", "System Idle Process", "smss.exe", "csrss.exe", "wininit.exe", "services.exe",
            "lsass.exe", "svchost.exe", "winlogon.exe", "explorer.exe", "dwm.exe", "sihost.exe",
            "taskhostw.exe", "ctfmon.exe", "conhost.exe", "dllhost.exe", "RuntimeBroker.exe",
            "SearchIndexer.exe", "chrome.exe", "firefox.exe", "msedge.exe", "Code.exe", "python.exe",
            "devenv.exe", "Discord.exe", "steam.exe", "Spotify.exe", "Teams.exe", "Outlook.exe",
            "Antivirus.exe", "MsMpEng.exe", "wdagutilityagent.exe"
        ]

        with open(self.whitelist_file, "w", encoding="utf-8") as f:
            for item in default:
                f.write(item.lower() + "\n")

        self.whitelist = {p.lower() for p in default}
        self.log(f"Created whitelist.txt with {len(self.whitelist)} safe entries")

    def save_whitelist(self):
        with open(self.whitelist_file, "w", encoding="utf-8") as f:
            for item in sorted(self.whitelist):
                f.write(item + "\n")
        self.log("Whitelist saved")

    def edit_whitelist(self):
        edit_win = tk.Toplevel(self.root)
        edit_win.title("Edit Whitelist")
        edit_win.geometry("540x500")
        edit_win.configure(bg="#0a0a0a")

        tk.Label(edit_win, text="One process per line (example: chrome.exe)", 
                 bg="#0a0a0a", fg="white").pack(pady=8)

        text_area = scrolledtext.ScrolledText(edit_win, bg="#1a1a1a", fg="#00ff41", font=("Consolas", 11))
        text_area.pack(padx=15, pady=10, fill="both", expand=True)
        text_area.insert(tk.END, "\n".join(sorted(self.whitelist)))

        def save():
            lines = text_area.get("1.0", tk.END).strip().splitlines()
            self.whitelist = {line.strip().lower() for line in lines if line.strip()}
            self.save_whitelist()
            messagebox.showinfo("Done", "Whitelist updated successfully!")
            edit_win.destroy()

        tk.Button(edit_win, text="SAVE WHITELIST", bg="#00cc00", fg="black", 
                  font=("Arial", 12, "bold"), command=save).pack(pady=10)

    def is_suspicious_miner(self, proc):
        try:
            name_lower = proc.name().lower()
            if name_lower in self.whitelist:
                return False

            cpu = proc.cpu_percent(interval=0.3)
            if cpu < 45:
                return False

            path = proc.exe().lower()
            keywords = ["miner", "xmr", "monero", "cryptonight", "ethminer", "nicehash"]
            if any(k in name_lower for k in keywords):
                return True
            if ("\\temp\\" in path or "\\appdata\\local\\temp" in path) and cpu > 65:
                return True
            return False
        except:
            return False

    def kill_and_handle(self, proc):
        try:
            name = proc.name()
            path = proc.exe()

            self.log(f" SUSPICIOUS PROCESS: {name} | CPU ~{proc.cpu_percent():.1f}%")

            answer = messagebox.askyesno(" SUSPECTED MINER DETECTED",
                f"Process: {name}\n"
                f"Path: {path}\n"
                f"CPU: {proc.cpu_percent():.1f}%\n\n"
                "Was this a Bitcoin / Crypto Miner?\n\n"
                "YES = Delete the file forever\n"
                "NO  = Add to whitelist + restart")

            if answer:  
                proc.kill()
                time.sleep(1.5)
                if os.path.exists(path):
                    os.remove(path)
                    self.log(f" MINER DELETED: {path}")
                    messagebox.showinfo("Success", f"Miner removed permanently:\n{path}")
            else:  
                self.whitelist.add(name.lower())
                self.save_whitelist()
                self.log(f" Added to whitelist: {name}")
                try:
                    proc.kill()
                    time.sleep(0.8)
                    subprocess.Popen([path])
                except:
                    pass
        except Exception as e:
            self.log(f"Error: {e}")

    def monitor(self):
        while self.monitoring:
            for proc in psutil.process_iter(['name', 'cpu_percent', 'exe']):
                if self.is_suspicious_miner(proc):
                    self.kill_and_handle(proc)
            time.sleep(4)

    def start_monitoring(self):
        if self.monitoring:
            return
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self.monitor, daemon=True)
        self.monitor_thread.start()
        self.status_label.config(text="Status: MONITORING ACTIVE ", fg="#00ff41")
        self.log("Monitoring started - hunting miners...")

    def stop_monitoring(self):
        self.monitoring = False
        self.status_label.config(text="Status: Stopped", fg="#ff8800")
        self.log("Monitoring stopped.")

if __name__ == "__main__":
    print("Launching Anti Bitcoin Miner Killer v1.2...")
    print("Run as Administrator for full power!")
    AntiMinerKiller()