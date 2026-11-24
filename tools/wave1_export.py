from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json
import sys

ROOT = Path('/home/ubuntu/art_src')
CHAR_SRC = ROOT / 'chars'
CG_SRC = ROOT / 'cg'
CHAR_DST = Path('/home/ubuntu/shiorally/assets/chars')
CG_DST = Path('/home/ubuntu/shiorally/assets/cg')
EXPRESSIONS = ['normal', 'smile', 'sad', 'worried', 'shy', 'focus']
OUTFITS = ['uniform', 'sport']
CHARS = ['mio', 'megumi', 'kotoko', 'honoka']
RESAMPLE = Image.Resampling.LANCZOS
FONT_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def names_for(char):
    return [f'{char}_{outfit}_{expr}' for outfit in OUTFITS for expr in EXPRESSIONS]


def visible_bbox(im):
    a = im.getchannel('A')
    box = a.point(lambda p: 255 if p >= 16 else 0).getbbox()
    if box is None:
        raise ValueError('Empty sprite')
    x0, y0, x1, y1 = box
    return (max(0, x0 - 3), max(0, y0 - 3), min(im.width, x1 + 3), min(im.height, y1 + 3))


def make_contact():
    font = ImageFont.truetype(FONT_PATH, 17)
    for char in CHARS:
        available = [n for n in names_for(char) if (CHAR_SRC / f'{n}.png').exists()]
        if not available:
            print(f'contact skipped: {char} (no sprites)')
            continue
        sheet = Image.new('RGB', (2700, 1740), (220, 225, 230))
        draw = ImageDraw.Draw(sheet)
        for idx, name in enumerate(available):
            im = Image.open(CHAR_SRC / f'{name}.png').convert('RGBA')
            thumb = im.copy()
            thumb.thumbnail((300, 570), RESAMPLE)
            x = 450 + idx % 6 * 300 + (300 - thumb.width) // 2
            y = idx // 6 * 600
            bg = Image.new('RGBA', thumb.size, (220, 225, 230, 255))
            bg.alpha_composite(thumb)
            sheet.paste(bg.convert('RGB'), (x, y))
            label = name.replace(f'{char}_', '')
            draw.text((450 + idx % 6 * 300 + 10, y + 574), label, fill=(35, 45, 60), font=font)
        cgs = [p for p in [f'cg_{char}_r', f'cg_{char}_f', f'cg_{char}_d'] if (CG_SRC / f'{p}.png').exists()]
        for i, name in enumerate(cgs):
            im = Image.open(CG_SRC / f'{name}.png').convert('RGB')
            im.thumbnail((880, 495), RESAMPLE)
            x = i * 900 + (900 - im.width) // 2
            sheet.paste(im, (x, 1205))
            draw.text((i * 900 + 12, 1712), name, fill=(35, 45, 60), font=font)
        out = ROOT / f'{char}_contact_sheet.jpg'
        sheet.save(out, quality=94)
        print('contact:', out, 'sprites', len(available), 'cgs', len(cgs))


def export():
    CHAR_DST.mkdir(parents=True, exist_ok=True)
    CG_DST.mkdir(parents=True, exist_ok=True)
    manifest = []
    for char in CHARS:
        for name in names_for(char):
            src = CHAR_SRC / f'{name}.png'
            if not src.exists():
                continue
            im = Image.open(src).convert('RGBA')
            box = visible_bbox(im)
            im = im.crop(box)
            target = (round(im.width * 1400 / im.height), 1400)
            im = im.resize(target, RESAMPLE)
            path = CHAR_DST / f'{name}.webp'
            im.save(path, 'WEBP', quality=90, method=6, exact=True)
            reopened = Image.open(path)
            assert reopened.height == 1400 and reopened.mode == 'RGBA'
            assert reopened.getchannel('A').getextrema()[0] == 0
            manifest.append({'path': str(path), 'size': target, 'source_bbox': box, 'alpha': True})
        face_src = CHAR_SRC / f'{char}_uniform_normal.png'
        if face_src.exists():
            face = Image.open(face_src).convert('RGBA')
            box = visible_bbox(face)
            side = int((box[3] - box[1]) * 0.30)
            cx = (box[0] + box[2]) // 2
            x0 = max(0, cx - side // 2)
            y0 = max(0, box[1] - int(side * 0.02))
            face = face.crop((x0, y0, x0 + side, y0 + side)).resize((256, 256), RESAMPLE)
            face_path = CHAR_DST / f'{char}_face.webp'
            face.save(face_path, 'WEBP', quality=90, method=6, exact=True)
            manifest.append({'path': str(face_path), 'size': [256, 256], 'alpha': True})
        for suffix in ['r', 'f', 'd']:
            src = CG_SRC / f'cg_{char}_{suffix}.png'
            if not src.exists():
                continue
            im = Image.open(src).convert('RGB')
            if im.width * 9 != im.height * 16:
                im = im.resize((1600, 900), RESAMPLE)
            path = CG_DST / f'cg_{char}_{suffix}.webp'
            im.save(path, 'WEBP', quality=86, method=6)
            manifest.append({'path': str(path), 'size': [1600, 900], 'alpha': False})
    (ROOT / 'wave1_export_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    for item in manifest:
        print(item)


if __name__ == '__main__':
    make_contact()
    if '--export' in sys.argv:
        export()
