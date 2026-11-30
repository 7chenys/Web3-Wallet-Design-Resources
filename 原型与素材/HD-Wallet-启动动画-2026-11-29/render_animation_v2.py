"""Compare the existing fade with a restrained, staggered upward fade."""
from pathlib import Path
import base64
import json
import subprocess

from PIL import Image, ImageDraw, ImageFont
import render_animation as base

OUT = base.ROOT / '启动动画-v2-错峰对比'
OUT.mkdir(exist_ok=True)
base.COPY_START = 0.5
base.BUTTON_START = 2.5
base.DURATION = 6.5
DURATION = base.DURATION
NAMES = {'A': 'HD-Wallet-A-原淡入-缩短等待', 'B': 'HD-Wallet-B-上移错峰-缩短等待'}


def frame(t, variant):
    if variant == 'A':
        return base.render(t)
    result = base.START.copy()
    for top, bottom, start, distance in [(684, 744, 0.5, 24), (770, 866, 0.6, 16)]:
        progress = base.ease_out((t - start) / base.COPY_DURATION)
        if t <= start:
            continue
        text = base.COPY.crop((0, top, base.W, bottom))
        text.putalpha(text.getchannel('A').point(lambda a: round(a * progress)))
        result.alpha_composite(text, (0, top + round(distance * (1-progress))))
    if t > base.BUTTON_START:
        # Reuse the original button motion, pixel for pixel.
        result.paste(base.render(t).crop((0, 1280, base.W, base.H)), (0, 1280))
    canvas = Image.new('RGB', result.size, '#F5F7FB')
    canvas.paste(result, mask=result.getchannel('A'))
    return canvas


def render_variant(variant):
    name = NAMES[variant]
    video = OUT / (name + '.mp4')
    encoder = subprocess.Popen([
        base.imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '780x1688', '-r', '60', '-i', '-',
        '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', str(video)], stdin=subprocess.PIPE)
    try:
        for i in range(round(DURATION * 60)):
            encoder.stdin.write(frame(i / 60, variant).tobytes())
    finally:
        encoder.stdin.close()
    if encoder.wait() != 0:
        raise RuntimeError('Encoding failed: ' + variant)
    subprocess.run([base.imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', str(video),
                    '-f', 'null', '-'], check=True)
    palette = frame(6, variant).resize((390, 844), Image.Resampling.LANCZOS).quantize(colors=240)
    gif = [frame(i / 20, variant).resize((390, 844), Image.Resampling.LANCZOS)
           .quantize(palette=palette, dither=Image.Dither.NONE)
           for i in range(round(DURATION * 20))]
    gif[0].save(OUT / (name + '.gif'), save_all=True, append_images=gif[1:],
                duration=50, loop=0, disposal=1, optimize=True)
    return base64.b64encode(video.read_bytes()).decode('ascii')


def render_keyframes():
    times = [0.5, 0.65, 0.9, 1.4]
    sheet = Image.new('RGB', (1120, 1320), '#EAF0FA')
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 20)
    for row, variant in enumerate(['A', 'B']):
        d.text((18, row * 660 + 8), 'A · 原淡入' if variant == 'A' else 'B · 轻微上移 + 错峰渐显', font=f, fill='#14213D')
        for col, t in enumerate(times):
            x, y = col * 280 + 15, row * 660 + 46
            d.text((x, y), f'{t:.2f} s', font=f, fill='#2457DB')
            sheet.paste(frame(t, variant).resize((250, 541), Image.Resampling.LANCZOS), (x, y+35))
    sheet.save(OUT / '标题动效-A-B-关键帧.png')


def player(a, b):
    template = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>HD Wallet · 启动动效对比</title>
<style>*{box-sizing:border-box}body{margin:0;background:#eaf0fa;color:#14213d;font:14px/1.6 system-ui,"Microsoft YaHei",sans-serif}main{max-width:1000px;margin:auto;padding:20px}header{text-align:center}h1{font-size:22px;margin:0 0 5px}p{margin:0;color:#68758b}.versions{display:flex;gap:40px;justify-content:center;margin:18px 0}article{text-align:center}h2{font-size:16px;margin:0 0 8px}video{height:min(70svh,740px);width:auto;max-width:100%;border-radius:22px;display:block;background:#f5f7fb;box-shadow:0 14px 45px #14213d18}.controls{display:flex;justify-content:center;align-items:center;gap:14px;flex-wrap:wrap}button{border:0;border-radius:10px;padding:10px 18px;background:#2457db;color:white;font:inherit;cursor:pointer}button:focus-visible,input:focus-visible{outline:3px solid #14213d;outline-offset:3px}input[type=range]{width:220px}output{font-variant-numeric:tabular-nums}label{display:flex;align-items:center;gap:6px;color:#68758b}@media(max-width:650px){main{padding:18px 12px}.versions{gap:12px}article{width:calc(50% - 6px)}video{width:100%;height:auto}h2{font-size:13px}h1{font-size:20px}p{font-size:12px}}</style>
<main><header><h1>HD Wallet · 启动动效对比</h1><p>文案 0.5 秒开始 · 按钮 2.5 秒开始 · 淡入 0.8 秒 / 滑入 0.6 秒</p></header><section class="versions"><article><h2>A · 原淡入</h2><video id="a" aria-label="A 原淡入动画" muted playsinline preload="auto" src="data:video/mp4;base64,VIDEO_A"></video></article><article><h2>B · 轻微上移＋错峰渐显</h2><video id="b" aria-label="B 上移错峰动画" muted playsinline preload="auto" src="data:video/mp4;base64,VIDEO_B"></video></article></section><div class="controls"><button id="replay">同时重播</button><button id="toggle">暂停</button><input id="seek" type="range" aria-label="播放进度" min="0" max="6.5" step="0.01" value="0"><output id="time">0.0 / 6.5 秒</output><label><input id="loop" type="checkbox" checked>循环</label></div></main>
<script>const videos=[document.querySelector('#a'),document.querySelector('#b')],seek=document.querySelector('#seek'),toggle=document.querySelector('#toggle');function play(){Promise.all(videos.map(v=>v.play())).then(()=>toggle.textContent='暂停').catch(()=>toggle.textContent='播放')}function pause(){videos.forEach(v=>v.pause());toggle.textContent='播放'}function replay(){videos.forEach(v=>v.currentTime=0);play()}document.querySelector('#replay').onclick=replay;toggle.onclick=()=>videos[0].paused?play():pause();seek.oninput=()=>{pause();videos.forEach(v=>v.currentTime=Number(seek.value))};videos[0].ontimeupdate=()=>{seek.value=videos[0].currentTime;document.querySelector('#time').textContent=videos[0].currentTime.toFixed(1)+' / 6.5 秒'};videos[0].onended=()=>{if(document.querySelector('#loop').checked)replay();else pause()};if(!matchMedia('(prefers-reduced-motion: reduce)').matches)Promise.all(videos.map(v=>new Promise(r=>v.readyState>=3?r():v.addEventListener('canplay',r,{once:true})))).then(play);else pause();</script></html>'''
    (OUT / 'HD-Wallet-启动动效对比.html').write_text(template.replace('VIDEO_A', a).replace('VIDEO_B', b), encoding='utf-8')


if __name__ == '__main__':
    a, b = [render_variant(v) for v in ['A', 'B']]
    render_keyframes()
    player(a, b)
    (OUT / 'animation-spec-v2.json').write_text(json.dumps({
        'wait1Seconds': 0.5, 'wait2Seconds': 2.0,
        'copyStartSeconds': 0.5, 'buttonStartSeconds': 2.5,
        'fadeDurationSeconds': 0.8, 'buttonDurationSeconds': 0.6,
        'B': {'titleMoveDesignPx': 12, 'descriptionMoveDesignPx': 8, 'descriptionStaggerSeconds': 0.1},
        'durationSeconds': 6.5, 'fps': 60,
        'source': 'Existing Figma 2x exports; no redrawing of UI.'
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print('A/B MP4, GIF, comparison player and keyframes generated; both videos fully decoded.')
