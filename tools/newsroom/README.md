# Newsroom toolkit

Scripts used to build stories, Facebook cards and reels for The Melbourne Indian.
They hold no secrets and no photo originals.

- `kit/check.py`: checks a story module (structure, EN/HI/PA parity, numbers match across languages).
- `kit/build.py`: turns checked modules plus a photo record into desk/site article objects.
- `kit/commons.py`: searches Wikimedia Commons and checks licences.
- `kit/card/`: 1080x1350 Facebook card renderer (Playwright).
- `kit/reel/`: 1080x1920 reel renderer (Playwright + ffmpeg) with a generated audio bed.
- `queue_filter.py`: controls which desk-published stories reach the website.
- `kit/restore.sh`: restores the kit into a fresh workspace.

Fonts: Newsreader and Source Sans 3 (SIL Open Font License), installed by restore.sh.
