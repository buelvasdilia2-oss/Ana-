import subprocess, os
S = '/tmp/claude-0/-home-user-Ana-/f5692433-f218-5572-bd8e-5d96327ca138/scratchpad'
B = '/home/user/Ana-/bebe_burbu'
F = f'{S}/fr'; SEG = f'{S}/seg'; os.makedirs(SEG, exist_ok=True)
FPS = 30; D = 3.75; N = int(D * FPS) + 1

def run(cmd):
    subprocess.run(cmd, check=True)

# frames from earlier teeth video for hand-washing scenes
for t in (0.5, 1.5, 2.5):
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f'{B}/bebe_burbu_dientes.mp4',
         '-frames:v', '1', '-vf', 'scale=1344:768', f'{F}/d_{t}.png'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{B}/referencias/ref_burbu.jpg', '-vf',
     'scale=1344:-1,crop=1344:768:0:(ih-768)/3', f'{F}/ref.png'])

# moves: (zoom_start, zoom_end, fx, fy) focus point as fraction of the frame
IN, OUT_ = (1.0, 1.15), (1.15, 1.0)
def still(name, img, z=IN, fx=.5, fy=.4, grade='', fade_out_dark=False):
    z0, z1 = z
    zexpr = f'{z0}+({z1}-{z0})*on/{N-1}'
    x = f'(iw-iw/zoom)*{fx}'; y = f'(ih-ih/zoom)*{fy}'
    vf = (f'scale=2688:1536,zoompan=z=\'{zexpr}\':x=\'{x}\':y=\'{y}\':d={N}:s=1344x768:fps={FPS},'
          f'setsar=1,format=yuv420p')
    if grade: vf += ',' + grade
    vf += f',fade=t=in:st=0:d=0.25'
    vf += (f',fade=t=out:st={D-1.6}:d=1.6:color=0x101830' if fade_out_dark else f',fade=t=out:st={D-0.25}:d=0.25')
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', img, '-vf', vf, '-t', str(D),
         '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-an', f'{SEG}/{name}.mp4'])

f = lambda c, i: f'{F}/c{c}_{i:02d}.png'
SUN = 'colorbalance=rs=0.18:gs=0.02:bs=-0.20:rm=0.10:bm=-0.12,eq=brightness=-0.04:saturation=1.1'
DUSK = 'colorbalance=rs=0.05:bs=0.10:rm=0.06:bm=0.05,eq=brightness=-0.12:saturation=0.9'
scenes = {
    4: [(f(1, 8), IN, .95, .25, ''), (f(1, 10), OUT_, .5, .4, ''), (f(1, 4), IN, .5, .3, ''), (f(1, 12), IN, .8, .5, '')],
    5: [(f'{F}/d_0.5.png', IN, .3, .4, ''), (f(2, 6), IN, .6, .5, ''), (f(2, 8), OUT_, .6, .5, ''), (f(2, 2), IN, .7, .4, '')],
    6: [(f'{F}/d_1.5.png', OUT_, .3, .4, ''), (f(2, 3), IN, .9, .5, ''), (f(1, 14), IN, .5, .3, ''), (f(1, 15), OUT_, .5, .4, '')],
    7: [(f(1, 9), IN, .5, .4, ''), (f(1, 7), OUT_, .6, .4, ''), (f'{F}/ref.png', IN, .5, .4, ''), (f(1, 11), IN, .5, .45, '')],
    8: [(f(1, 6), IN, .9, .3, SUN), (f(1, 2), OUT_, .5, .4, SUN), (f(1, 13), IN, .5, .35, DUSK), (f(1, 15), IN, .5, .4, DUSK)],
}
for sc, shots in scenes.items():
    for k, (img, z, fx, fy, g) in enumerate(shots):
        still(f's{sc}_{k}', img, z, fx, fy, g, fade_out_dark=(sc == 8 and k == 3))
    with open(f'{SEG}/s{sc}.txt', 'w') as fh:
        fh.writelines(f"file '{SEG}/s{sc}_{k}.mp4'\n" for k in range(4))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{SEG}/s{sc}.txt', '-c', 'copy', f'{SEG}/scene{sc}.mp4'])
print('scenes ok')
