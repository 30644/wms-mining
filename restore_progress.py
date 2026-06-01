"""
从 Claude 会话恢复5月31号代码。
策略: 每个文件 = 最后一次 Write(完整内容) + 后续 Edit 按序应用。
无 Write 的文件跳过(无法准确恢复增量编辑)。
"""
import json, os, sys

SESSION = r"c:\Users\zhu\.claude\projects\c--Users-zhu-Desktop-python\ef7ff31d-ac1c-44be-8686-ed3531c6e509.jsonl"
ROOT = r"c:\Users\zhu\Desktop\python\warehouse-management-system"
D_ALIASES = [
    r"d:\矿山智能仓储\warehouse-management-system",
    r"D:\矿山智能仓储\warehouse-management-system",
]

def resolve(fp):
    low = fp.lower()
    for alias in D_ALIASES:
        if low.startswith(alias.lower()):
            rel = fp[len(alias):].lstrip("\\")
            return os.path.join(ROOT, rel)
    if low.startswith(ROOT.lower()):
        return fp
    return None

# ========== Parse ==========
# file_ops[resolved_path] = [(op, data, seq_id), ...]
file_ops = {}
seq = 0
print("Parsing...")
with open(SESSION, encoding='utf-8') as f:
    for line in f:
        seq += 1
        if seq % 100000 == 0:
            print(f"  {seq} lines...")
        try:
            d = json.loads(line)
        except:
            continue
        for c in (d.get('message', {}).get('content') or []):
            if not isinstance(c, dict) or c.get('type') != 'tool_use':
                continue
            name = c.get('name', '')
            inp = c.get('input', {})
            fp = inp.get('file_path', '')
            if not fp or 'warehouse' not in fp.lower():
                continue
            rp = resolve(fp)
            if not rp:
                continue
            if name == 'Write':
                file_ops.setdefault(rp, []).append(('W', inp.get('content', ''), seq))
            elif name == 'Edit':
                file_ops.setdefault(rp, []).append(('E', {
                    'old': inp.get('old_string', ''),
                    'new': inp.get('new_string', ''),
                    'ra': inp.get('replace_all', False),
                }, seq))

print(f"Files: {len(file_ops)}")

# ========== Restore ==========
restored, skipped, failed = 0, 0, 0

for fp in sorted(file_ops):
    ops = file_ops[fp]
    writes = [(i, data, s) for i, (t, data, s) in enumerate(ops) if t == 'W']
    edits  = [(i, data, s) for i, (t, data, s) in enumerate(ops) if t == 'E']

    if not writes:
        skipped += 1
        continue

    # Take LAST Write's content as base
    last_w_idx, content, last_w_seq = writes[-1]

    # Apply Edits that happen AFTER last Write
    post_edits = [e for e in edits if e[2] > last_w_seq]
    errors = 0
    for ei, edata, eseq in post_edits:
        if edata['ra']:
            content = content.replace(edata['old'], edata['new'])
        else:
            if edata['old'] in content:
                content = content.replace(edata['old'], edata['new'], 1)
            else:
                errors += 1

    if errors:
        print(f"  WARN {os.path.relpath(fp, ROOT)}: {errors}/{len(post_edits)} failed")

    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(content)
    restored += 1

print(f"\nRestored: {restored}  Skipped (no Write): {skipped}  Failed: {failed}")
