from pathlib import Path
from contextlib import closing
import sqlite3
ROOT=Path(__file__).resolve().parent
def run(root=ROOT):
    db=root/'output/fin360_m4.sqlite'; statements=[s.strip() for s in (root/'sql/queries.sql').read_text().split(';') if s.strip()];result=[]
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as conn:
        for s in statements:
            cur=conn.execute(s);result.append(s+'\n'+' | '.join(x[0] for x in cur.description)+'\n'+'\n'.join(' | '.join(str(v) for v in row) for row in cur.fetchall()))
    text='\n\n'.join(result);(root/'output/sql_results.txt').write_text(text,encoding='utf-8');print(f'PASS: {len(statements)} SQL reports');return result
if __name__=='__main__':run()
