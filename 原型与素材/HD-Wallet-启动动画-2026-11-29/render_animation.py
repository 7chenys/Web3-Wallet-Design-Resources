"""Render the review animation from the actual 2x Figma exports."""
from pathlib import Path
import base64
import json
import os
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get('WALLET_ANIMATION_TOOLS', r'D:\DevCache\hd-wallet-animation-tools'))
import imageio_ffmpeg

FPS = 60
DURATION = 7.5
COPY_START, COPY_DURATION = 1.0, 0.8
BUTTON_START, BUTTON_DURATION = 3.5, 0.6
W, H = 780, 1688
START = Image.open(ROOT / '13 启动.png').convert('RGBA')
COPY = Image.open(ROOT / '13b 启动 · 文案渐入.png').convert('RGBA')
END = Image.open(ROOT / '14 开始使用 HD Wallet.png').convert('RGBA')
assert START.size == COPY.size == END.size == (W, H)
assert ImageChops.difference(START.crop((0, 100, W, 650)), END.crop((0, 100, W, 650))).getbbox() is None


def ease_out(t):
    """CSS/Figma standard ease-out: cubic-bezier(0, 0, .58, 1)."""
    t = min(1., max(0., t))
    lo, hi = 0., 1.
    for _ in range(24):
        u = (lo + hi) / 2
        x = 3 * (1-u) * u*u * .58 + u*u*u
        if x < t:
            lo = u
        else:
            hi = u
    u = (lo + hi) / 2
    return 3 * (1-u) * u*u + u*u*u


def render(t):
    a = ease_out((t - COPY_START) / COPY_DURATION)
    b = ease_out((t - BUTTON_START) / BUTTON_DURATION)
    frame = Image.blend(START, COPY, a)
    if b > 0:
        actions = END.crop((0, 1280, W, 1616))
        actions.putalpha(actions.getchannel('A').point(lambda v: round(v * b)))
        layer = Image.new('RGBA', (W, H))
        layer.alpha_composite(actions, (0, 1280 + round(500 * (1-b))))
        frame = Image.alpha_composite(frame, layer)
        # Keep the system home indicator above the entering action layers.
        frame.paste(START.crop((256, 1648, 524, 1656)), (256, 1648))
        frame.putalpha(START.getchannel('A'))
    backdrop = Image.new('RGB', (W, H), '#F5F7FB')
    backdrop.paste(frame, mask=frame.getchannel('A'))
    return backdrop


def render_mp4():
    output = ROOT / 'HD-Wallet-启动动画.mp4'
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y',
               '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
               '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
               '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)]
    encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for i in range(round(DURATION * FPS)):
            encoder.stdin.write(render(i / FPS).tobytes())
    finally:
        encoder.stdin.close()
    if encoder.wait() != 0:
        raise RuntimeError('Video encoder failed')
    subprocess.run([ffmpeg, '-v', 'error', '-i', str(output), '-f', 'null', '-'], check=True)
    return output


def render_gif():
    # A shared palette keeps the logo and text stable between frames.
    palette = render(7).resize((390, 844), Image.Resampling.LANCZOS).quantize(colors=240)
    frames = [render(i / 20).resize((390, 844), Image.Resampling.LANCZOS)
              .quantize(palette=palette, dither=Image.Dither.NONE)
              for i in range(round(DURATION * 20))]
    frames[0].save(ROOT / 'HD-Wallet-启动动画.gif', save_all=True,
                   append_images=frames[1:], duration=50, loop=0, optimize=True, disposal=1)


def make_review():
    times = [0, 1.2, 1.8, 3.5, 3.65, 3.85, 4.1, 7.0]
    sheet = Image.new('RGB', (4 * 260, 2 * 620), '#E9EEF7')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 19)
    for idx, t in enumerate(times):
        x, y = idx % 4 * 260, idx // 4 * 620
        draw.text((x + 20, y + 15), f'{t:.2f} s', fill='#14213D', font=font)
        sheet.paste(render(t).resize((250, 541), Image.Resampling.LANCZOS), (x+5, y+55))
    sheet.save(ROOT / 'HD-Wallet-动画关键帧.png')
    render(7).save(ROOT / 'HD-Wallet-动画封面.png')


def make_player(video):
    # Embedded video makes this one HTML file portable and usable offline.
    data = base64.b64encode(video.read_bytes()).decode('ascii')
    poster = base64.b64encode((ROOT / 'HD-Wallet-动画封面.png').read_bytes()).decode('ascii')
    html = '''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>HD Wallet · 启动动画</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eaf0fa;color:#14213d;font:15px/1.6 system-ui,"Microsoft YaHei",sans-serif}
main{min-height:100svh;display:flex;align-items:center;justify-content:center;gap:64px;padding:28px}
.screen{line-height:0;max-width:calc(100vw - 40px);border-radius:28px;box-shadow:0 22px 70px #14213d1c;overflow:hidden;background:#f5f7fb}
video{display:block;height:min(86svh,844px);width:auto;max-width:100%;aspect-ratio:390/844;object-fit:contain}
aside{width:300px}h1{font-size:30px;margin:0 0 8px}p{color:#68758b;margin:0 0 24px}
ol{padding:0;list-style:none;display:grid;gap:16px}li{padding-bottom:14px;border-bottom:1px solid #d6deee}strong{display:block;color:#2457db;font-size:13px;font-variant-numeric:tabular-nums}
button{border:0;border-radius:12px;background:#2457db;color:white;padding:12px 24px;font:inherit;cursor:pointer;margin-top:12px}button:focus-visible{outline:3px solid #14213d;outline-offset:3px}
label{display:flex;gap:8px;align-items:center;margin-top:16px;color:#68758b}
@media(max-width:720px){main{gap:20px;flex-direction:column;padding:20px}aside{width:min(390px,100%)}video{height:min(76svh,844px)}ol{display:none}h1{font-size:22px}p{margin-bottom:10px}}
</style>
<main><div class="screen"><video id="animation" aria-label="HD Wallet 启动及创建导入入口动画" muted playsinline controls loop preload="auto" poster="data:image/png;base64,POSTER" src="data:video/mp4;base64,VIDEO"></video></div>
<aside><h1>HD Wallet</h1><p>启动 → 创建 / 导入钱包</p><ol><li><strong>0.0–1.0 s</strong>图标和名称先出现</li><li><strong>1.0–1.8 s</strong>标题与说明缓缓淡入</li><li><strong>3.5–4.1 s</strong>创建与导入按钮从底部滑入</li></ol><button id="replay">重新播放</button><label><input id="loop" type="checkbox" checked>循环播放</label></aside></main>
<script>
const video=document.querySelector('#animation');
document.querySelector('#replay').onclick=()=>{video.currentTime=0;video.play()};
document.querySelector('#loop').onchange=e=>{video.loop=e.target.checked};
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)video.play().catch(()=>{});
</script></html>'''.replace('POSTER', poster).replace('VIDEO', data)
    (ROOT / 'HD-Wallet-启动动画.html').write_text(html, encoding='utf-8')


if __name__ == '__main__':
    video = render_mp4()
    render_gif()
    make_review()
    make_player(video)
    (ROOT / 'animation-spec.json').write_text(json.dumps({
        'resolution': [W, H], 'fps': FPS, 'durationSeconds': DURATION,
        'copy': {'start': COPY_START, 'duration': COPY_DURATION},
        'buttons': {'start': BUTTON_START, 'duration': BUTTON_DURATION, 'offsetDesignPx': 250},
        'source': 'Figma 2x PNG exports; frame nodes 106:118, 109:159, 106:130',
        'figmaPrototype': 'https://www.figma.com/proto/iWUdkoDquLaltEkbp3w2oL?node-id=106-118&starting-point-node-id=106%3A118&scaling=scale-down',
        'review': 'Design animation only; no native wallet functions executed.'
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Rendered video, GIF, standalone player, poster and keyframes. Video decoded without errors.')
