import subprocess
import sys
import time
import os

def run_script(script_name):
    """Runs a Python script and waits for it to finish."""
    if not os.path.exists(script_name):
        print(f"❌ CRITICAL ERROR: Could not find {script_name}")
        sys.exit(1)
        
    print(f"\n{'='*60}")
    print(f"🚀 INITIATING: {script_name}")
    print(f"{'='*60}")
    
    try:
        # Run the script exactly as if you typed 'python script_name.py'
        result = subprocess.run([sys.executable, script_name], check=True)
        time.sleep(2) # Give the system a moment to save CSV files
    except subprocess.CalledProcessError:
        print(f"\n❌ FATAL ERROR: {script_name} crashed. Halting pipeline.")
        sys.exit(1)

def run_weekly_factory():
    print("🤖 STARTING AUTOMATED QUANT FACTORY 🤖\n")
    
    # STEP 1 & 2: The Analysis (Find the targets)
    run_script("Phase_1_Fundamentals.py")
    run_script("Phase_2_Momentum.py")
    
    # STEP 3: The Math (Calculate how many shares to buy)
    # Note: Ensure you set ACCOUNT_CAPITAL = 100000 inside Phase_3_Portfolio.py
    run_script("Phase_3_Portfolio.py")
    
    # STEP 4: The Execution (Log the fake trades)
    run_script("Phase_4_PaperBroker.py")
    
    # STEP 5: The Dashboard (Show me the money)
    run_script("Phase_5_PortfolioManager.py")
    
    print("\n" + "="*60)
    print("🏆 PIPELINE COMPLETE. ALL SYSTEMS GREEN. 🏆")
    print("="*60)

if __name__ == "__main__":
    run_weekly_factory()