import os

def check_and_fix_encoding():
    for root, dirs, files in os.walk('app'):
        for file in files:
            if file.endswith('.py'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Check for null bytes
                    if '\x00' in content:
                        print(f"❌ Found null bytes in: {filepath}")
                        # Remove null bytes
                        clean_content = content.replace('\x00', '')
                        with open(filepath, 'w', encoding='utf-8') as f:
                            f.write(clean_content)
                        print(f"✅ Cleaned: {filepath}")
                    else:
                        print(f"✅ Clean: {filepath}")
                        
                except Exception as e:
                    print(f"❌ Error reading {filepath}: {e}")

check_and_fix_encoding()