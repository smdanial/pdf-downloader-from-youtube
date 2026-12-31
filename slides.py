#!/usr/bin/env python3
"""Download the Google Drive slides linked in a YouTube playlist's descriptions.

Usage:  python download_slides.py "PLAYLIST_URL" [output_folder]
"""
import re
import sys
from pathlib import Path

import gdown
import yt_dlp

# Matches Drive files/folders and Google Slides/Docs/Sheets links
LINK_RE = re.compile(
    r"https?://(?:drive|docs)\.google\.com/"
    r"(?:(?:u/\d+/)?(?:a/[^/\s]+/)?)"
    r"(?:"
    r"(?P<file>file/(?:u/\d+/)?d/|open\?id=|uc\?(?:export=\w+&)?id=)"
    r"|(?P<folder>drive/(?:u/\d+/)?(?:mobile/)?folders/|folderview\?id=)"
    r"|(?P<doc>(?:presentation|document|spreadsheets)/(?:u/\d+/)?d/)"
    r")"
    r"(?P<id>[\w-]{15,})"
)


def find_links(text):
    """Return unique (kind, id) pairs found in a description."""
    found = []
    for m in LINK_RE.finditer(text or ""):
        if m.group("folder"):
            kind = "folder"
        elif m.group("doc"):
            kind = m.group("doc").split("/")[0]
        else:
            kind = "file"
        item = (kind, m.group("id"))
        if item not in found:
            found.append(item)
    return found


def safe_name(title):
    return re.sub(r'[\\/:*?"<>|\n\r\t]+', " ", title).strip()[:100] or "video"


def download(kind, file_id, folder):
    target = f"{folder}/"  # trailing slash keeps the original file name
    if kind == "file":
        return gdown.download(id=file_id, output=target, quiet=False)
    if kind == "folder":
        return gdown.download_folder(id=file_id, output=str(folder), quiet=False)
    # Native Google files have to be exported; save them as PDF
    if kind == "presentation":
        url = f"https://docs.google.com/presentation/d/{file_id}/export/pdf"
    else:
        url = f"https://docs.google.com/{kind}/d/{file_id}/export?format=pdf"
    return gdown.download(url=url, output=target, quiet=False)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)

    out = Path(sys.argv[2] if len(sys.argv) > 2 else "slides")
    out.mkdir(parents=True, exist_ok=True)

    done_file = out / ".done.txt"
    done = set(done_file.read_text().split()) if done_file.exists() else set()
    problems = []

    options = {"quiet": True, "extract_flat": "in_playlist"}
    with yt_dlp.YoutubeDL(options) as ydl:
        playlist = ydl.extract_info(sys.argv[1], download=False)
        entries = list(playlist.get("entries") or [])
        if not entries:
            sys.exit("No videos found. Check that the link is a playlist URL.")
        print(f"Found {len(entries)} videos")

        for number, entry in enumerate(entries, 1):
            title = entry.get("title") or entry["id"]
            print(f"\n[{number}/{len(entries)}] {title}")
            try:
                video = ydl.extract_info(entry["url"], download=False, process=False)
            except Exception as error:
                problems.append(f"{number}. {title}: could not read video ({error})")
                continue

            links = find_links(video.get("description"))
            if not links:
                problems.append(f"{number}. {title}: no Drive link ({entry['url']})")
                continue

            folder = out / f"{number:02d} - {safe_name(title)}"
            for kind, file_id in links:
                key = f"{entry['id']}:{file_id}"
                if key in done:
                    print("  already downloaded, skipping")
                    continue
                folder.mkdir(exist_ok=True)
                try:
                    if not download(kind, file_id, folder):
                        raise RuntimeError("download failed")
                except Exception as error:
                    problems.append(
                        f"{number}. {title}: {kind} {file_id} failed "
                        f"({str(error).strip()[:200]})"
                    )
                    continue
                done.add(key)
                with done_file.open("a") as f:
                    f.write(key + "\n")

    report = out / "problems.txt"
    if problems:
        report.write_text("\n".join(problems) + "\n", encoding="utf-8")
        print(f"\nFinished with {len(problems)} problem(s). See {report}")
    else:
        report.unlink(missing_ok=True)
        print("\nFinished. Everything downloaded.")


if __name__ == "__main__":
    main()