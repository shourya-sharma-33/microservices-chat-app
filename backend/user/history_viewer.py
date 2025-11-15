#!/usr/bin/env python3
"""
Script to print terminal command history with their working directories.
This script reads bash history and attempts to determine command locations.
"""

import os
import subprocess
import re
from datetime import datetime
from pathlib import Path

def read_bash_history_with_locations():
    """
    Read bash history and attempt to extract commands with their locations.
    Note: Standard bash history doesn't store PWD by default.
    """
    home = os.path.expanduser("~")
    history_file = os.path.join(home, ".bash_history")
    
    print("=" * 80)
    print("BASH COMMAND HISTORY")
    print("=" * 80)
    print("\nNote: Standard bash history doesn't include working directories.")
    print("Commands are shown in chronological order:\n")
    
    try:
        with open(history_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            for i, line in enumerate(lines, 1):
                line = line.strip()
                if line:
                    print(f"{i:5d}  {line}")
    except FileNotFoundError:
        print(f"History file not found: {history_file}")
    except Exception as e:
        print(f"Error reading history: {e}")

def read_extended_history():
    """
    Read extended history file if it exists (custom implementations).
    Some setups store PWD alongside commands in custom history files.
    """
    home = os.path.expanduser("~")
    extended_files = [
        ".zsh_history_ext",  # Custom zsh extended history
        ".bash.log",          # Custom bash log with PWD
        ".bash_history_ext"   # Custom bash extended history
    ]
    
    print("\n" + "=" * 80)
    print("EXTENDED HISTORY (WITH LOCATIONS)")
    print("=" * 80)
    
    found = False
    for ext_file in extended_files:
        filepath = os.path.join(home, ext_file)
        if os.path.exists(filepath):
            found = True
            print(f"\nReading from: {ext_file}\n")
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                    for i, line in enumerate(lines, 1):
                        line = line.strip()
                        if line:
                            # Try to parse directory-aware history formats
                            # Format: command⋮directory
                            if '⋮' in line:
                                parts = line.split('⋮')
                                if len(parts) >= 2:
                                    cmd, pwd = parts[0], parts[1]
                                    print(f"{i:5d}  [{pwd}] {cmd}")
                            else:
                                print(f"{i:5d}  {line}")
            except Exception as e:
                print(f"Error reading {ext_file}: {e}")
    
    if not found:
        print("\nNo extended history files found.")
        print("To track commands with locations, add this to your ~/.bashrc or ~/.zshrc:")
        print("\n# For Bash:")
        print('export PROMPT_COMMAND=\'echo "$(date "+%Y-%m-%d %H:%M:%S") [$(pwd)] $(history 1)" >> ~/.bash.log\'')
        print("\n# For Zsh:")
        print('function zshaddhistory() {')
        print('  echo "${1%%$\'\\n\'}⋮${PWD}" >> ~/.zsh_history_ext')
        print('}')

def get_current_session_history():
    """
    Get command history from current terminal session using bash built-in.
    """
    print("\n" + "=" * 80)
    print("CURRENT SESSION HISTORY")
    print("=" * 80)
    print()
    
    try:
        # Use bash to get current session history
        cmd = 'bash -i -c "history"'
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True,
            timeout=5
        )
        
        if result.stdout:
            lines = result.stdout.strip().split('\n')
            for line in lines:
                print(line)
        else:
            print("No current session history available.")
            
    except subprocess.TimeoutExpired:
        print("Timeout while retrieving session history.")
    except Exception as e:
        print(f"Error getting session history: {e}")

def read_zsh_history():
    """
    Read zsh history file if it exists.
    """
    home = os.path.expanduser("~")
    zsh_history = os.path.join(home, ".zsh_history")
    
    if os.path.exists(zsh_history):
        print("\n" + "=" * 80)
        print("ZSH COMMAND HISTORY")
        print("=" * 80)
        print()
        
        try:
            with open(zsh_history, 'rb') as f:
                content = f.read().decode('utf-8', errors='ignore')
                # Zsh history format: : timestamp:duration;command
                lines = content.split('\n')
                count = 1
                for line in lines:
                    line = line.strip()
                    if line:
                        # Parse zsh extended history format
                        match = re.match(r': (\d+):\d+;(.+)', line)
                        if match:
                            timestamp = int(match.group(1))
                            command = match.group(2)
                            dt = datetime.fromtimestamp(timestamp)
                            print(f"{count:5d}  [{dt.strftime('%Y-%m-%d %H:%M:%S')}] {command}")
                        else:
                            print(f"{count:5d}  {line}")
                        count += 1
        except Exception as e:
            print(f"Error reading zsh history: {e}")

def main():
    """Main function to print all command history."""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "TERMINAL COMMAND HISTORY VIEWER" + " " * 27 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    # Read bash history
    read_bash_history_with_locations()
    
    # Read zsh history
    read_zsh_history()
    
    # Check for extended history files
    read_extended_history()
    
    # Get current session history
    # get_current_session_history()  # Uncomment if needed
    
    print("\n" + "=" * 80)
    print("SETUP INSTRUCTIONS FOR LOCATION TRACKING")
    print("=" * 80)
    print("\nTo enable location tracking in future sessions, add to ~/.bashrc:")
    print()
    print('# Track commands with working directory')
    print('export PROMPT_COMMAND=\'if [ "$(id -u)" -ne 0 ]; then ')
    print('  echo "$(date "+%Y-%m-%d.%H:%M:%S") [$(pwd)] $(history 1)" >> ~/.bash.log; ')
    print('fi\'')
    print()

if __name__ == "__main__":
    main()
