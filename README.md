# YouTube Playlist Slide Downloader

A small Python script that downloads lecture slides in bulk. It goes through a YouTube playlist, finds the Google Drive links in each video's description and saves the files, sorted by video.

## Features

- Processes a whole playlist with one command
- Supports Drive files, Drive folders and Google Slides, Docs and Sheets links
- Saves Google Slides, Docs and Sheets as PDF
- Creates a numbered folder for each video
- Skips files that are already downloaded when you run it again
- Lists anything that failed in `problems.txt`

## Requirements

- Python 3.11 or newer
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) to read the playlist
- [gdown](https://github.com/wkentaro/gdown) to download from Google Drive

## Installation

```bash
git clone https://github.com/smdanial/youtube-slide-downloader.git
cd youtube-slide-downloader
python3 -m venv venv
source venv/bin/activate
pip install -U yt-dlp gdown
```

On Windows, use `python -m venv venv` and then `venv\Scripts\activate`.

On Ubuntu, if creating the virtual environment fails, run `sudo apt install python3-venv` first.

## Usage

```bash
python download_slides.py "PLAYLIST_URL"
```

To save into a different folder:

```bash
python download_slides.py "PLAYLIST_URL" my-slides
```

Keep the quotes around the URL. In a new terminal, activate the virtual environment again before running the script.

## Output

```
slides/
├── 01 - First video title/
│   └── lecture-1.pdf
├── 02 - Second video title/
│   └── lecture-2.pptx
├── .done.txt       # record of finished downloads
└── problems.txt    # only created if something fails
```

If you delete downloaded files and want them again, delete `.done.txt` too.

## Troubleshooting

| Problem | What to do |
|---|---|
| Permission denied | The file is private. Open it in a browser signed in to an account that has access. |
| Too many users have viewed or downloaded the file | Google's temporary limit. Try again later. |
| No Drive link | The description has no direct Drive link. Shortened links (such as bit.ly) are not detected. |
| Videos cannot be read | Update yt-dlp with `pip install -U yt-dlp`. |

## Disclaimer

For personal study use. Slides belong to their original authors, so do not re-upload or share them without permission.
