# Installing Python 3.11 for PyAudio Support

## Step 1: Download Python 3.11

1. Go to: https://www.python.org/downloads/release/python-3119/
2. Scroll down to "Files" section
3. Download: **Windows installer (64-bit)** - `python-3.11.9-amd64.exe`
   - Or if you need 32-bit: `python-3.11.9-win32.exe`

## Step 2: Install Python 3.11

**IMPORTANT:** During installation:
- ✅ Check "Add Python 3.11 to PATH"
- ✅ Check "Install for all users" (optional)
- Click "Install Now"

## Step 3: Verify Installation

Open a NEW PowerShell window and run:
```powershell
python3.11 --version
```

You should see: `Python 3.11.9`

## Step 4: Create New Virtual Environment with Python 3.11

In your project directory:
```powershell
# Remove old venv
Remove-Item -Recurse -Force venv

# Create new venv with Python 3.11
python3.11 -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install all dependencies
pip install -r requirements.txt

# Install PyAudio (should work now!)
pip install pyaudio

# Verify PyAudio
python -c "import pyaudio; print('PyAudio installed successfully!')"

# Run the application
python main.py
```

## Alternative: If python3.11 command doesn't work

If `python3.11` is not recognized, use the full path:
```powershell
# Find Python 3.11 installation
Get-ChildItem "C:\Users\$env:USERNAME\AppData\Local\Programs\Python" -Recurse -Filter "python.exe" | Where-Object { $_.DirectoryName -like "*Python311*" }

# Then use the full path to create venv
"C:\Users\$env:USERNAME\AppData\Local\Programs\Python\Python311\python.exe" -m venv venv
```


