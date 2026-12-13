"""strip of frames from an mp4: python ep4/tools/set23_strip.py in.mp4 out.jpg cols width first step count"""
import subprocess, sys
src, out, cols, w, a, st, n = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8])
rows = (n + cols - 1) // cols
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', f"select='gte(n\\,{a})*not(mod(n-{a}\\,{st}))',scale={w}:-1,tile={cols}x{rows}", '-frames:v', '1', '-fps_mode', 'passthrough', out], check=True)
