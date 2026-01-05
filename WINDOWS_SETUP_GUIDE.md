# 🪟 WINDOWS SETUP & TROUBLESHOOTING GUIDE

## ❌ **FIXING "ModuleNotFoundError: No module named 'core'"**

This error happens when Python can't find your project modules. Here's how to fix it:

---

## ✅ **SOLUTION 1: Check Directory Structure**

### **Make sure you have this structure:**

```
xauusd_ultimate_bot/
├── run_bot.py                    ← Run this file
├── requirements.txt
├── config/
│   ├── __init__.py              ← MUST EXIST (can be empty)
│   └── settings.json
├── core/
│   ├── __init__.py              ← MUST EXIST (can be empty)
│   ├── main_orchestrator.py
│   ├── mt5_auto_trader.py
│   ├── risk_manager.py
│   ├── ultimate_sweep_detector.py
│   └── advanced_confidence_calculator.py
├── indicators/
│   ├── __init__.py              ← MUST EXIST (can be empty)
│   ├── garch_volatility_predictor.py
│   ├── market_microstructure_analyzer.py
│   ├── vwap_analyzer.py
│   └── ... (other indicators)
├── ml/
│   ├── __init__.py              ← MUST EXIST (can be empty)
│   └── ml_behavior_learner.py
└── utils/
    ├── __init__.py              ← MUST EXIST (can be empty)
    ├── notifier.py
    ├── logger.py
    └── ... (other utils)
```

---

## ✅ **SOLUTION 2: Create Missing __init__.py Files**

### **Option A: PowerShell (Recommended)**

Open PowerShell in the `xauusd_ultimate_bot` folder and run:

```powershell
# Create __init__.py in each folder
New-Item -Path "core\__init__.py" -ItemType File -Force
New-Item -Path "indicators\__init__.py" -ItemType File -Force
New-Item -Path "ml\__init__.py" -ItemType File -Force
New-Item -Path "utils\__init__.py" -ItemType File -Force
New-Item -Path "config\__init__.py" -ItemType File -Force

Write-Host "✅ All __init__.py files created!"
```

### **Option B: Command Prompt**

```cmd
cd xauusd_ultimate_bot
type nul > core\__init__.py
type nul > indicators\__init__.py
type nul > ml\__init__.py
type nul > utils\__init__.py
type nul > config\__init__.py

echo ✅ All __init__.py files created!
```

### **Option C: Manually**

1. Open each folder (core, indicators, ml, utils, config)
2. Create a new empty file called `__init__.py` in each
3. The files can be completely empty - just the filename matters!

---

## ✅ **SOLUTION 3: Verify Your Location**

### **Make sure you're IN the xauusd_ultimate_bot directory:**

```powershell
# Check where you are
pwd

# Should show something like:
# C:\Users\hasan\Desktop\xauusd_ultimate_bot

# If not, navigate there:
cd C:\Users\hasan\Desktop\xauusd_ultimate_bot
```

---

## ✅ **SOLUTION 4: Run From Correct Directory**

### **Always run from the project root:**

```powershell
# CORRECT:
cd C:\Users\hasan\Desktop\xauusd_ultimate_bot
python run_bot.py

# WRONG:
cd C:\Users\hasan\Desktop\xauusd_ultimate_bot\core
python ..\run_bot.py  # ❌ Don't do this!
```

---

## ✅ **COMPLETE SETUP STEPS (Windows)**

### **Step 1: Extract Files**

```
1. Download all 31 files
2. Put them in: C:\Users\hasan\Desktop\xauusd_ultimate_bot\
```

### **Step 2: Create __init__.py Files**

```powershell
# Open PowerShell in xauusd_ultimate_bot folder
# Right-click folder → Open PowerShell here

# Run this:
New-Item -Path "core\__init__.py" -ItemType File -Force
New-Item -Path "indicators\__init__.py" -ItemType File -Force
New-Item -Path "ml\__init__.py" -ItemType File -Force
New-Item -Path "utils\__init__.py" -ItemType File -Force
New-Item -Path "config\__init__.py" -ItemType File -Force
```

### **Step 3: Install Dependencies**

```powershell
# Make sure you're in xauusd_ultimate_bot folder
pip install -r requirements.txt
```

### **Step 4: Run the Bot**

```powershell
python run_bot.py
```

---

## 🔍 **DEBUGGING CHECKLIST**

### **If you still get errors, check these:**

1. **Are you in the right directory?**
   ```powershell
   pwd  # Should end with "xauusd_ultimate_bot"
   ```

2. **Do __init__.py files exist?**
   ```powershell
   ls core\__init__.py
   ls indicators\__init__.py
   ls ml\__init__.py
   ls utils\__init__.py
   ```

3. **Is Python finding the right path?**
   ```powershell
   python -c "import sys; print(sys.path)"
   ```

4. **Can you import the module manually?**
   ```powershell
   python -c "from core.main_orchestrator import MainOrchestrator; print('✅ Success!')"
   ```

---

## 🐍 **PYTHON ENVIRONMENT ISSUES**

### **If using virtual environment:**

```powershell
# Create venv
python -m venv venv

# Activate on Windows
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run bot
python run_bot.py
```

### **If using Anaconda:**

```powershell
# Create conda environment
conda create -n xauusd python=3.10

# Activate
conda activate xauusd

# Install dependencies
pip install -r requirements.txt

# Run bot
python run_bot.py
```

---

## 🚨 **COMMON ERRORS & FIXES**

### **Error 1: "ModuleNotFoundError: No module named 'core'"**

**Fix:** Create __init__.py files (see Solution 2 above)

---

### **Error 2: "No module named 'MetaTrader5'"**

**Fix:**
```powershell
pip install MetaTrader5
```

---

### **Error 3: "No module named 'arch'"**

**Fix:**
```powershell
pip install arch
```

---

### **Error 4: "Permission denied"**

**Fix:** Run PowerShell as Administrator
```
Right-click PowerShell → Run as Administrator
```

---

## ✅ **QUICK FIX SCRIPT**

Save this as `fix_imports.ps1` in your xauusd_ultimate_bot folder:

```powershell
# fix_imports.ps1
Write-Host "🔧 Fixing import issues..." -ForegroundColor Yellow

# Create __init__.py files
$folders = @("core", "indicators", "ml", "utils", "config")

foreach ($folder in $folders) {
    $initFile = "$folder\__init__.py"
    if (Test-Path $folder) {
        New-Item -Path $initFile -ItemType File -Force | Out-Null
        Write-Host "✅ Created $initFile" -ForegroundColor Green
    } else {
        Write-Host "❌ Folder '$folder' not found!" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "✅ All __init__.py files created!" -ForegroundColor Green
Write-Host ""
Write-Host "Now run: python run_bot.py" -ForegroundColor Cyan
```

Then run:
```powershell
.\fix_imports.ps1
```

---

## 📞 **STILL NOT WORKING?**

### **Send me this debug info:**

```powershell
# Run this and send me the output:
python --version
pip --version
pwd
ls
python -c "import sys; print('\n'.join(sys.path))"
```

---

## ✅ **FINAL VERIFICATION**

### **Everything should work after running:**

```powershell
# 1. Navigate to project
cd C:\Users\hasan\Desktop\xauusd_ultimate_bot

# 2. Create __init__.py files
New-Item -Path "core\__init__.py" -ItemType File -Force
New-Item -Path "indicators\__init__.py" -ItemType File -Force
New-Item -Path "ml\__init__.py" -ItemType File -Force
New-Item -Path "utils\__init__.py" -ItemType File -Force
New-Item -Path "config\__init__.py" -ItemType File -Force

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run bot
python run_bot.py
```

**You should see:**
```
============================================================
🚀 XAUUSD ULTIMATE BOT
============================================================
✅ Bot initialized
📊 Symbol: XAUUSD
💰 Risk: 2.0%
```

---

**That's it! Your bot should now run!** 🚀
