#!/bin/bash
# Restore the newsroom toolkit after a workspace reset.
set -e
R=/home/claude/themelbourneindian-site
[ -d $R/.git ] || git clone -q https://github.com/Manat1234/themelbourneindian-site $R
mkdir -p /home/claude/kit /home/claude/dir /home/claude/tmi-sportimg/assets /home/claude/tmi-hero/data /home/claude/desk_snap
cp -rn $R/tools/newsroom/kit/. /home/claude/kit/
cp -n $R/tools/newsroom/queue_filter.py /home/claude/dir/queue_filter.py
# fonts for cards/reels (OFL): Newsreader from npm, Source Sans 3 from the system
mkdir -p /home/claude/kit/fonts /home/claude/kit/card/fonts
( cd /home/claude/kit/fonts && [ -d node_modules/@fontsource/newsreader ] || npm i -s @fontsource/newsreader@5.0.19 >/dev/null )
F=/home/claude/kit/fonts/node_modules/@fontsource/newsreader/files
cp -n $F/newsreader-latin-{500,600,700}-{normal,italic}.woff2 /home/claude/kit/card/fonts/
SS=$(fc-list | grep -o '^[^:]*SourceSans3\[wght\]\.ttf' | head -1)
[ -n "$SS" ] && cp -n "$SS" /home/claude/kit/card/fonts/SourceSans3.ttf || echo "WARN: Source Sans 3 not found; install it (pip fonts or Google Fonts zip) into kit/card/fonts/SourceSans3.ttf"
( cd $R && git pull -q ) && python3 /home/claude/kit/state/rebuild_state.py $R/data/site.json
echo "restored. Read index.html + data/site.json from the desk artifact into /home/claude/tmi-hero before publishing."
