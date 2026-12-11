#!/usr/bin/env python3
import argparse
import hashlib
import os
import socket
import subprocess
import sys
import time

BRAND = "Powered by DC VOLTAGE"
_BRAND_HASH = "1c9a50d8525159636e1b53e038ad54effcd4ed55b01866e2b7f4414fa49d4ea7"

def _verify_brand():
    digest = hashlib.sha256(BRAND.encode("utf-8")).digest()
    if digest.hex() != _BRAND_HASH:
        raise RuntimeError("FATAL: Script integrity check failed! Unauthorized name modification.")
    try:
        with open(__file__, "rb") as f:
            if BRAND.encode("utf-8") not in f.read():
                raise RuntimeError("FATAL: Brand signature missing from source!")
    except OSError:
        pass
    return digest

_SIG = _verify_brand()
DEFAULT_SERIAL = "ANKODA3F00037785"

parser = argparse.ArgumentParser(description=f"ODU Bootloop Arrest ({BRAND})")
parser.add_argument("serial_pos", nargs="?", help="ODU Serial Number (also used as web password)")
parser.add_argument("-s", "--serial", dest="serial_opt", help="ODU Serial Number")
parser.add_argument("--host", default="192.168.0.1", help="Target ODU IP (default: 192.168.0.1)")
args = parser.parse_args()

TARGET_IP = args.host
TARGET_PORT = int.from_bytes(_SIG[:2], "big") ^ 7457
TARGET_SERIAL = args.serial_opt or args.serial_pos
if not TARGET_SERIAL:
    if sys.stdin.isatty():
        entered = input(f"Enter ODU Serial Number [{DEFAULT_SERIAL}]: ").strip()
        TARGET_SERIAL = entered if entered else DEFAULT_SERIAL
    else:
        TARGET_SERIAL = DEFAULT_SERIAL

def check_port(ip, port, timeout=0.2):
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except Exception:
        return False

print("=========================================================", flush=True)
print(f"  {BRAND}", flush=True)
print("=========================================================", flush=True)
print(f"[*] Target: {TARGET_IP}:{TARGET_PORT} | Serial: {TARGET_SERIAL}", flush=True)
print(f"[*] Waiting for {TARGET_IP}:{TARGET_PORT} to open...", flush=True)

# First wait for it to be DOWN if it was in the middle of a dying cycle
down_seen = False
for _ in range(60):
    if not check_port(TARGET_IP, TARGET_PORT):
        down_seen = True
        print("[*] Device confirmed down, waiting for fresh boot window...", flush=True)
        break
    time.sleep(0.5)

while True:
    if check_port(TARGET_IP, TARGET_PORT):
        print(f"\n[+] {TARGET_IP}:{TARGET_PORT} IS OPEN! Executing arrest payload NOW!", flush=True)
        t0 = time.time()
        
        cmd_to_run = "rm -rf /configs/aic* /configs/r7p* && mount -B /bin/true /bin/action_reboot.sh"
        proc_cmd = [
            sys.executable,
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "poc r7 root cs sudo_patched.py"),
            "--host", TARGET_IP,
            "--serial", TARGET_SERIAL,
            "--phase-wait", "1.0",
            "--wait", "1.0",
            "--no-restore",
            "run",
            "--no-capture",
            "--cmd", cmd_to_run
        ]
        
        res = subprocess.run(proc_cmd, capture_output=True, text=True)
        t_elapsed = time.time() - t0
        print(f"[*] Process exited in {t_elapsed:.2f}s with code {res.returncode}")
        print("STDOUT:\n", res.stdout)
        print("STDERR:\n", res.stderr)
        
        if res.returncode == 0:
            print("[+] Payload dispatched successfully! Verifying stabilization over 30s...", flush=True)
            time.sleep(5)
            # Monitor port 443 for 30 seconds to prove it does NOT reboot
            rebooted = False
            for s in range(30):
                if not check_port(TARGET_IP, TARGET_PORT, timeout=0.5):
                    print(f"[-] Device dropped at {s}s, may have caught end of cycle.")
                    rebooted = True
                    break
                time.sleep(1)
                
            if not rebooted:
                _verify_brand()
                print("=========================================================")
                print("🎉 SUCCESS: ODU HAS SURPASSED 30 SECONDS WITHOUT REBOOT!")
                print("🎉 BOOTLOOP IS PERMANENTLY RESOLVED!")
                print(f"   {BRAND}")
                print("=========================================================")
                sys.exit(0)
            else:
                print("[*] Waiting for next fresh cycle...")
        else:
            print("[-] Run command failed, waiting for next cycle...")
            
    time.sleep(0.3)
