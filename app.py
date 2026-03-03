from flask import Flask, request, Response, send_from_directory
from PIL import Image, ImageDraw, ImageFont
import io
import time
import math
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
   app = Flask(__name__, static_folder=os.path.join(BASE_DIR, 'public'))

# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────

def hex_to_rgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c*2 for c in h)
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def draw_rounded_rect(draw, xy, radius, fill):
    x0, y0, x1, y1 = xy
    draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
    draw.rectangle([x0, y0 + radius, x1, y1 - radius], fill=fill)
    draw.ellipse([x0, y0, x0 + 2*radius, y0 + 2*radius], fill=fill)
    draw.ellipse([x1 - 2*radius, y0, x1, y0 + 2*radius], fill=fill)
    draw.ellipse([x0, y1 - 2*radius, x0 + 2*radius, y1], fill=fill)
    draw.ellipse([x1 - 2*radius, y1 - 2*radius, x1, y1], fill=fill)


def make_frame(remaining_ms, bg_color, digit_color, label_color, box_color, width=400, height=90):
    remaining = max(0, remaining_ms)
    days    = int(remaining // 86400000); remaining -= days    * 86400000
    hours   = int(remaining // 3600000);  remaining -= hours   * 3600000
    minutes = int(remaining // 60000);    remaining -= minutes * 60000
    seconds = int(remaining // 1000)

    units = [
        (str(days).zfill(2),    'DAYS'),
        (str(hours).zfill(2),   'HOURS'),
        (str(minutes).zfill(2), 'MINUTES'),
        (str(seconds).zfill(2), 'SECONDS'),
    ]

    img  = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    try:
        digit_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 34)
        label_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 9)
        sep_font   = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 28)
    except:
        digit_font = ImageFont.load_default(size=34)
        label_font = ImageFont.load_default(size=9)
        sep_font   = ImageFont.load_default(size=28)

    col_w     = width // 4
    box_h     = height - 22
    padding   = 8
    box_pad   = 10

    for i, (val, label) in enumerate(units):
        cx = i * col_w + col_w // 2

        # Box
        bx0 = i * col_w + box_pad
        bx1 = (i + 1) * col_w - box_pad
        draw_rounded_rect(draw, [bx0, padding, bx1, box_h], 6, box_color)

        # Digit
        bbox = draw.textbbox((0, 0), val, font=digit_font)
        tw   = bbox[2] - bbox[0]
        th   = bbox[3] - bbox[1]
        tx   = cx - tw // 2 - bbox[0]
        ty   = padding + (box_h - padding) // 2 - th // 2 - bbox[1]
        draw.text((tx, ty), val, font=digit_font, fill=digit_color)

        # Label
        lbbox = draw.textbbox((0, 0), label, font=label_font)
        lw    = lbbox[2] - lbbox[0]
        lx    = cx - lw // 2
        draw.text((lx, height - 14), label, font=label_font, fill=label_color)

    # Separators
    sep_positions = [col_w, col_w * 2, col_w * 3]
    for sx in sep_positions:
        sbbox = draw.textbbox((0, 0), ':', font=sep_font)
        sw    = sbbox[2] - sbbox[0]
        sh    = sbbox[3] - sbbox[1]
        sy    = padding + (box_h - padding) // 2 - sh // 2 - sbbox[1] - 2
        draw.text((sx - sw // 2, sy), ':', font=sep_font, fill=label_color)

    return img


# ─────────────────────────────────────────────
#  Routes
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory(os.path.join(BASE_DIR, 'public'), 'index.html')


@app.route('/timer.gif')
def timer_gif():
    """
    Generate animated GIF countdown.
    Query params:
      end      – Unix timestamp in ms (required)
      bg       – background hex color  (default: 0a0a0a)
      fg       – digit hex color       (default: ffffff)
      label    – label hex color       (default: 888888)
      box      – digit box hex color   (default: 1e1e1e)
      frames   – number of frames      (default: 61, max: 121)
    """
    end_ts  = request.args.get('end', type=int)
    bg      = request.args.get('bg',    '0a0a0a')
    fg      = request.args.get('fg',    'ffffff')
    label   = request.args.get('label', '888888')
    box     = request.args.get('box',   '1e1e1e')
    frames  = min(121, max(10, request.args.get('frames', 61, type=int)))
    width   = min(600, max(200, request.args.get('w', 400, type=int)))
    height  = min(150, max(60,  request.args.get('h', 90,  type=int)))

    if end_ts is None:
        return Response('Missing ?end= parameter (Unix ms timestamp)', status=400)

    try:
        bg_c     = hex_to_rgb(bg)
        digit_c  = hex_to_rgb(fg)
        label_c  = hex_to_rgb(label)
        box_c    = hex_to_rgb(box)
    except Exception:
        return Response('Invalid hex color', status=400)

    now_ms = int(time.time() * 1000)

    imgs = []
    for i in range(frames):
        remaining = end_ts - (now_ms + i * 1000)
        imgs.append(make_frame(remaining, bg_c, digit_c, label_c, box_c, width, height))

    buf = io.BytesIO()
    imgs[0].save(
        buf,
        format='GIF',
        save_all=True,
        append_images=imgs[1:],
        loop=0,
        duration=1000,   # ms per frame
        optimize=False,
    )
    buf.seek(0)

    return Response(
        buf.read(),
        mimetype='image/gif',
        headers={
            'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0',
            'Pragma':        'no-cache',
            'Expires':       '0',
        }
    )


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
