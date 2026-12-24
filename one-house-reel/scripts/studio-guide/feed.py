"""The phone camera's view for capture.js: the wall still, tilting down until the wall's end meets the studio's red line.

    python3 scripts/studio-guide/feed.py <wall.png> <cam.y4m>     one frame a second, 86 frames, held at the end
"""
import subprocess, sys
import math
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); k = im.width / 864; W, H, line = 650 * k, 1200 * k, 1334.5 * k; end = line - .85 * H
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '864x1596', '-r', '1', '-i', '-', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
for i in range(86):
    q = min(1, max(0, (i - 3) / 32)); q = q * q * (3 - 2 * q); x = (im.width - W) / 2 + 5 * k * math.sin(i / 5) * (1 - q); y = end - (1 - q) * .23 * H
    p.stdin.write(im.transform((864, 1596), Image.Transform.EXTENT, (x, y, x + W, y + H), Image.Resampling.BICUBIC).tobytes())
p.stdin.close(); p.wait()
