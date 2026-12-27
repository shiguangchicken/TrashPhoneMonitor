"""W02 cutting/drilling and approximate module placement, coordinates in P03 frame."""
from model import D,layout,front,back
import csv
s=['<svg xmlns="http://www.w3.org/2000/svg" width="280mm" height="172mm" viewBox="-140 0 280 172" font-family="sans-serif" fill="#183a43"><rect x="-140" width="280" height="172" fill="white"/>']
def txt(x,y,t,size=3,anchor='middle'):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{t}</text>')
txt(-126,12,'A5   /   W02     ·     FR4   1.6 mm     |     P03 TOP     +Y ↑     +X →',5,'start')
with (D/'docs/载板孔位.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow('裁件 宽 高 左下定位X 左下定位Y P03_X P03_Y 孔径'.split())
    for n,b,h,y,pts in [('A',244,54,-121,front),('B',140,31,-65,back)]:
        s.append(f'<rect x="{-b/2}" y="{-y-h}" width="{b}" height="{h}" fill="#e7f4f0" stroke="#154d49" stroke-width=".25"/>')
        txt(0,-y-h-3 if n=='B' else 128,f'{n}   /   {b} × {h} mm')
        for x,v in pts:
            w.writerow([n,b,h,x+b/2,v-y,x,v,3.6])
            s.append(f'<circle cx="{x}" cy="{-v}" r="1.8" fill="white" stroke="#333" stroke-width=".2"/><path d="M{x-3} {-v}h6M{x} {-v-3}v6" stroke="#333" stroke-width=".1"/>')
for n,x,y,b,h,t in layout:
    s.append(f'<rect x="{x-b/2}" y="{-y-h/2}" width="{b}" height="{h}" rx="1" fill="#ffffff" stroke="#197b73" stroke-width=".22"/>')
    txt(x,-y,n if n!='USB' else 'BU3',2.8)
    txt(x,-y+4,f'{x},{y}',2.2)
txt(-122,138,'12 × Ø3.6     /     模块仅示意占位，数字为 P03 坐标。按实物转印模块孔，不要按色块开窗。',3.8,'start')
txt(-122,147,'载板支柱对齐 P03。动力线单独布置，立柱和金属紧固件周围清铜。按原尺寸打印后先量标尺。',3.5,'start')
s.append('<path d="M-122 155v6m0 -3h100m0 -3v6" stroke="#344d56" fill="none" stroke-width=".25"/>')
txt(-72,165,'100 mm')
(D/'release/W02.svg').write_text(''.join(s)+'</svg>')
