import argparse,csv,json,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def db():
    c=sqlite3.connect(ROOT/'music.db')
    c.execute('CREATE TABLE IF NOT EXISTS tracks (post TEXT, artist TEXT, title TEXT, video_id TEXT DEFAULT "", rating TEXT DEFAULT "", notes TEXT DEFAULT "", PRIMARY KEY(post,artist,title))')
    c.execute('CREATE TABLE IF NOT EXISTS playlists(post TEXT PRIMARY KEY, youtube_id TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS platform_links(post TEXT, platform TEXT, url TEXT, PRIMARY KEY(post,platform))')
    return c

def api():
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    scopes=['https://www.googleapis.com/auth/youtube.force-ssl']; token=ROOT/'token.json'
    creds=Credentials.from_authorized_user_file(str(token),scopes) if token.exists() else None
    if creds and creds.expired and creds.refresh_token: creds.refresh(Request())
    if not creds or not creds.valid: creds=InstalledAppFlow.from_client_secrets_file(str(ROOT/'client_secret.json'),scopes).run_local_server(port=0)
    token.write_text(creds.to_json()); return build('youtube','v3',credentials=creds)

def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['import','list','search','approve','rate','publish']); p.add_argument('post'); p.add_argument('--file'); p.add_argument('--artist'); p.add_argument('--title'); p.add_argument('--video'); p.add_argument('--rating',choices=['liked','relisten','exclude']); p.add_argument('--notes',default=''); p.add_argument('--confirm',action='store_true'); a=p.parse_args()
    with db() as c:
        if a.action=='import':
            with open(a.file,encoding='utf-8-sig',newline='') as f:
                c.executemany('INSERT OR IGNORE INTO tracks(post,artist,title) VALUES(?,?,?)',[(a.post,r['artist'],r['title']) for r in csv.DictReader(f)])
        elif a.action=='approve':
            if not a.video or not a.artist or not a.title: p.error('artist, title, video required')
            c.execute('UPDATE tracks SET video_id=? WHERE post=? AND artist=? AND title=?',(a.video,a.post,a.artist,a.title))
        elif a.action=='rate':
            c.execute('UPDATE tracks SET rating=?,notes=? WHERE post=? AND artist=? AND title=?',(a.rating,a.notes,a.post,a.artist,a.title))
        else:
            rows=c.execute('SELECT artist,title,video_id,rating,notes FROM tracks WHERE post=? ORDER BY rowid',(a.post,)).fetchall()
            if a.action=='list':
                for r in rows: print(*r,sep=' | ')
            elif a.action=='search':
                y=api()
                for artist,title,vid,_,_ in rows:
                    if vid: continue
                    items=y.search().list(part='snippet',q=f'{artist} {title}',type='video',videoCategoryId='10',maxResults=3).execute()['items']
                    print(json.dumps({'artist':artist,'title':title,'candidates':[{'id':i['id']['videoId'],'title':i['snippet']['title'],'channel':i['snippet']['channelTitle']} for i in items]},ensure_ascii=False))
            elif a.action=='publish':
                selected=list(dict.fromkeys(r[2] for r in rows if r[2] and r[3]!='exclude'))
                if not selected: p.error('No approved videos')
                if not a.confirm: print(f'Dry run: {len(selected)} approved videos'); return
                y=api(); existing=c.execute('SELECT youtube_id FROM playlists WHERE post=?',(a.post,)).fetchone()
                if existing: pid=existing[0]
                else:
                    pid=y.playlists().insert(part='snippet,status',body={'snippet':{'title':f'Music Discovery #{a.post} — Listening Queue'},'status':{'privacyStatus':'private'}}).execute()['id']; c.execute('INSERT INTO playlists VALUES(?,?)',(a.post,pid)); c.commit()
                seen=set(); page=None
                while True:
                    result=y.playlistItems().list(part='contentDetails',playlistId=pid,maxResults=50,pageToken=page).execute(); seen.update(i['contentDetails']['videoId'] for i in result['items']); page=result.get('nextPageToken')
                    if not page: break
                for vid in selected:
                    if vid not in seen: y.playlistItems().insert(part='snippet',body={'snippet':{'playlistId':pid,'resourceId':{'kind':'youtube#video','videoId':vid}}}).execute()
                print('https://music.youtube.com/playlist?list='+pid)
if __name__=='__main__': main()
