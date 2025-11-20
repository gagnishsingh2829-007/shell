# How to Run NL Shell Assistant

## Prerequisites

Make sure Python 3.7+ is installed on your system.

**Check if Python is installed:**
- Windows: Open PowerShell and type `python --version`
- macOS/Linux: Open terminal and type `python3 --version`

**⚠️ IMPORTANT for Windows Users:**
If you see "Python was not found" or a dialog asking to select an app, Python is NOT installed. 

**Install Python:**
1. Download from https://www.python.org/downloads/
2. **Check "Add Python to PATH" during installation**
3. Restart PowerShell after installation
4. Verify with `python --version`

## Quick Start

### Step 1: Create Virtual Environment (if not already created)

**On Windows (PowerShell):**
```powershell
py -m venv venv
# OR
python -m venv venv
```

**On macOS/Linux:**
```bash
python3 -m venv venv
```

### Step 2: Activate Virtual Environment

**Option A: If venv has Scripts folder (Windows-style venv):**

**On Windows (PowerShell):**
```powershell
# If you get execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate:
.\venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**Option B: If venv has bin folder (Unix-style venv) - Use Python directly:**

**On Windows:**
```powershell
# No need to activate, just use the Python directly:
.\venv\bin\python main.py
```

**On macOS/Linux:**
```bash
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

**On Windows (if venv is activated):**
```powershell
python main.py
```

**On Windows (if venv has bin folder - Unix-style):**
```powershell
.\venv\bin\python main.py
```

**On macOS/Linux:**
```bash
python3 main.py
```

### Alternative: Recreate venv for Windows (Recommended)

If you're having issues, recreate the virtual environment for Windows:

```powershell
# Remove old venv (optional)
Remove-Item -Recurse -Force venv

# Create new Windows venv
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

## Usage

Once running, you'll see:
```
NL Shell Assistant — type 'q' to quit
Choose (t)ext/(v)oice/(q)uit:
```

- Type `t` for text mode (type commands)
- Type `v` for voice mode (speak commands)
- Type `q` to quit

## Example Commands

- `make file notes.txt` - Create a file
- `list files` - List all files
- `read file notes.txt` - Read a file
- `show date` - Show current date
- `ping google.com` - Ping a host
- `run script test.py` - Run a Python script

## Important Notes

⚠️ **System Calls**: This project uses direct OS system calls (`fork`, `exec`, `wait`, `pipe`, `dup2`).

- **On Unix/Linux/macOS**: Uses native `fork()` system calls
- **On Windows**: Falls back to `subprocess` (Windows doesn't support `fork()`)

The functionality remains the same on all platforms!

