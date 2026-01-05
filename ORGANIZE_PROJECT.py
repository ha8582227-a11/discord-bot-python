"""
ORGANIZE_PROJECT.py
====================
This script will automatically organize all your files into the correct folders
and create all necessary __init__.py files.

Just run: python ORGANIZE_PROJECT.py
"""

import os
import shutil

print("=" * 60)
print("  AUTO-ORGANIZING XAUUSD ULTIMATE BOT")
print("=" * 60)
print()

# Define file organization
file_organization = {
    'core': [
        'main_orchestrator.py',
        'mt5_auto_trader.py',
        'risk_manager.py',
        'ultimate_sweep_detector.py',
        'advanced_confidence_calculator.py'
    ],
    'indicators': [
        'advanced_liquidity_detector.py',
        'amd_cycle_detector.py',
        'correlation_analyzer.py',
        'egarch_predictor.py',
        'garch_volatility_predictor.py',
        'ict_macro_analyzer.py',
        'market_microstructure_analyzer.py',
        'trade_intensity_analyzer.py',
        'volatility_filter.py',
        'vwap_analyzer.py'
    ],
    'ml': [
        'ml_behavior_learner.py'
    ],
    'utils': [
        'logger.py',
        'news_calendar.py',
        'notifier.py',
        'performance_tracker.py'
    ],
    'config': [
        'settings.json'
    ]
}

# Step 1: Create folders
print("Step 1: Creating folders...")
folders = ['core', 'indicators', 'ml', 'utils', 'config', 'logs', 'data']
for folder in folders:
    if not os.path.exists(folder):
        os.makedirs(folder)
        print(f"  ✓ Created {folder}/")
    else:
        print(f"  ✓ {folder}/ already exists")

print()

# Step 2: Move files to correct folders
print("Step 2: Moving files to correct folders...")
for folder, files in file_organization.items():
    for filename in files:
        if os.path.exists(filename):
            destination = os.path.join(folder, filename)
            
            # If file already in destination, skip
            if os.path.exists(destination):
                print(f"  ✓ {filename} already in {folder}/")
            else:
                shutil.move(filename, destination)
                print(f"  ✓ Moved {filename} → {folder}/")
        else:
            print(f"  ✗ {filename} not found (skipping)")

print()

# Step 3: Create __init__.py files
print("Step 3: Creating __init__.py files...")
init_folders = ['core', 'indicators', 'ml', 'utils', 'config']
for folder in init_folders:
    init_file = os.path.join(folder, '__init__.py')
    if not os.path.exists(init_file):
        with open(init_file, 'w') as f:
            f.write('')  # Empty file
        print(f"  ✓ Created {folder}/__init__.py")
    else:
        print(f"  ✓ {folder}/__init__.py already exists")

print()

# Step 4: Verify structure
print("Step 4: Verifying structure...")
print()
print("Your project structure:")
print("xauusd_ultimate_bot/")
print("├── core/")
for f in file_organization['core']:
    path = os.path.join('core', f)
    if os.path.exists(path):
        print(f"│   ✓ {f}")
    else:
        print(f"│   ✗ {f} MISSING!")

print("├── indicators/")
for f in file_organization['indicators']:
    path = os.path.join('indicators', f)
    if os.path.exists(path):
        print(f"│   ✓ {f}")
    else:
        print(f"│   ✗ {f} MISSING!")

print("├── ml/")
for f in file_organization['ml']:
    path = os.path.join('ml', f)
    if os.path.exists(path):
        print(f"│   ✓ {f}")
    else:
        print(f"│   ✗ {f} MISSING!")

print("├── utils/")
for f in file_organization['utils']:
    path = os.path.join('utils', f)
    if os.path.exists(path):
        print(f"│   ✓ {f}")
    else:
        print(f"│   ✗ {f} MISSING!")

print()
print("=" * 60)
print("  ORGANIZATION COMPLETE!")
print("=" * 60)
print()
print("Now run: python run_bot.py")
print()
