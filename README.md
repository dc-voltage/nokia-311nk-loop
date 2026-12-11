# Nokia 311NK Bootloop Arrest

**Powered by DC VOLTAGE**

A simple Python helper script ([`arrest_bootloop.py`](arrest_bootloop.py)) to stop a Nokia 311NK ODU from stuck rebooting (bootloop). It automatically waits for the ODU's web interface (`192.168.0.1:443`) to come up during a boot window, dispatches the arrest command, and verifies that the device stays online without rebooting.

---

## Before You Start (Requirements)

1. **Python 3** installed on your computer (Windows or Linux).
2. **Helper script:** Make sure `poc r7 root cs sudo_patched.py` is placed in the **same folder** as `arrest_bootloop.py`.
3. **ODU Serial Number:** Find the serial number printed on the sticker of your Nokia ODU (for example: `ANKODA3F00037785`).
4. **LAN Connection:** Connect your computer directly to the ODU / router via Ethernet cable so `192.168.0.1` is reachable.

---

## Setup Guide (Windows & Linux)

### On Windows (Windows 10 / 11)

1. **Install Python 3:**
   - Download Python 3 from [python.org/downloads](https://www.python.org/downloads/).
   - **Important:** During installation, check the box **"Add python.exe to PATH"** before clicking **Install Now**.
2. **Download this repo:**
   - Click the green **Code** button on GitHub -> **Download ZIP** -> right-click the ZIP -> **Extract All...**
   - *(Or if Git is installed: `git clone https://github.com/dc-voltage/nokia-311nk-loop.git`)*
3. **Copy the helper script:**
   - Put `poc r7 root cs sudo_patched.py` inside the extracted `nokia-311nk-loop` folder.
4. **Connect Ethernet & check IP:**
   - Plug the Ethernet cable between your PC and the ODU.
   - Make sure your PC gets a `192.168.0.x` IP (or set a static IP in **Control Panel -> Network and Internet -> Network Connections -> Ethernet -> Properties -> IPv4**, e.g. IP: `192.168.0.10`, Subnet: `255.255.255.0`, Gateway: `192.168.0.1`).
5. **Open Terminal / PowerShell inside the folder:**
   - Open the `nokia-311nk-loop` folder in File Explorer, click the address bar, type `cmd` (or `powershell`), and press **Enter**.
6. **Verify Python works:**
   ```bat
   python --version
   ```

---

### On Linux (Ubuntu / Debian / etc.)

1. **Install Python 3 & Git (if not already installed):**
   ```bash
   sudo apt update && sudo apt install -y python3 git
   ```
2. **Download this repo:**
   ```bash
   git clone https://github.com/dc-voltage/nokia-311nk-loop.git
   cd nokia-311nk-loop
   ```
3. **Copy the helper script:**
   - Place `poc r7 root cs sudo_patched.py` inside the `nokia-311nk-loop` folder:
     ```text
     nokia-311nk-loop/
     ├── arrest_bootloop.py
     └── poc r7 root cs sudo_patched.py
     ```
4. **Connect Ethernet & check IP:**
   - Connect the Ethernet cable to your ODU.
   - If DHCP doesn't assign an IP while the ODU is bootlooping, set a manual IPv4 address on your Ethernet interface (e.g., `192.168.0.10/24` via Network Settings or `nmcli`).
5. **Verify Python works:**
   ```bash
   python3 --version
   ```

---

## How to Run the Script

> **Note:** On **Windows**, use `python` instead of `python3` if `python3` is not recognized.

You can run it in **any** of these ways:

- **Option A — Pass your ODU Serial Number directly (easiest):**
  ```bash
  # Linux
  python3 arrest_bootloop.py YOUR_ODU_SERIAL

  # Windows
  python arrest_bootloop.py YOUR_ODU_SERIAL
  ```
  Example:
  ```bash
  python3 arrest_bootloop.py ANKODA3F00037785
  ```

- **Option B — Using `--serial` flag:**
  ```bash
  python3 arrest_bootloop.py --serial YOUR_ODU_SERIAL
  ```

- **Option C — Interactive mode (no arguments):**
  ```bash
  python3 arrest_bootloop.py
  ```
  The script will ask you:
  ```text
  Enter ODU Serial Number [ANKODA3F00037785]:
  ```
  Type your ODU's serial number and press **Enter**.

- **Option D — If your ODU uses a different IP address:**
  ```bash
  python3 arrest_bootloop.py --serial YOUR_ODU_SERIAL --host 192.168.0.1
  ```

---

## What Happens When You Run It?

1. The script checks if `192.168.0.1:443` is currently down or rebooting and waits for a fresh boot window.
2. As soon as port `443` opens, it runs the arrest command via `poc r7 root cs sudo_patched.py`:
   ```sh
   rm -rf /configs/aic* /configs/r7p* && mount -B /bin/true /bin/action_reboot.sh
   ```
3. After sending the command, it monitors port `443` for **30 seconds**.
   - If the ODU reboots during those 30 seconds, the script automatically waits for the next boot cycle and tries again.
   - If the ODU stays online for 30 seconds, you will see:
     ```text
     =========================================================
     🎉 SUCCESS: ODU HAS SURPASSED 30 SECONDS WITHOUT REBOOT!
     🎉 BOOTLOOP IS PERMANENTLY RESOLVED!
        Powered by DC VOLTAGE
     =========================================================
     ```

---

## Troubleshooting

- **Script keeps waiting and never triggers:**
  - Make sure your Ethernet cable is connected and your PC has an IP in the `192.168.0.x` subnet (e.g., `192.168.0.10`).
  - Try power-cycling (unplug and replug power) the ODU while the script is running.
- **`Run command failed, waiting for next cycle...`:**
  - Double-check that `poc r7 root cs sudo_patched.py` is in the exact same folder as `arrest_bootloop.py`.
  - Verify that you entered the correct ODU Serial Number.
- **`RuntimeError: FATAL: Script integrity check failed!`:**
  - Do not edit or remove the `Powered by DC VOLTAGE` branding inside `arrest_bootloop.py`.
