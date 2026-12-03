"""Upscale one picture on Comfy Cloud with his approved method (14 Nov 2026):
SeedVR2 7B enlarge, then a Z-Image Turbo tiled refine at 15 percent, colour matched to the input.

Usage: python3 -I upscale.py <picture> --out <folder> [--long 3840] [--denoise 0.15] [--dry-run]
Needs: comfy-cli signed in to Comfy Cloud (PRO), ffmpeg and ffprobe. Spends Comfy credits.
Prints one JSON line at the end: output path, size, seconds, credits spent.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

# The caption instructions of the tested run, word for word (from the RunningHub workflow he picked).
CAPTION = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "caption_prompt.txt"), encoding="utf-8").read()


def sh(*a, check=True, timeout=180):
    # a hung comfy call once blocked a run for 17 minutes (14 Nov 2026): every call has a time limit
    try:
        r = subprocess.run(a, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        sys.exit(f"TIMED OUT after {timeout} s: {' '.join(a[:6])}")
    if check and r.returncode:
        sys.exit(f"FAILED: {' '.join(a[:6])}\n{r.stdout[-600:]}\n{r.stderr[-600:]}")
    return r.stdout


def comfy(*a, check=True):
    # a network drop is retried, but never for "run": a paid run is submitted once
    for attempt in range(1 if a[0] == "run" else 4):
        out = sh("comfy", "--where", "cloud", "--json", *a, check=False, timeout=1800 if a[0] == "jobs" else 180)
        try:
            d = json.loads(out)
        except ValueError:
            sys.exit(f"comfy gave no JSON for {a[:3]}: {out[-400:]}")
        if "cloud_not_configured" in json.dumps(d.get("error")):
            sys.exit("NOT SIGNED IN to Comfy Cloud. He signs in once: comfy cloud login")
        if d.get("ok") or not any(w in json.dumps(d.get("error")) for w in ("URLError", "timed out")):
            break
        time.sleep(10)
    if check and not d.get("ok"):
        sys.exit(f"comfy {a[0]} failed: {json.dumps(d.get('error'))[:900]}")
    return d.get("data") or {}


def build(cloud_name, W, H, denoise, seed, prefix, caption=CAPTION, saturation=1.1):
    tw, th, F = int(W / 1.8) // 16 * 16, int(H / 1.8) // 16 * 16, 160   # 2 x 2 tiles, about 20 percent overlap
    g = {
        "1": ("LoadImage", {"image": cloud_name}),
        "2": ("SeedVR2LoadDiTModel", {"model": "seedvr2_ema_7b_fp16.safetensors", "device": "cuda:0"}),
        "3": ("SeedVR2LoadVAEModel", {"model": "ema_vae_fp16.safetensors", "device": "cuda:0", "encode_tiled": True, "encode_tile_size": 1024,
                                      "encode_tile_overlap": 128, "decode_tiled": True, "decode_tile_size": 1024, "decode_tile_overlap": 128}),
        "4": ("SeedVR2VideoUpscaler", {"image": ["1", 0], "dit": ["2", 0], "vae": ["3", 0], "seed": seed, "resolution": max(W, H),
                                       "max_resolution": max(W, H), "batch_size": 1, "uniform_batch_size": False, "color_correction": "lab"}),
        "5": ("ImageScale", {"image": ["4", 0], "upscale_method": "lanczos", "width": W, "height": H, "crop": "disabled"}),
        "6": ("UNETLoader", {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}),
        "7": ("VAELoader", {"vae_name": "ae.safetensors"}),
        "8": ("CLIPLoader", {"clip_name": "qwen_3_4b.safetensors", "type": "qwen_image", "device": "default"}),
        "9": ("ModelPatchLoader", {"name": "Z-Image-Turbo-Fun-Controlnet-Union-2.1-2601-8steps.safetensors"}),
    }
    canvas = ["5", 0]
    cw, ch = (432, 768) if th >= tw else (768, 432)   # small copy for the caption model
    for k, (x, y, fl, ft) in enumerate([(0, 0, 0, 0), (W - tw, 0, F, 0), (0, H - th, 0, F), (W - tw, H - th, F, F)]):
        p = f"t{k}_"
        g.update({
            p + "crop": ("ImageCrop", {"image": ["5", 0], "width": tw, "height": th, "x": x, "y": y}),
            p + "small": ("ImageScale", {"image": [p + "crop", 0], "upscale_method": "lanczos", "width": cw, "height": ch, "crop": "disabled"}),
            p + "vl": ("AILab_QwenVL_Advanced", {"image": [p + "small", 0], "model_name": "Qwen3-VL-8B-Instruct", "quantization": "None (FP16)",
                       "attention_mode": "auto", "use_torch_compile": False, "device": "auto", "preset_prompt": "🖼️ Detailed Description",
                       "custom_prompt": caption, "max_tokens": 220, "temperature": 0.4, "top_p": 0.9, "num_beams": 1,
                       "repetition_penalty": 1.2, "frame_count": 16, "keep_model_loaded": True, "seed": seed}),
            p + "pos": ("CLIPTextEncode", {"clip": ["8", 0], "text": [p + "vl", 0]}),
            p + "neg": ("ConditioningZeroOut", {"conditioning": [p + "pos", 0]}),
            p + "canny": ("CannyEdgePreprocessor", {"image": [p + "crop", 0], "low_threshold": 150, "high_threshold": 250, "resolution": 1024}),
            p + "cn": ("QwenImageDiffsynthControlnet", {"model": ["6", 0], "model_patch": ["9", 0], "vae": ["7", 0], "image": [p + "canny", 0], "strength": 0.5}),
            p + "enc": ("VAEEncode", {"pixels": [p + "crop", 0], "vae": ["7", 0]}),
            p + "ks": ("KSampler", {"model": [p + "cn", 0], "positive": [p + "pos", 0], "negative": [p + "neg", 0], "latent_image": [p + "enc", 0],
                       "seed": seed, "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": denoise}),
            p + "dec": ("VAEDecode", {"samples": [p + "ks", 0], "vae": ["7", 0]}),
            p + "solid": ("SolidMask", {"value": 1.0, "width": tw, "height": th}),
            p + "mask": ("FeatherMask", {"mask": [p + "solid", 0], "left": fl, "top": ft, "right": 0, "bottom": 0}),
            p + "comp": ("ImageCompositeMasked", {"destination": canvas, "source": [p + "dec", 0], "x": x, "y": y, "resize_source": False, "mask": [p + "mask", 0]}),
        })
        canvas = [p + "comp", 0]
    g.update({
        "cm": ("ColorMatch", {"image_ref": ["1", 0], "image_target": canvas, "method": "mkl", "strength": 1.0, "multithread": True}),
        "sh": ("ImageSharpen", {"image": ["cm", 0], "sharpen_radius": 1, "sigma": 0.4, "alpha": 0.5}),
        "sat": ("JWImageSaturation", {"image": ["sh", 0], "factor": saturation}),
        "save": ("SaveImage", {"images": ["sat", 0], "filename_prefix": prefix}),
    })
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("picture"); ap.add_argument("--out", required=True)
    ap.add_argument("--long", type=int, default=3840); ap.add_argument("--denoise", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--caption-file", help="test only: other caption instructions"); ap.add_argument("--saturation", type=float, default=1.1)
    a = ap.parse_args()
    if not os.path.isfile(a.picture): sys.exit(f"no such picture: {a.picture}")
    if not os.path.isdir(a.out): sys.exit(f"no such folder: {a.out}")
    if not 0.05 <= a.denoise <= 0.4: sys.exit("denoise must be between 0.05 and 0.4")
    # shortcut: 3840 is the largest tested size, 8K needs a second enlarge step that is not built yet
    if not 1024 <= a.long <= 3840: sys.exit("--long must be between 1024 and 3840")
    w, h = map(int, sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", a.picture).strip().split(",")[:2])
    s = a.long / max(w, h)
    W, H = round(w * s / 16) * 16, round(h * s / 16) * 16
    stem = os.path.splitext(os.path.basename(a.picture))[0]
    out = os.path.join(a.out, f"{stem}_UPSCALE_{W}x{H}.png")
    if os.path.exists(out): sys.exit(f"already there, not overwritten: {out}")
    tmp = tempfile.mkdtemp(prefix="upscale_")
    png = os.path.join(tmp, stem + ".png")
    sh("ffmpeg", "-v", "error", "-y", "-i", a.picture, "-frames:v", "1", png)
    if a.dry_run:
        json.dump(build("DRYRUN.png", W, H, a.denoise, a.seed, "x"), open(os.path.join(tmp, "wf.json"), "w"))
        print(json.dumps({"dry_run": True, "input": [w, h], "output": [W, H], "would_write": out})); return
    st = comfy("cloud", "status")
    if (st.get("subscription") or {}).get("tier") != "PRO": sys.exit(f"Comfy Cloud account is not PRO: {st.get('subscription')}")
    before = st.get("credit_balance_credits")
    cloud_name = comfy("upload", png)["uploads"][0]["cloud_name"]
    wf = os.path.join(tmp, "wf.json")
    cap = open(a.caption_file, encoding="utf-8").read() if a.caption_file else CAPTION
    json.dump(build(cloud_name, W, H, a.denoise, a.seed, f"UPSCALE_{stem}", cap, a.saturation), open(wf, "w"), ensure_ascii=False)
    v = comfy("workflow", "validate", "--workflow", wf, check=False)
    if not v.get("valid"): sys.exit(f"workflow not valid on Comfy Cloud: {json.dumps(v.get('errors'))[:900]}")
    t0 = time.time()
    pid = comfy("run", "--workflow", wf, "--allow-spend")["prompt_id"]
    print(f"run started: {pid}", file=sys.stderr)
    job = comfy("jobs", "wait", pid)
    if job.get("failed") or not job.get("completed"): sys.exit(f"run {pid} did not complete: {json.dumps(job)[:900]}")
    dl = os.path.join(tmp, "dl"); os.mkdir(dl)
    sh("comfy", "--where", "cloud", "download", pid, "-o", dl)
    got = [f for f in os.listdir(dl) if f.lower().endswith(".png")]
    if not got: sys.exit(f"run {pid} finished but nothing was downloaded")
    shutil.move(os.path.join(dl, got[0]), out)  # the output may be on another drive
    ow, oh = sh("ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", out).strip().split(",")[:2]
    after = comfy("cloud", "status").get("credit_balance_credits")
    print(json.dumps({"output": out, "size": [int(ow), int(oh)], "input": [w, h], "seconds": round(time.time() - t0),
                      "credits_spent": (before - after) if None not in (before, after) else None, "denoise": a.denoise, "prompt_id": pid}))


if __name__ == "__main__":
    main()
