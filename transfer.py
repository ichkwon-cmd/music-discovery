import csv, io
from urllib.parse import quote

def export_text(rows):
    return '\n'.join(f'{a} - {t}' for a,t in rows)+'\n'

def export_csv(rows):
    f=io.StringIO(); w=csv.writer(f); w.writerow(['Artist','Title']); w.writerows(rows); return f.getvalue()

def search_links(artist,title):
    q=quote(f'{artist} {title}')
    return {'YouTube Music':f'https://music.youtube.com/search?q={q}', 'Spotify':f'https://open.spotify.com/search/{q}', 'Apple Music':f'https://music.apple.com/kr/search?term={q}', 'FLO':f'https://www.music-flo.com/search/all?keyword={q}', 'Melon':f'https://www.melon.com/search/total/index.htm?q={q}'}
