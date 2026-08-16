from pathlib import Path
import ast

root=Path(__file__).parent
files=list((root/'backend').rglob('*.py'))
errors=[]
for p in files:
    try:
        ast.parse(p.read_text(encoding='utf-8'))
    except Exception as e:
        errors.append((p,e))
print(f'Python syntax checked: {len(files)} files')
if errors:
    for p,e in errors: print('ERROR',p,e)
    raise SystemExit(1)
print('OK')
