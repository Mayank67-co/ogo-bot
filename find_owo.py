import os
import sys

# Reconfigure stdout to handle UTF-8/emojis
sys.stdout.reconfigure(encoding='utf-8')

def scan_emojis():
    workspace = r"c:\Users\pk276\Downloads\ogo bot\ogo bot"
    
    ignore_dirs = {".git", "__pycache__", "venv", ".gemini", "brain"}
    ignore_exts = {".pyc", ".db", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf"}
    
    matches = []
    
    for root, dirs, files in os.walk(workspace):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith(".")]
        
        for file in files:
            if file == "find_owo.py" or file == "scan_emojis.py":
                continue
            ext = os.path.splitext(file)[1].lower()
            if ext in ignore_exts:
                continue
            filepath = os.path.join(root, file)
            
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    for line_num, line in enumerate(f, 1):
                        if "🐾" in line or "⚡" in line or "owo" in line.lower():
                            matches.append((filepath, line_num, line.strip()))
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
                
    print(f"TOTAL MATCHES FOUND: {len(matches)}")
    for filepath, line_num, content in matches:
        rel_path = os.path.relpath(filepath, workspace)
        print(f"[{rel_path}:{line_num}] {content}")

if __name__ == "__main__":
    scan_emojis()
