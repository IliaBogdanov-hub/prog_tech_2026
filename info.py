import os.path
from unittest import result 
from PIL import Image
from datetime import datetime
from pymediainfo import MediaInfo
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from striprtf.striprtf import rtf_to_text
from pypdf import PdfReader
from bs4 import BeautifulSoup


def get_docx(path):
    doc = Document(path)
    props = doc.core_properties

    author = props.author
    title = props.title
    date_created = props.created
    date_modified = props.modified
    revision = props.revision
    last_modified_by = props.last_modified_by

    return {
        "author": author,
        "title": title,
        "date_created": date_created,
        "date_modified": date_modified,
        "revision": revision,
        "last_modified_by": last_modified_by
    }

get_docx.attr = ["author", "title", "date_created", "date_modified", "revision", "last_modified_by"]


def get_xlsx(path):
    wb = load_workbook(path, read_only=True)
    props = wb.properties

    creator = props.creator
    title = props.title
    created = props.created
    modified = props.modified
    revision = props.revision
    last_modified_by = props.lastModifiedBy

    wb.close()

    return {
        "author": creator,
        "title": title,
        "date_created": created,
        "date_modified": modified,
        "revision": revision,
        "last_modified_by": last_modified_by
    }

get_xlsx.attr = ["author", "title", "date_created", "date_modified", "revision", "last_modified_by"]

def get_pptx(path):
    prs = Presentation(path)
    props = prs.core_properties

    author = props.author
    title = props.title
    date_created = props.created
    date_modified = props.modified
    revision = props.revision
    last_modified_by = props.last_modified_by
    slide_count = len(prs.slides)

    return {
        "author": author,
        "title": title,
        "date_created": date_created,
        "date_modified": date_modified,
        "revision": revision,
        "last_modified_by": last_modified_by,
        "slide_count": slide_count
    }

get_pptx.attr = ["author", "title", "date_created", "date_modified", "revision", "last_modified_by", "slide_count"]

def get_png(path):
    with Image.open(path) as im:
        width, height = im.size
        mode = im.mode
        im_format = im.format
    return {
         'width': width,
         'height': height,
         'mode': mode,
         'format': im_format
    }

get_png.attr = ["width", "height", "mode", "format"]

def get_gif(path):
    with Image.open(path) as im:
        width, height = im.size
        mode = im.mode
        im_format = im.format
        frames = im.n_frames
        anim = im.is_animated
    return {
        "width": width,
        "height":  height,
        "mode": mode,
        "format": im_format,
        "frames": frames,
        "anim": anim
    }

get_gif.attr = ["width", "height", "mode", "format", "frames", "anim"]

def get_webp(path):
    with Image.open(path) as im:
        width, height = im.size
        mode = im.mode
        im_format = im.format
        frames = im.n_frames
        anim = im.is_animated
    return {
        "width": width,
        "height":  height,
        "mode": mode,
        "format": im_format,
        "frames": frames,
        "anim": anim
    }

get_webp.attr = ["width", "height", "mode", "format", "frames", "anim"]

def get_jpg(path):
    with Image.open(path) as im:
        width, height = im.size
        mode = im.mode
        im_format = im.format
    return {
        "width": width,
        "height":  height,
        "mode": mode,
        "format": im_format
    }

get_jpg.attr = ["width", "height", "mode", "format"]

def get_video(path):
    media = MediaInfo.parse(path)
    result = {}

    for track in media.tracks:
        if track.track_type == "General":
            result["format"] = track.format
            result["duration_ms"] = track.duration
            result["overall_bit_rate"] = track.overall_bit_rate

        elif track.track_type == "Video" and "width" not in result:
            result["width"] = track.width
            result["height"] = track.height
            result["fps"] = track.frame_rate
            result["video_codec"] = track.format
            result["frames"] = track.frame_count
            result["video_bit_rate"] = track.bit_rate
        elif track.track_type == "Audio" and "audio_codec" not in result:
            result["audio_codec"] = track.format
            result["audio_channels"] = track.channel_s
            result["sampling_rate"] = track.sampling_rate
            result["audio_bit_rate"] = track.bit_rate

    return result

get_video.attr = [ "format", "duration_ms", "overall_bit_rate", "width", "height", "fps", "video_codec", "frames", "video_bit_rate", "audio_codec", "audio_channels", "sampling_rate", "audio_bit_rate"]

get_mp4 = get_video
get_mkv = get_video
get_mov = get_video
get_avi = get_video
get_webm = get_video

def read_text_file(path):
    with open(path, "rb") as file:
        content = file.read()

    if content.startswith(b'\xef\xbb\xbf'):
        return content.decode("utf-8-sig"), "utf-8-sig"

    for encoding in ["utf-8", "cp1251"]:
        try:
            return content.decode(encoding), encoding
        except UnicodeDecodeError:
            pass

    return content.decode("utf-8", errors="replace"), "unknown"

def get_rtf(path):
    rtf_content, encoding = read_text_file(path)
    text = rtf_to_text(rtf_content)

    word_count = len(text.split())
    char_count = len(text)
    line_count = len(text.splitlines())

    return {
        "word_count": word_count,
        "char_count": char_count,
        "line_count": line_count
    }

get_rtf.attr = ["word_count", "char_count", "line_count"]

def get_txt(path):
    text, encoding = read_text_file(path)

    word_count = len(text.split())
    char_count = len(text)
    line_count = len(text.splitlines())

    return {
        "encoding": encoding,
        "word_count": word_count,
        "char_count": char_count,
        "line_count": line_count
    }

get_txt.attr = ["encoding", "word_count", "char_count", "line_count"]

def get_pdf(path):
    with open(path, "rb") as file:
        reader = PdfReader(file)
        metadata = reader.metadata

        return {
            "author": metadata.author if metadata else None,
            "date_created": metadata.creation_date if metadata else None,
            "date_modified": metadata.modification_date if metadata else None,
            "pages": len(reader.pages)
        }

get_pdf.attr = ["author", "date_created", "date_modified", "pages"]

def get_html(path):
    with open(path, "rb") as file:
        soup = BeautifulSoup(file, "html.parser")

    for element in soup(["script", "style", "noscript"]):
        element.decompose()

    title = soup.title.get_text(strip=True) if soup.title else None

    description_tag = soup.find("meta", attrs={"name": "description"})
    description = description_tag.get("content") if description_tag else None

    html_tag = soup.find("html")
    language = html_tag.get("lang") if html_tag else None

    text = soup.get_text(separator=" ", strip=True)

    return {
        "title": title or None,
        "description": description or None,
        "language": language or None,
        "word_count": len(text.split())
    }

get_html.attr = ["title", "description", "language", "word_count"]

def get_inf(path):
    return {}

get_inf.attr = []

def get_unknown(path):
    return {}

get_unknown.attr = []

def get_default(path):
    return {
         'size': os.path.getsize(path),
         'path': path,
         'ext': path.split(".")[-1].lower(),
         'mtime': datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M:%S'),
         'ctime': datetime.fromtimestamp(os.path.getctime(path)).strftime('%Y-%m-%d %H:%M:%S'),
    }

get_default.attr = ["size", "path", "ext", "ext", "mtime", "ctime"]
