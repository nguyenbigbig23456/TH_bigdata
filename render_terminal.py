import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

def get_font(size=15):
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

def render_terminal_png(title, command_line, output_text, save_path, max_lines=52, max_cols=112):
    font = get_font(15)
    font_title = get_font(13)

    # Prepare lines
    raw_lines = [f"hadoopuser@hadoop-master:~$ {command_line}"]
    for line in output_text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if len(line) <= max_cols:
            raw_lines.append(line)
        else:
            wrapped = textwrap.wrap(line, width=max_cols, replace_whitespace=False, drop_whitespace=False)
            raw_lines.extend(wrapped if wrapped else [""])

    if len(raw_lines) > max_lines:
        head = raw_lines[:18]
        tail = raw_lines[-(max_lines - 19):]
        raw_lines = head + ["... (output truncated for readability) ..."] + tail

    raw_lines.append("hadoopuser@hadoop-master:~$ ")

    char_w = 8.4
    line_h = 20
    pad_x = 18
    pad_y = 14
    header_h = 34

    width = int(max(920, min(1150, max((len(l) for l in raw_lines), default=80) * char_w + pad_x * 2)))
    height = header_h + pad_y * 2 + len(raw_lines) * line_h

    img = Image.new("RGB", (width, height), (12, 12, 12))
    draw = ImageDraw.Draw(img)

    # Top terminal title bar (Windows Terminal dark style)
    draw.rectangle([(0, 0), (width, header_h)], fill=(32, 32, 32))
    draw.rectangle([(10, 6), (340, header_h)], fill=(12, 12, 12))
    draw.text((22, 10), f"  {title}", fill=(230, 230, 230), font=font_title)

    # Window buttons on top right
    draw.text((width - 82, 9), "—   □   ×", fill=(180, 180, 180), font=font_title)

    y = header_h + pad_y
    for i, line in enumerate(raw_lines):
        if line.startswith("hadoopuser@hadoop-master:~$"):
            prompt = "hadoopuser@hadoop-master"
            rest = line[len(prompt):]
            draw.text((pad_x, y), prompt, fill=(22, 198, 12), font=font)
            draw.text((pad_x + int(len(prompt) * char_w), y), rest, fill=(242, 242, 242), font=font)
        elif "ERROR" in line or "Exception" in line or "Permission denied" in line or "LOI" in line or "FileNotFound" in line or "InvalidResourceRequest" in line:
            draw.text((pad_x, y), line, fill=(231, 72, 86), font=font)
        elif line.startswith("===") or line.startswith("-->") or "| OK" in line or "HEALTHY" in line or "Live datanodes" in line:
            draw.text((pad_x, y), line, fill=(97, 214, 214), font=font)
        elif line.startswith("+ "):
            draw.text((pad_x, y), line, fill=(249, 241, 165), font=font)
        else:
            draw.text((pad_x, y), line, fill=(215, 215, 215), font=font)
        y += line_h

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    img.save(save_path)
    print(f"Saved screenshot: {save_path} ({width}x{height})")
