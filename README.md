# Achadisala Reels

Daily Instagram reels for അച്ചടിശാല, പാരിപ്പള്ളി. Videos in `reels/` are public so Instagram can fetch them.

- `queue/` — upcoming reel topics (one JSON per day, posted in file-name order)
- `engine/daily.sh` — renders the next unposted topic into `reels/`
- `posted.txt` — topics already posted

## YouTube Shorts
- `engine/slot.sh youtube` uploads today's morning reel to youtube.com/@achadisala as a Short, with English subtitles, title, description and playlists. Mark it after: `bash engine/slot.sh mark 'yt:DATE:TOPIC'`.
- `engine/subs.py` builds the English `.srt` from a reel spec; `engine/en.json` holds the Malayalam → English lines. Add lines there for every new queue topic (subs.py stops and lists any missing).
- `engine/youtube.py` talks to the YouTube Data API (standard library only). Credentials: `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` as environment variables or in `$STATE_DIR/youtube.json`. `python3 engine/youtube.py check` tests them.
- Until Google approves the API project (audit), YouTube keeps API uploads private: publish them in YouTube Studio.
