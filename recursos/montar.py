#!/usr/bin/env python3
"""Monta o vídeo "Construção viral" inteiro no ffmpeg.

Uso:
  python3 montar.py PASTA_CLIPES ROTEIRO.txt SOM_INICIAL.wav MUSICA.mp3 SAIDA.mp4

SOM_INICIAL e MUSICA são opcionais: passe "nenhuma" (ou "nenhum") para pular.
PASTA_CLIPES tem: "Clipe 01 - 15s.mp4" .. "Clipe 04 - 15s.mp4" e "Etapa 05.jpg".
ROTEIRO.txt: 5 linhas = fala do clipe 01 (começa com o gancho fixo), 02, 03, 04 e o CTA.

Requer: ffmpeg/ffprobe; pip install kokoro-onnx soundfile pillow numpy;
/tmp/tts/kokoro.onnx e /tmp/tts/voices.bin (ou defina TTS_DIR);
fonte Poppins-Bold.ttf em /usr/share/fonts/truetype/google-fonts (ou defina FONTDIR).
"""
import sys, os, re, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) != 6:
    sys.exit(__doc__)
clips, roteiro, sfx, musica, saida = [os.path.abspath(a) if a.lower() not in ('nenhuma', 'nenhum', '-') else None
                                      for a in sys.argv[1:6]]
if not (clips and roteiro and saida):
    sys.exit('PASTA_CLIPES, ROTEIRO e SAIDA são obrigatórios')

W = '/tmp/montar'; os.makedirs(W, exist_ok=True); os.chdir(W)
FONTDIR = os.environ.get('FONTDIR', '/usr/share/fonts/truetype/google-fonts')
TTS_DIR = os.environ.get('TTS_DIR', '/tmp/tts')
FONTE = os.path.join(FONTDIR, 'Poppins-Bold.ttf')
if not os.path.exists(FONTE):
    sys.exit(f'Fonte não encontrada: {FONTE}. Baixe a Poppins Bold e defina FONTDIR.')

T = [l.strip() for l in open(roteiro, encoding='utf-8') if l.strip()]
assert len(T) == 5, 'roteiro precisa de 5 linhas'
C = [f'{clips}/Clipe 0{i} - 15s.mp4' for i in range(1, 5)]; IMGF = f'{clips}/Etapa 05.jpg'
D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', C[0]]))
IMG = 4.2; TOTAL = 4 * D + IMG; starts = [0, D, 2 * D, 3 * D, 4 * D]

# 1. narração (Kokoro, voz pm_santa, velocidade 0.95)
from kokoro_onnx import Kokoro
k = Kokoro(f'{TTS_DIR}/kokoro.onnx', f'{TTS_DIR}/voices.bin'); durs = []
for i, t in enumerate(T, 1):
    s, sr = k.create(t, voice='pm_santa', speed=0.95, lang='pt-br')
    idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(idx[0] - int(.05 * sr), 0):idx[-1] + int(.1 * sr)]
    sf.write(f'n{i}.wav', s, sr); durs.append(len(s) / sr)
print('duração das falas (s):', [round(x, 2) for x in durs], '| limite por clipe:', round(D, 2))
for i in range(4):
    if durs[i] > D - 0.2:
        print(f'AVISO: fala {i + 1} passa do clipe; encurte o texto')

# 2. legendas (ASS): gancho 130, legenda 174, CTA no estilo do gancho
FNT = ImageFont.truetype(FONTE, 174)
def chunks(text):
    out = []
    for sent in re.split(r'(?<=[.!?:])\s+', text):
        for p in re.split(r'(?<=,)\s+', sent):
            cur = []
            for x in p.split():
                if cur and (len(cur) >= 2 or FNT.getlength(' '.join(cur + [x])) > 960):
                    out.append(' '.join(cur)); cur = [x]
                else:
                    cur.append(x)
            if cur:
                out.append(' '.join(cur))
    return out
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
POP = r"{\fad(0,150)\t(0,180,\fscx112\fscy112)\t(180,320,\fscx100\fscy100)}"
ev = []
for i in range(4):
    ch = chunks(T[i]); tot = sum(len(c) for c in ch); cur = starts[i]
    for c in ch:
        d = durs[i] * len(c) / tot
        ev.append(f"Dialogue: 0,{ts(cur)},{ts(cur + d)},Cap,,0,0,0,,{c.rstrip(',.')}"); cur += d
ev.append(f"Dialogue: 1,0:00:00.00,0:00:03.00,Hook,,0,0,0,,{POP}VOCÊ MORARIA\\NNESSA CASA?")
ev.append(f"Dialogue: 1,{ts(starts[4])},{ts(TOTAL)},Hook,,0,0,0,,{POP}SIGA E COMENTE:\\NVOCÊ MORARIA\\NNESSA CASA?")
open('t.ass', 'w', encoding='utf-8').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Poppins,174,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,12,3,2,30,30,330,1
Style: Hook,Poppins,130,&H0000D7FF,&H0000D7FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,12,4,8,10,10,200,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
""" + "\n".join(ev) + "\n")

# 3. seta amarela com contorno preto
im = Image.new('RGBA', (300, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
poly = [(10, 75), (150, 75), (150, 15), (290, 100), (150, 185), (150, 125), (10, 125)]
d.polygon(poly, fill=(0, 0, 0, 255)); d.line(poly + [poly[0]], fill=(0, 0, 0, 255), width=16, joint='curve')
d.polygon([(26, 85), (160, 85), (160, 45), (262, 100), (160, 155), (160, 115), (26, 115)], fill=(255, 215, 0, 255))
im.save('arrow.png')

# 4. ffmpeg
ad = [int(round(x * 1000)) for x in starts]; ca = starts[4]
PU = "if(between(T,0.09,0.45),sin(PI*(T-0.09)/0.36),0)"
inputs = sum([['-i', c] for c in C], []) + [
    '-loop', '1', '-framerate', '30', '-t', f'{IMG}', '-i', IMGF,
    '-loop', '1', '-framerate', '30', '-t', '70', '-i', 'arrow.png'] + sum([['-i', f'n{i}.wav'] for i in range(1, 6)], [])
nxt = 11; extra_audio = []; extra_filters = []
if musica:
    inputs += ['-i', musica]
    extra_filters.append(f"[{nxt}:a]atrim=0:{TOTAL:.3f},loudnorm=I=-30:TP=-2,afade=t=out:st={TOTAL - 2.5:.3f}:d=2.5[mus]")
    extra_audio.append('[mus]'); nxt += 1
if sfx:
    inputs += ['-i', sfx]
    extra_filters.append(f"[{nxt}:a]volume=0.8[sfx]")
    extra_audio.append('[sfx]'); nxt += 1
mix_in = ''.join(f'[a{i}]' for i in range(5)) + ''.join(extra_audio)
fc = ";".join([f"[{i}:v]setsar=1,fps=30,format=yuv420p[c{i}]" for i in range(4)] + [
    "[4:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p[ci]",
    f"[c0][c1][c2][c3][ci]concat=n=5:v=1:a=0,scale=2160:3840:flags=bicubic,zoompan=z='1+0.25*on/{int(TOTAL * 30)}+if(between(on,3,14),0.12*sin(PI*(on-2.7)/10.8),0)':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.62':d=1:s=1080x1920:fps=30,setsar=1,format=yuv420p,split=2[zp][zq]",
    "[zp]trim=0:0.6,setpts=PTS-STARTPTS,split[za][zb];[zb]gblur=sigma=14[zbb]",
    f"[za][zbb]blend=all_expr='A*(1-0.8*{PU})+B*0.8*{PU}',eq=brightness='0.2*sin(PI*(t-0.09)/0.36)':eval=frame:enable='between(t,0.09,0.45)'[pe]",
    "[zq]trim=start=0.6,setpts=PTS-STARTPTS+0.6/TB[qe];[pe][qe]concat=n=2:v=1:a=0[v0]",
    f"[v0][5:v]overlay=x='640+25*sin(2*PI*3*(t-{ca:.3f}))':y=860:enable='gte(t,{ca:.3f})'[v1]",
    f"[v1]ass=t.ass:fontsdir={FONTDIR}[vout]"] + [
    f"[{6 + i}:a]loudnorm=I=-16:TP=-1.5,adelay={ad[i]}|{ad[i]}[a{i}]" for i in range(5)] + extra_filters + [
    f"{mix_in}amix=inputs={5 + len(extra_audio)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[aout]"])
cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error'] + inputs + [
    '-filter_complex', fc, '-map', '[vout]', '-map', '[aout]',
    '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30',
    '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL:.3f}', saida]
subprocess.run(cmd, check=True); print('ok', saida, round(TOTAL, 1), 's')
