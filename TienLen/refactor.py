import os, shutil, re

# Danh sách file chung
common_files = ['deck.py', 'card.py', 'ui.py', 'animation.py', 'settings.py', 'save.py']
# Danh sách file của Tiến Lên
tienlen_files = ['game.py', 'rules.py', 'ai.py', 'main.py']

os.makedirs('common', exist_ok=True)
os.makedirs('tienlen', exist_ok=True)
os.makedirs('xidach', exist_ok=True)

# Tạo __init__.py
for d in ['common', 'tienlen', 'xidach']:
    open(os.path.join(d, '__init__.py'), 'a').close()

# Di chuyển
for f in common_files:
    if os.path.exists(f): shutil.move(f, os.path.join('common', f))

for f in tienlen_files:
    if os.path.exists(f):
        target = 'main_tienlen.py' if f == 'main.py' else f
        shutil.move(f, os.path.join('tienlen', target))

# Danh sách module cần thay đổi
common_modules = [f.replace('.py', '') for f in common_files]
tienlen_modules = ['game', 'rules', 'ai']

def refactor_imports(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    for mod in common_modules:
        content = re.sub(rf'^import {mod}(\s|$)', f'from common import {mod}\\1', content, flags=re.MULTILINE)
    
    for mod in tienlen_modules:
        content = re.sub(rf'^import {mod}(\s|$)', f'from tienlen import {mod}\\1', content, flags=re.MULTILINE)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

# Quét và sửa import
for root, dirs, files in os.walk('.'):
    for f in files:
        if f.endswith('.py') and ('common' in root or 'tienlen' in root):
            refactor_imports(os.path.join(root, f))

print('Refactor thành công!')
