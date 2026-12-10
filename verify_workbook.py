"""Verify default workbook cached results and formula structure; no Excel automation required."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET, posixpath, math
import pipeline
ROOT=Path(__file__).resolve().parent
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
def verify(root=ROOT):
    root=Path(root);p=root/'FIN360_Module4_Final_Master.xlsx';expected={r['metric']:r['value'] for r in pipeline.calculate(root)['summary']}
    with ZipFile(p) as z:
        work=ET.fromstring(z.read('xl/workbook.xml'));rels={x.attrib['Id']:x.attrib['Target'] for x in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))};data={};count=0;errors=[]
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():strings=[''.join(t.text or '' for t in si.findall('.//m:t',NS)) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for sh in work.findall('m:sheets/m:sheet',NS):
            target=rels[sh.attrib[R]];target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl',target));xml=ET.fromstring(z.read(target));cells={}
            for cell in xml.findall('.//m:c',NS):
                typ=cell.attrib.get('t');v=cell.find('m:v',NS);f=cell.find('m:f',NS);count+=f is not None
                if typ=='e':errors.append((sh.attrib['name'],cell.attrib['r']))
                if typ=='inlineStr':value=''.join(t.text or '' for t in cell.findall('.//m:t',NS))
                elif v is None:value=None
                elif typ=='s':value=strings[int(v.text)]
                elif typ in ('str','b'):value=v.text
                else:
                    try:value=float(v.text)
                    except (ValueError,TypeError):value=v.text
                cells[cell.attrib['r']]=value
            data[sh.attrib['name']]=cells
        if errors:raise ValueError(f'Workbook errors: {errors[:10]}')
        v=data['Validation'];rows=[i for i in range(2,1000) if 'A'+str(i) in v and v['A'+str(i)] is not None]
        assert len(rows)==90 and all(v.get('E'+str(i))=='PASS' and abs(float(v['B'+str(i)])-float(v['C'+str(i)]))<1e-6 for i in rows), 'Cached validation differs; do not claim reconciliation'
        d=data['Dashboard'];assert all(math.isclose(float(d['B'+str(i)]),expected[d['A'+str(i)]],abs_tol=1e-6,rel_tol=1e-8) for i in range(2,19)), 'Workbook default snapshot differs from current inputs'
        assert count==10970 and len(data)==18
    print(f'PASS: {len(data)} worksheets | {count} formulas | {len(rows)} cached comparisons | 0 stored formula errors');return len(rows)
if __name__=='__main__':verify()
