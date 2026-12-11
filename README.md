# Nokia 311NK Bootloop Arrest

**Powered by DC VOLTAGE**

A simple Python helper script ([`arrest_bootloop.py`](arrest_bootloop.py)) to stop a Nokia 311NK ODU from stuck rebooting (bootloop). It automatically waits for the ODU's web interface (`192.168.0.1:443`) to come up during a boot window, dispatches the arrest command, and verifies that the device stays online without rebooting.

---

## Before You Start (Requirements)

1. **Python 3** installed on your computer.
   - Check by running: `python3 --version` (on Windows, `python --version` if `python3` is not found).
2. **Helper script:** Make sure `poc r7 root cs sudo_patched.py` is placed in the **same folder** as `arrest_bootloop.py`.
3. **ODU Serial Number:** Find the serial number printed on the sticker of your Nokia ODU (for example: `ANKODA3F00037785`).
4. **LAN Connection:** Connect your computer directly to the ODU / router via Ethernet cable so `192.168.0.1` is reachable.

---

## Step-by-Step Guide for Beginners

### Step 1: Download this repository
Open your terminal (or Command Prompt / PowerShell on Windows) and run:
```bash
git clone https://github.com/dc-voltage/nokia-311nk-loop.git
cd nokia-311nk-loop
```
*(Or click **Code -> Download ZIP** on GitHub, extract it, and open a terminal inside that folder.)*

### Step 2: Copy `poc r7 root cs sudo_patched.py` into this folder
Make sure both files are in the same directory:
```text
nokia-311nk-loop/
├── arrest_bootloop.py
└── poc r7 root cs sudo_patched.py
```

### Step 3: Run the script

You can run it in **any** of these ways:

- **Option A — Pass your ODU Serial Number directly (easiest):**
  ```bash
  python3 arrest_bootloop.py YOUR_ODU_SERIAL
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
