import os
import re

def replace_in_files(directory):
    valid_exts = {'.js', '.jsx', '.css', '.html', '.md', '.json', '.py', '.env', '.example', '.txt', '.sql'}
    skip_dirs = {'.git', 'node_modules', 'venv', 'dist', '__pycache__', '.vscode', '.idea', '.github'}

    # Case insensitive replacements
    patterns = [
        r'civic-pulse',
        r'civic pulse',
        r'civicpulse'
    ]

    count = 0
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in skip_dirs]

        for file in files:
            ext = os.path.splitext(file)[1]
            if ext in valid_exts or file.startswith('.env') or file in ['Makefile', 'Dockerfile']:
                filepath = os.path.join(root, file)
                if file == 'rename.py':
                    continue
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    original = content
                    
                    def replacer(match):
                        matched_str = match.group(0)
                        if matched_str.islower():
                            return 'civigo'
                        elif matched_str.isupper():
                            return 'CIVIGO'
                        else:
                            return 'CiviGo'

                    for pat in patterns:
                        content = re.sub(pat, replacer, content, flags=re.IGNORECASE)
                    
                    if content != original:
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(content)
                        count += 1
                        print(f"Updated {filepath}")
                except Exception as e:
                    print(f"Error processing {filepath}: {e}")
                    
    print(f"Total files updated: {count}")

if __name__ == '__main__':
    replace_in_files(r'D:\Civic-Pulse')
