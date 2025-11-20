# Setup Python 3.11 for Voice Mode

## Why Python 3.11?
PyAudio has excellent support for Python 3.11 with pre-built wheels, making installation easy on Windows.

## Step-by-Step Installation

### Step 1: Download Python 3.11

1. **Go to:** https://www.python.org/downloads/release/python-3119/
2. **Download:** `Windows installer (64-bit)` - `python-3.11.9-amd64.exe`
   - Direct link: https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe

### Step 2: Install Python 3.11

**CRITICAL:** During installation:
- ✅ **Check "Add Python 3.11 to PATH"** (very important!)
- ✅ Check "Install for all users" (optional)
- Click "Install Now"

### Step 3: Verify Installation

**Close and reopen PowerShell**, then run:
```powershell
python3.11 --version
```

Expected output: `Python 3.11.9`

### Step 4: Setup Project with Python 3.11

In your project directory (`C:\Users\DELL\Desktop\nl_shell_assistant`):

```powershell
# Remove old venv (if exists)
Remove-Item -Recurse -Force venv -ErrorAction SilentlyContinue

# Create new venv with Python 3.11
python3.11 -m venv venv

# Activate venv (allow script execution if needed)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install all project dependencies
pip install -r requirements.txt

# Install PyAudio (this should work now!)
pip install pyaudio

# Verify PyAudio installation
python -c "import pyaudio; print('✅ PyAudio installed successfully!')"
```

### Step 5: Test Voice Mode

```powershell
# Run the application
python main.py

# When prompted, type 'v' for voice mode
# It should work now!
```

## Troubleshooting

### If `python3.11` command not found:

**Option A:** Use full path:
```powershell
# Find Python 3.11
Get-ChildItem "C:\Users\$env:USERNAME\AppData\Local\Programs\Python" -Recurse -Filter "python.exe" | Where-Object { $_.DirectoryName -like "*Python311*" }

# Use the full path (replace with actual path found above)
"C:\Users\DELL\AppData\Local\Programs\Python\Python311\python.exe" -m venv venv
```

**Option B:** Reinstall Python 3.11 and make sure "Add to PATH" is checked

### If PyAudio still fails:

Try installing from a wheel file:
1. Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
2. Download: `PyAudio-0.2.11-cp311-cp311-win_amd64.whl`
3. Install: `pip install path\to\PyAudio-0.2.11-cp311-cp311-win_amd64.whl`

## Quick Commands Summary

After Python 3.11 is installed:
```powershell
python3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install pyaudio
python main.py
```


