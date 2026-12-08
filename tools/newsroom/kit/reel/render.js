// Usage: node render.js spec.json [--stills]
// spec: {out:"/abs/TMI-reel-x-en.mp4", sources:"Sources: ABC, ASIC", photos:"Photos: … (licences)", scenes:[{type:hook|stats|band|outro, dur, ...}]}
// --stills: write a JPEG of each scene at its busiest moment (end minus 0.4s) next to out, and stop (check before a full render).
// Full render: one mp4 per scene (temp name, renamed on success), concat -c copy, add bed.wav, then an FB copy at ~2600k.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path'), fs = require('fs');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const stills = process.argv.includes('--stills');
const FPS = 30;
const base = spec.out.replace(/\.mp4$/, '');
const work = base + '_work'; fs.mkdirSync(work, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'reel.html'));
  const common = { sources: spec.sources, photos: spec.photos };
  const files = []; let problems = 0;
  for (const [k, sc0] of spec.scenes.entries()) {
    const sc = { ...sc0, photo: sc0.photo ? 'file://' + sc0.photo : undefined };
    if (sc0.photo && !fs.existsSync(sc0.photo)) { console.error('missing photo', sc0.photo); process.exit(1); }
    const info = await p.evaluate(([s, c]) => window.setup(s, c), [sc, common]);
    if (info.over) { console.error(`scene ${k} (${sc.type}): text runs off the frame`); problems++; }
    if (stills) {
      await p.evaluate(t => window.frame(t), Math.max(0.3, sc.dur - 0.4));
      const f = `${base}_still${k}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 80 }); console.log('still', f, JSON.stringify(info));
      continue;
    }
    const n = Math.round(sc.dur * FPS), tmp = path.join(work, `scene${k}.tmp.mp4`), fin = path.join(work, `scene${k}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(FPS), tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => window.frame(t), i / FPS);
      const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    const code = await new Promise(r => ff.on('close', r));
    if (code !== 0) { console.error('ffmpeg failed on scene', k); process.exit(1); }
    fs.renameSync(tmp, fin); files.push(fin); console.log('scene', k, sc.type, n, 'frames');
  }
  await b.close();
  if (stills) process.exit(problems ? 2 : 0);
  const list = path.join(work, 'list.txt');
  fs.writeFileSync(list, files.map(f => `file '${f}'`).join('\n'));
  const silent = path.join(work, 'joined.mp4');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', silent]);
  const dur = spec.scenes.reduce((s, x) => s + x.dur, 0);
  const bed = path.join(work, 'bed.wav');
  execFileSync('python3', [path.join(__dirname, 'bed.py'), bed, String(dur), String(spec.seed || 1)]);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-i', bed, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', spec.out]);
  const fb = base + '-fb.mp4';
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', spec.out, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-maxrate', '2600k', '-bufsize', '5200k', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', fb]);
  console.log('done', spec.out, fb, dur + 's', problems ? `(${problems} layout warnings)` : '');
})();
