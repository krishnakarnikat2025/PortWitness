import wmi, time, serial
import mysql.connector
import tkinter as tk
from tkinter import messagebox

ESP_PORT = "COM3"                      # CHANGE: your ESP32 port
DB = dict(host="localhost", user="root",
          password="Karnika@1967",    # CHANGE: your MySQL password
          database="usb_guard")

c = wmi.WMI()
ser = serial.Serial(ESP_PORT, 115200, timeout=3)
time.sleep(2)

def get_usb():
    drives = {}
    for d in c.Win32_DiskDrive(InterfaceType="USB"):
        drives[d.PNPDeviceID] = (d.SerialNumber or "unknown").strip()
    return drives

def sync_whitelist():
    conn = mysql.connector.connect(**DB)
    cur = conn.cursor()
    cur.execute("SELECT serial FROM whitelist")
    for (s,) in cur.fetchall():
        ser.write(f"ADD,{s}\n".encode())
        ser.readline()
    conn.close()

def check(s):
    ser.reset_input_buffer()
    ser.write(f"CHECK,{s}\n".encode())
    reply = ser.readline().decode().strip()
    if reply == "ALLOW":
        return True, "In allow list"
    if reply == "DENY":
        return False, "Not in allow list"
    return False, "ESP32 not responding"   # fail-closed

def log(s, status, reason):
    conn = mysql.connector.connect(**DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO usb_log (serial,status,reason) VALUES (%s,%s,%s)",
                (s, status, reason))
    conn.commit()
    conn.close()

def popup(s, reason):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showerror("USB Blocked",
        f"Device {s} is not permitted.\n({reason})\nGet permission from the admin.")
    root.destroy()

sync_whitelist()
seen = get_usb()
last_sync = time.time()
print("Watching for USB drives... (Ctrl+C to stop)")

while True:
    now = get_usb()
    for pid, s in now.items():
        if pid not in seen:
            print("Inserted:", s)
            ok, reason = check(s)          # ESP32 decides, LED changes
            log(s, "ALLOWED" if ok else "REJECTED", reason)
            print("ALLOWED" if ok else "REJECTED", "-", reason)
            if not ok:
                popup(s, reason)
    seen = now
    if time.time() - last_sync > 10:       # pick up newly approved drives
        sync_whitelist()
        last_sync = time.time()
    time.sleep(2)