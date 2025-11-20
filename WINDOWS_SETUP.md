# Windows Setup Guide

## Problem
Your virtual environment was created on Linux/macOS, so it doesn't work on Windows. Also, Python is not installed on your Windows system.

## Solution: Install Python and Recreate venv

### Step 1: Install Python

**Option A: Download from python.org (Recommended)**
1. Go to https://www.python.org/downloads/
2. Download Python 3.11 or 3.12 for Windows
3. **IMPORTANT**: During installation, check "Add Python to PATH"
4. Complete the installation

**Option B: Install from Microsoft Store**
1. Open Microsoft Store
2. Search for "Python 3.11" or "Python 3.12"
3. Click "Install"

### Step 2: Verify Python Installation

Open a NEW PowerShell window and run:
```powershell
python --version
```

You should see something like: `Python 3.11.x` or `Python 3.12.x`

### Step 3: Recreate Virtual Environment for Windows

In your project directory, run:

```powershell
# Remove the old Unix-style venv
Remove-Item -Recurse -Force venv

# Create new Windows venv
python -m venv venv

# Activate it (you may need to allow script execution)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Step 4: Run the Application

After activation, you should see `(venv)` in your prompt:
```powershell
(venv) PS C:\Users\DELL\Desktop\nl_shell_assistant> python main.py
```

## Alternative: Use WSL (Windows Subsystem for Linux)

If you have WSL installed, you can use the existing venv:
```bash
wsl
cd /mnt/c/Users/DELL/Desktop/nl_shell_assistant
source venv/bin/activate
python main.py
```

