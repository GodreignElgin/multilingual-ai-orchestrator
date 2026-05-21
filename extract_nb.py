import json

try:
    with open('multiling_ai.ipynb', 'r', encoding='utf-8') as f:
        nb = json.load(f)

    with open('multiling_ai.py', 'w', encoding='utf-8') as f:
        for cell in nb.get('cells', []):
            if cell.get('cell_type') == 'code':
                f.write(''.join(cell.get('source', [])) + '\n\n')
except Exception as e:
    print(f"Error: {e}")
