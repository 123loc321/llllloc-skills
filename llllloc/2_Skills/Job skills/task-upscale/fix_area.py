"""Put one area of the ORIGINAL picture back onto an upscaled picture, enlarged cleanly, with a soft edge.
For text or a logo the upscale changed. The area is cut from the original, turned upright,
enlarged alone with SeedVR2 7B (upright text stays correct), turned back and masked on.

Usage: python3 -I fix_area.py <original> <upscaled> --box x,y,w,h [--rotate 0|90|180|270] [--out <file>] [--dry-run]
  --box     the area to restore, in pixels of the ORIGINAL picture
  --rotate  degrees clockwise that make the text read upright (180 for upside-down text)
Writes <upscaled name>_fixed.png beside the upscaled picture. Never overwrites. Spends a few Comfy credits.
"""
import argparse, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upscale as u

TURN = {0: "null", 90: "transpose=1", 180: "hflip,vflip", 270: "transpose=2"}
BACK = {0: "null", 90: "transpose=2", 180: "hflip,vflip", 270: "transpose=1"}


def size(p):
    return tuple(map(int, u.sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p).strip().split(",")[:2]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original"); ap.add_argument("upscaled"); ap.add_argument("--box", required=True)
    ap.add_argument("--rotate", type=int, default=0, choices=[0, 90, 180, 270]); ap.add_argument("--margin", type=float, default=0.5)
    ap.add_argument("--feather", type=float, default=7.0); ap.add_argument("--out"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    for p in (a.original, a.upscaled):
        if not os.path.isfile(p): sys.exit(f"no such picture: {p}")
    out = a.out or os.path.splitext(a.upscaled)[0] + "_fixed.png"
    if os.path.exists(out): sys.exit(f"already there, not overwritten: {out}")
    try:
        bx, by, bw, bh = map(int, a.box.split(","))
    except ValueError:
        sys.exit("--box must be x,y,w,h in whole pixels of the original")
    (w0, h0), (W, H) = size(a.original), size(a.upscaled)
    if bw < 8 or bh < 8 or bx < 0 or by < 0 or bx + bw > w0 or by + bh > h0: sys.exit(f"--box is outside the original ({w0}x{h0}) or too small")
    sx, sy = W / w0, H / h0
    # the crop holds the box plus a margin, so the enlarger sees what surrounds the text
    cx, cy = max(0, int(bx - bw * a.margin)), max(0, int(by - bh * a.margin))
    cw, ch = min(w0, int(bx + bw * (1 + a.margin))) - cx, min(h0, int(by + bh * (1 + a.margin))) - cy
    pw, ph = round(cw * sx), round(ch * sy)   # crop size on the upscaled picture
    info = {"box": [bx, by, bw, bh], "crop": [cx, cy, cw, ch], "paste_at": [round(cx * sx), round(cy * sy)], "paste_size": [pw, ph], "would_write": out}
    if a.dry_run: print(json.dumps(dict(info, dry_run=True))); return
    tmp = tempfile.mkdtemp(prefix="fixarea_")
    crop = os.path.join(tmp, "crop.png")
    u.sh("ffmpeg", "-v", "error", "-y", "-i", a.original, "-vf", f"crop={cw}:{ch}:{cx}:{cy},{TURN[a.rotate]}", "-frames:v", "1", crop)
    rw, rh = size(crop)
    short = max(256, int(min(rw, rh) * max(sx, sy) * 2) // 2 * 2)   # enlarge to twice the needed size, then scale down
    before = u.comfy("cloud", "status").get("credit_balance_credits")
    name = u.comfy("upload", crop)["uploads"][0]["cloud_name"]
    g = {k: v for k, v in u.build(name, 1024, 1024, 0.15, 42, "x").items() if k in ("1", "2", "3", "4")}
    g["4"]["inputs"].update({"resolution": short, "max_resolution": 0})
    g["save"] = {"class_type": "SaveImage", "inputs": {"images": ["4", 0], "filename_prefix": "UPSCALE_fix-area"}}
    wf = os.path.join(tmp, "wf.json"); json.dump(g, open(wf, "w"))
    pid = u.comfy("run", "--workflow", wf, "--allow-spend")["prompt_id"]
    print(f"run started: {pid}", file=sys.stderr)
    job = u.comfy("jobs", "wait", pid)
    if job.get("failed") or not job.get("completed"): sys.exit(f"run {pid} did not complete: {json.dumps(job)[:600]}")
    dl = os.path.join(tmp, "dl"); os.mkdir(dl); u.sh("comfy", "--where", "cloud", "download", pid, "-o", dl)
    got = [f for f in os.listdir(dl) if f.lower().endswith(".png")]
    if not got: sys.exit(f"run {pid} finished but nothing was downloaded")
    patch = os.path.join(tmp, "patch.png")
    u.sh("ffmpeg", "-v", "error", "-y", "-i", os.path.join(dl, got[0]), "-vf", f"{BACK[a.rotate]},scale={pw}:{ph}:flags=lanczos", "-frames:v", "1", patch)
    pad = 6
    mx, my = max(0, round((bx - cx) * sx) - pad), max(0, round((by - cy) * sy) - pad)
    mw, mh = min(pw - mx, round(bw * sx) + 2 * pad), min(ph - my, round(bh * sy) + 2 * pad)
    mask = os.path.join(tmp, "mask.png")
    u.sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={pw}x{ph},format=gray", "-vf",
         f"drawbox=x={mx}:y={my}:w={mw}:h={mh}:color=white:t=fill,gblur=sigma={a.feather}", "-frames:v", "1", mask)
    u.sh("ffmpeg", "-v", "error", "-y", "-i", a.upscaled, "-i", patch, "-i", mask, "-filter_complex",
         f"[1:v]format=rgba[p];[2:v]format=gray[m];[p][m]alphamerge[pa];[0:v][pa]overlay={round(cx * sx)}:{round(cy * sy)}:format=auto", "-frames:v", "1", out)
    if size(out) != (W, H): sys.exit(f"output size is wrong: {size(out)}")
    after = u.comfy("cloud", "status").get("credit_balance_credits")
    print(json.dumps(dict(info, output=out, credits_spent=(before - after) if None not in (before, after) else None, prompt_id=pid)))


if __name__ == "__main__":
    main()
