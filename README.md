# Music Discovery Playlist Manager v0.2.1
Private local-first listening and playlist curation. Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```
Import ECM sample under post 024 or upload artist,title CSV. Rate tracks, export TXT/CSV, use TuneMyMusic manually, review matches and save actual playlist URLs. Search URLs are not playlist URLs. Do not deploy publicly without authentication.
## YouTube API (pending OAuth)
Enable YouTube Data API v3, configure desktop OAuth and save client_secret.json locally. Never commit secrets or music.db.
Run manager.py with import 024 --file ecm.csv, list 024, search 024, approve 024 --artist "Pat Metheny" --title "Bright Size Life" --video VIDEO_ID, then publish 024 (dry run), publish 024 --confirm (private playlist, append only). Verify recording and music availability before approving. API quotas apply.
Spotify, Apple Music, domestic platforms and WordPress automated sync are not implemented. TuneMyMusic import compatibility and account transfer require real testing. Sample tracks are candidates, not verified recordings.
