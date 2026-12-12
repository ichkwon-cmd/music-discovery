import csv
from manager import db,ROOT
with db() as c:
    for path in sorted((ROOT/'data').glob('*.csv')):
        with path.open(encoding='utf-8-sig',newline='') as f:
            rows=[(path.stem,r['artist'],r['title']) for r in csv.DictReader(f)]
        c.executemany('INSERT OR IGNORE INTO tracks(post,artist,title) VALUES(?,?,?)',rows)
        print(path.stem,len(rows))
