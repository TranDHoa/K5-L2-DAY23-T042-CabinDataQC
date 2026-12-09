"""Ten synthetic fixtures; execute the original TODO-1 and flag definitions without other QC dependencies."""
import ast
import csv
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('muc_dich', 'du_lieu', 'thoi_han', 'rut_lai', 'lien_he', 'don_vi')

def consent(pid, **changes):
    return dict(person_id=pid, nguoi_tick='nguoi_tham_gia', trang_thai='hop_le',
                **{k: '1' for k in FIELDS}) | changes

def row(name, cid, pid='P001', source='real'):
    return dict(file=name + '.mp4', consent_id=cid, person_id=pid, source=source)

def load_rule(path):
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    names = {'flag', 'todo1_hoso_phieu'}
    defs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in defs} == names, 'Missing original functions'
    ns = {'FLAGS': []}
    exec(compile(ast.Module(body=defs, type_ignores=[]), str(path), 'exec'), ns)
    return ns

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', type=Path, default=ROOT/'src/kiem_cabin.py')
    ap.add_argument('--out', type=Path, default=ROOT/'ket-qua/test_todo1_results.csv')
    ap.add_argument('--update-report', action='store_true', help='Fill scan counts from local CAB-B01 in group report')
    args = ap.parse_args()
    ns = load_rule(args.source)
    forms = {'C1': consent('P001'), 'C2': consent('P002'),
             'C3': consent('P001', trang_thai='da_rut'), 'C4': consent('P001', rut_lai='0')}
    cases = [
        ('F01', 'Real thieu phieu', row('F01',''), 'thieu_phieu'),
        ('F02', 'Ma phieu khong ton tai', row('F02','CX'), 'phieu_khong_ton_tai'),
        ('F03', 'Phieu sai nguoi', row('F03','C2'), 'phieu_sai_nguoi'),
        ('F04', 'Phieu da rut', row('F04','C3'), 'phieu_khong_hop_le'),
        ('F05', 'Phieu thieu tick rut_lai', row('F05','C4'), 'phieu_khong_hop_le'),
        ('P01', 'Synth khong phieu', row('P01','',source='synth'), ''),
        ('P02', 'Real dung phieu C1', row('P02','C1'), ''),
        ('P03', 'Real P002 dung phieu C2', row('P03','C2','P002'), ''),
        ('P04', 'Clip khac cung nguoi dung C1', row('P04','C1'), ''),
        ('P05', 'Synthetic khong phieu', row('P05','',source='synthetic'), ''),
    ]
    results = []
    for tid, desc, manifest_row, expected in cases:
        ns['FLAGS'].clear()
        ns['todo1_hoso_phieu']({'manifest':[manifest_row], 'phieu':forms})
        flags = ns['FLAGS']
        actual = ';'.join(f['quy_tac'] for f in flags)
        ok = actual == expected and len(flags) == bool(expected) and all(f['doi_tuong']==manifest_row['file'] and f['phan']=='hoso' and f['vi_tri']=='consent_id' for f in flags)
        results.append(dict(test=tid, description=desc, expected_rule=expected, actual_rule=actual, expected_flags=int(bool(expected)), actual_flags=len(flags), result='PASS' if ok else 'FAIL'))
        print(f'{tid}: {results[-1]["result"]} ({len(flags)} flags)')
    for prefix in ('F','P'):
        subset = [c for c in cases if c[0].startswith(prefix)]
        ns['FLAGS'].clear()
        ns['todo1_hoso_phieu']({'manifest':[c[2] for c in subset], 'phieu':forms})
        from collections import Counter
        assert Counter((f['doi_tuong'],f['quy_tac']) for f in ns['FLAGS']) == Counter((c[2]['file'],c[3]) for c in subset if c[3]), f'Batch {prefix} mismatch'
        print(f'Batch {prefix}: {len(ns["FLAGS"])} flags')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0])); w.writeheader(); w.writerows(results)
    assert all(r['result']=='PASS' for r in results), 'Fixture mismatch'
    print('PASS 10/10; 5 wrong -> 5 flags; 5 valid -> 0 flags')
    if args.update_report:
        base = ROOT/'lo/CAB-B01'
        def read_csv(p):
            with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
        manifest = read_csv(base/'hoso/manifest.csv')
        frames = read_csv(base/'dms/frames.csv')
        coco = json.loads((base/'oms/instances_default.json').read_text(encoding='utf-8-sig'))
        counts = {'{{MANIFEST_COUNT}}':str(len(manifest)), '{{CLIP_COUNT}}':str(len({r['clip'] for r in frames})), '{{FRAME_COUNT}}':str(len(frames)), '{{IMAGE_COUNT}}':str(len(coco['images'])), '{{ANN_COUNT}}':str(len(coco['annotations']))}
        target = ROOT/'report/team/group_report.md'
        s=target.read_text(encoding='utf-8')
        for k,v in counts.items(): s=s.replace(k,v)
        target.write_text(s,encoding='utf-8')
        print('Actual scan counts:',counts)

if __name__=='__main__': main()
