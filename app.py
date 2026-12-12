import csv,io,hmac
import streamlit as st
from manager import db,ROOT
from transfer import export_text,export_csv,search_links
st.set_page_config(page_title='Music Discovery',layout='wide')
st.title('Music Discovery · Playlist Manager')
st.caption('개인 감상 및 선곡 검수')
catalog={'008':'Ray Conniff','009':'Carpenters','010':'Kacey Musgraves','012':'Harry Belafonte','019':'Led Zeppelin','020':'Abbey Road','021':'Eva Cassidy','023':'Cécile McLorin Salvant','024':'ECM'}
post=st.selectbox('포스트 선택',list(catalog),index=8,format_func=lambda p:f'#{p} · {catalog[p]}')
try:
    password=st.secrets.get('ADMIN_PASSWORD','')
except Exception:
    password=''
if password:
    entered=st.sidebar.text_input('관리자 비밀번호',type='password')
    admin=hmac.compare_digest(entered.encode(),str(password).encode())
else:
    admin=False
st.sidebar.caption('관리자 모드' if admin else '읽기 전용 모드')
if not admin:
    path=ROOT/'ecm.csv' if post=='024' else ROOT/'data'/f'{post}.csv'
    with path.open(encoding='utf-8-sig',newline='') as f:
        candidates=[(r['artist'],r['title']) for r in csv.DictReader(f)]
    st.metric('선곡 후보',len(candidates))
    for i,(a,t) in enumerate(candidates,1):
        st.markdown(f'**{i}. {a} — {t}**')
        st.markdown(' · '.join(f'[{p}]({u})' for p,u in search_links(a,t).items()))
    st.stop()

file=st.file_uploader('artist,title CSV',type='csv')
if st.button('선곡 가져오기',disabled=not post):
    try:
        path=ROOT/'ecm.csv' if post=='024' else ROOT/'data'/f'{post}.csv'
        source=io.StringIO(file.getvalue().decode('utf-8-sig')) if file else open(path,encoding='utf-8-sig')
        with source: rows=[(post,r['artist'].strip(),r['title'].strip()) for r in csv.DictReader(source)]
        if not rows or any(not a or not t for _,a,t in rows): raise ValueError('빈 곡명 또는 아티스트')
        with db() as c: c.executemany('INSERT OR IGNORE INTO tracks(post,artist,title) VALUES(?,?,?)',rows)
        st.success('가져오기 완료')
    except Exception as e: st.error(str(e))
with db() as c:
    rows=c.execute('SELECT artist,title,rating,notes FROM tracks WHERE post=? ORDER BY rowid',(post,)).fetchall()
    links=dict(c.execute('SELECT platform,url FROM platform_links WHERE post=?',(post,)).fetchall())
st.metric('선곡 수',len(rows)); st.metric('평가 완료',sum(bool(r[2]) for r in rows))
selected=[(a,t) for a,t,r,n in rows if r!='exclude']
st.subheader('TuneMyMusic 이전용')
st.download_button('텍스트 선곡 목록',export_text(selected),f'{post}-tracks.txt')
st.download_button('CSV 선곡 목록',export_csv(selected).encode('utf-8-sig'),f'{post}-tracks.csv')
st.link_button('TuneMyMusic 열기','https://www.tunemymusic.com/')
st.caption('외부 서비스에서 가져오기 및 매칭을 직접 확인하세요.')
with st.expander('플랫폼별 실제 플레이리스트 URL'):
    with st.form('links'+post):
        values={p:st.text_input(p,links.get(p,'')) for p in ['YouTube Music','Spotify','Apple Music','FLO','Melon']}
        if st.form_submit_button('링크 저장'):
            if any(u and not u.startswith('https://') for u in values.values()): st.error('HTTPS 주소만 입력하세요')
            else:
                with db() as c: c.executemany('INSERT OR REPLACE INTO platform_links VALUES(?,?,?)',[(post,p,u) for p,u in values.items()])
                st.success('저장 완료')
for i,(a,t,r,n) in enumerate(rows):
    with st.expander(f'{i+1}. {a} — {t}'):
        for label,url in search_links(a,t).items(): st.markdown(f'[{label} 검색]({url})')
        options=['','liked','relisten','exclude']
        rating=st.selectbox('평가',options,index=options.index(r) if r in options else 0,key=f'r{post}-{i}',format_func=lambda x:{'':'미평가','liked':'좋음','relisten':'재감상','exclude':'제외'}[x])
        note=st.text_area('감상 메모',n,key=f'n{post}-{i}')
        if st.button('저장',key=f's{post}-{i}'):
            with db() as c: c.execute('UPDATE tracks SET rating=?,notes=? WHERE post=? AND artist=? AND title=?',(rating,note,post,a,t))
            st.rerun()
