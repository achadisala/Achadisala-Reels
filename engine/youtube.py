"""Upload a video to the Achadisala YouTube channel (YouTube Data API v3, standard library only).
Usage:
  youtube.py upload --video f.mp4 --title T --desc-file d.txt [--tags a,b] [--srt en.srt] [--playlist "Daily Shorts" ...] [--privacy public]
  youtube.py check            # verify the credentials and print the channel name
Credentials: env YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, or the same keys in $STATE_DIR/youtube.json
(default /mnt/project-files/automation/state/youtube.json). Scope: https://www.googleapis.com/auth/youtube.force-ssl
Note: until Google approves the API project (audit), YouTube keeps API uploads private; publish them in YouTube Studio."""
import json, os, sys, uuid, argparse, urllib.request, urllib.parse, urllib.error
API = 'https://www.googleapis.com/youtube/v3'
UP = 'https://www.googleapis.com/upload/youtube/v3'

def creds():
    c = {k: os.environ.get(k) for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN')}
    if not all(c.values()):
        p = os.path.join(os.environ.get('STATE_DIR', '/mnt/project-files/automation/state'), 'youtube.json')
        if os.path.exists(p): c = {**json.load(open(p)), **{k: v for k, v in c.items() if v}}
    miss = [k for k in ('YT_CLIENT_ID', 'YT_CLIENT_SECRET', 'YT_REFRESH_TOKEN') if not c.get(k)]
    if miss: sys.exit('YT_NO_CREDENTIALS: missing ' + ', '.join(miss))
    return c

def req(method, url, data=None, headers=None, raw=False):
    r = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(r, timeout=600) as resp:
            body = resp.read()
            return resp if raw else (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        sys.exit(f'YT_HTTP_{e.code} {method} {url.split("?")[0]}: {e.read().decode(errors="replace")[:800]}')

_tok = None
def token():
    global _tok
    if not _tok:
        c = creds()
        d = urllib.parse.urlencode(dict(client_id=c['YT_CLIENT_ID'], client_secret=c['YT_CLIENT_SECRET'],
                                        refresh_token=c['YT_REFRESH_TOKEN'], grant_type='refresh_token')).encode()
        _tok = req('POST', 'https://oauth2.googleapis.com/token', d, {'Content-Type': 'application/x-www-form-urlencoded'})['access_token']
    return {'Authorization': 'Bearer ' + _tok}

def upload_video(path, title, desc, tags, privacy):
    meta = {'snippet': {'title': title[:100], 'description': desc[:4900], 'tags': tags, 'categoryId': '22',
                        'defaultLanguage': 'ml', 'defaultAudioLanguage': 'ml'},
            'status': {'privacyStatus': privacy, 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': False}}
    size = os.path.getsize(path)
    r = req('POST', f'{UP}/videos?uploadType=resumable&part=snippet,status', json.dumps(meta).encode(),
            {**token(), 'Content-Type': 'application/json; charset=UTF-8', 'X-Upload-Content-Type': 'video/mp4',
             'X-Upload-Content-Length': str(size)}, raw=True)
    loc = r.headers['Location']
    with open(path, 'rb') as f:
        v = req('PUT', loc, f.read(), {**token(), 'Content-Type': 'video/mp4', 'Content-Length': str(size)})
    return v

def upload_caption(video_id, srt, lang='en', name='English'):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' +
            json.dumps({'snippet': {'videoId': video_id, 'language': lang, 'name': name}}) +
            f'\r\n--{b}\r\nContent-Type: application/octet-stream\r\n\r\n').encode() + open(srt, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    return req('POST', f'{UP}/captions?uploadType=multipart&part=snippet', body, {**token(), 'Content-Type': f'multipart/related; boundary={b}'})

def playlists():
    out, page = {}, ''
    while True:
        r = req('GET', f'{API}/playlists?part=snippet&mine=true&maxResults=50' + (f'&pageToken={page}' if page else ''), headers=token())
        out.update({i['snippet']['title']: i['id'] for i in r.get('items', [])})
        page = r.get('nextPageToken')
        if not page: return out

def add_to_playlist(pid, video_id):
    return req('POST', f'{API}/playlistItems?part=snippet', json.dumps({'snippet': {'playlistId': pid,
               'resourceId': {'kind': 'youtube#video', 'videoId': video_id}}}).encode(), {**token(), 'Content-Type': 'application/json'})

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['upload', 'check'])
    ap.add_argument('--video'); ap.add_argument('--title'); ap.add_argument('--desc-file'); ap.add_argument('--tags', default='')
    ap.add_argument('--srt'); ap.add_argument('--playlist', action='append', default=[]); ap.add_argument('--privacy', default='public')
    a = ap.parse_args()
    if a.cmd == 'check':
        r = req('GET', f'{API}/channels?part=snippet&mine=true', headers=token())
        print('YT_CHANNEL=' + r['items'][0]['snippet']['title'] if r.get('items') else 'YT_NO_CHANNEL'); sys.exit(0)
    v = upload_video(a.video, a.title, open(a.desc_file, encoding='utf-8').read(), [t for t in a.tags.split(',') if t], a.privacy)
    vid = v['id']; print(f'YT_VIDEO_ID={vid}'); print(f'YT_URL=https://youtube.com/shorts/{vid}')
    print('YT_PRIVACY=' + v.get('status', {}).get('privacyStatus', '?'))
    if a.srt: upload_caption(vid, a.srt); print('YT_CAPTION=en')
    if a.playlist:
        pl = playlists()
        for want in a.playlist:
            pid = next((i for t, i in pl.items() if want.lower() in t.lower()), None)
            if pid: add_to_playlist(pid, vid); print(f'YT_PLAYLIST={want}')
            else: print(f'YT_PLAYLIST_NOT_FOUND={want}')
