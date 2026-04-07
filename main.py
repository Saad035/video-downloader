

import os
import sys
import shutil

try:
    import yt_dlp
except ImportError:
    print("pip install yt-dlp")
    sys.exit(1)



def get_formats(info):

    videos = []
    audios = []

    for f in info["formats"]:

        v = f.get("vcodec")
        a = f.get("acodec")

        if v != "none":

            videos.append({
                "id": f["format_id"],
                "res": f.get("resolution"),
                "fps": f.get("fps"),
                "ext": f.get("ext"),
                "height": f.get("height") or 0
            })

        elif a != "none":

            audios.append({
                "id": f["format_id"],
                "abr": f.get("abr"),
                "ext": f.get("ext")
            })

    videos.sort(key=lambda x: x["height"], reverse=True)
    audios.sort(key=lambda x: x["abr"] or 0, reverse=True)

    return videos, audios



def progress(d):

    if d["status"] == "downloading":

        total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
        done = d.get("downloaded_bytes", 0)

        percent = (done / total * 100) if total else 0

        bar = int(percent / 5)

        print(f"\r[{'█'*bar}{'░'*(20-bar)}] {percent:.1f}%", end="")

    elif d["status"] == "finished":

        print("\r[████████████████████] 100% ✓")



def main():

    print("""
╔══════════════════════════╗
║      Video downloader    ║
╚══════════════════════════╝
""")

    url = input("ضع الرابط: ").strip()

    if not url.startswith("http"):
        print("رابط غير صحيح")
        return

    ydl = yt_dlp.YoutubeDL({"quiet": True})

    print("\nجاري تحليل الفيديو...")

    info = ydl.extract_info(url, download=False)

    print("\nالعنوان:", info["title"])
    print()

    videos, audios = get_formats(info)

    print("جودات الفيديو:\n")

    i = 1

    for v in videos:

        fps = f"{v['fps']}fps" if v["fps"] else ""

        print(f"{i}. {v['res']} {fps} {v['ext']}")

        i += 1

    print("\nجودات الصوت:\n")

    for a in audios:

        abr = f"{a['abr']}kbps" if a["abr"] else ""

        print(f"{i}. AUDIO {abr} {a['ext']}")

        i += 1

    choice = int(input("\nاختر رقم الجودة: "))

    audio_only = choice > len(videos)

    if audio_only:

        fmt = audios[choice - len(videos) - 1]["id"]

    else:

        fmt = videos[choice - 1]["id"]

    ffmpeg = shutil.which("ffmpeg") is not None

    if audio_only:

        format_string = fmt

    else:

        if ffmpeg:
            format_string = f"{fmt}+bestaudio"
        else:
            format_string = fmt
            print("⚠ ffmpeg غير موجود — لن يتم دمج الصوت")

    out = os.path.join(os.path.expanduser("~"), "Downloads")

    opts = {
        "format": format_string,
        "outtmpl": os.path.join(out, "%(title)s.%(ext)s"),
        "progress_hooks": [progress],
        "concurrent_fragment_downloads": 5
    }

    if ffmpeg:
        opts["merge_output_format"] = "mp4"

    print("\nجاري التنزيل...\n")

    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    print("\nتم التنزيل ✓")


if __name__ == "__main__":
    main()
