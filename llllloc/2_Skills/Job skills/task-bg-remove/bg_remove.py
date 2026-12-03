"""Cut one named part out of a picture, at the picture's own frame size (29 Nov 2026).
AlphaAnything (Qwen-Image-Edit-2511) runs on Comfy Cloud, transparency is decoded on the Mac, then the
original pixels go back inside the cutout. The PNG has the same width, height and position as the input.

Usage: ~/ComfyUI-Installs/loc/ComfyUI/.venv/bin/python bg_remove.py <picture> "<the part, in words>" --name <short> --out <folder>
       --resume <prompt id>  finish a paid run that was already started    --self-test  no cloud, no cost
Prints one JSON line at the end. Spends about 0.09 USD of Comfy credit per part.
"""
import argparse, json, math, os, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
import cv2
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
COMFY = os.path.expanduser("~/ComfyUI-Installs/loc/ComfyUI")
MODELS = os.path.expanduser("~/ComfyUI-Shared/models")
VAE = MODELS + "/vae/qwen_image_vae.safetensors"
ADAPTER = MODELS + "/alphaanything/qwen_image_edit_2511_i2rgba"
LORA = "WLuLi__AlphaAnything__pytorch_lora_weights.safetensors"   # in his Comfy Cloud model library
SECRETS = os.path.expanduser("~/Library/Application Support/comfy-cli/secrets.json")


def comfy(*a):
    r = subprocess.run(["comfy", "--where", "cloud", "--json", *a], capture_output=True, text=True, timeout=180)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        sys.exit(f"comfy gave no JSON for {a[0]}: {r.stdout[-300:]} {r.stderr[-300:]}")
    if not d.get("ok"):
        sys.exit(f"comfy {a[0]} failed: {json.dumps(d.get('error'))[:500]}")
    return d["data"]


class NoAuthRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):   # never send his token to the storage site
        return urllib.request.Request(newurl)


def api(path, body=None, raw=False):
    for attempt in range(3):
        s = json.load(open(SECRETS))["cloud_session"]
        req = urllib.request.Request(s["base_url"].rstrip("/") + path, data=json.dumps(body).encode() if body else None,
                                     headers={"Authorization": "Bearer " + s["tokens"]["access_token"], "Content-Type": "application/json"})
        try:
            b = urllib.request.build_opener(NoAuthRedirect).open(req, timeout=120).read()
            return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code != 401:
                sys.exit(f"Comfy Cloud answered {e.code} on {path}: {e.read().decode()[:500]}")
            comfy("cloud", "status")           # the sign-in lasts a few minutes: this renews it
        except OSError as e:
            if body: sys.exit(f"network drop while starting the run, it may exist: check Comfy Cloud first. {e}")
            time.sleep(5)
    sys.exit("could not reach Comfy Cloud, or the sign-in did not renew (NOT SIGNED IN)")


def graph(image, part, w, h, seed, prefix):
    g = {"1": ("UNETLoader", {"unet_name": "qwen_image_edit_2511_fp8mixed.safetensors", "weight_dtype": "default"}),
         "2": ("LoraLoaderModelOnly", {"model": ["1", 0], "lora_name": LORA, "strength_model": 2.0}),   # 128 / 64
         "3": ("ModelSamplingAuraFlow", {"model": ["2", 0], "shift": 2.0}),
         "4": ("CFGNorm", {"model": ["3", 0], "strength": 1.0, "pre_cfg": False}),
         "5": ("CLIPLoader", {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image", "device": "default"}),
         "6": ("VAELoader", {"vae_name": "qwen_image_vae.safetensors"}),
         "7": ("LoadImage", {"image": image}),
         "8": ("VAEEncode", {"pixels": ["7", 0], "vae": ["6", 0]}),
         "9": ("TextEncodeQwenImageEditPlus", {"clip": ["5", 0], "image1": ["7", 0], "prompt":
               "Extract the object described by the text, preserving fine details and transparency: " + part}),
         "10": ("TextEncodeQwenImageEditPlus", {"clip": ["5", 0], "image1": ["7", 0], "prompt": " "}),
         "11": ("ReferenceLatent", {"conditioning": ["9", 0], "latent": ["8", 0]}),
         "12": ("ReferenceLatent", {"conditioning": ["10", 0], "latent": ["8", 0]}),
         "13": ("EmptySD3LatentImage", {"width": w, "height": h, "batch_size": 1}),
         "14": ("KSampler", {"model": ["4", 0], "positive": ["11", 0], "negative": ["12", 0], "latent_image": ["13", 0], "seed": seed,
                             "steps": 50, "cfg": 4.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}),
         "15": ("SaveLatent", {"samples": ["14", 0], "filename_prefix": prefix})}
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in g.items()}


def decode(latent):
    sys.argv = sys.argv[:1]                    # ComfyUI reads argv on import
    sys.path[:0] = [COMFY, HERE]
    import safetensors.torch, torch, comfy.sd, comfy.utils
    from alpha_branch import decode_rgba
    vae = comfy.sd.VAE(sd=comfy.utils.load_torch_file(VAE), dtype=torch.float32)
    d = safetensors.torch.load_file(latent)
    x = d["latent_tensor"].float() * (1.0 if "latent_format_version_0" in d else 1 / 0.18215)
    ad = {"backbone": "qwen_image_edit", "config": json.load(open(ADAPTER + "/adapter_config.json"))["vae_alpha_adapter"],
          "state": comfy.utils.load_torch_file(ADAPTER + "/alpha_decoder.safetensors")}
    with torch.inference_mode():
        return decode_rgba(vae, x, ad)[0].float().cpu().numpy().clip(0, 1)


def full_size(orig, cut):
    """orig H x W x 3 and the small cut h x w x 4, both 0..1 RGB. Returns H x W x 4 and the two shares."""
    H, W = orig.shape[:2]; h, w = cut.shape[:2]
    cut = cut.copy()
    a = cut[..., 3]                            # the model fades the outermost pixel rows: copy the row inside them
    a[-2:], a[:2], a[:, -2:], a[:, :2] = a[-3], a[2], a[:, -3:-2], a[:, 2:3]
    # color outside the part is a glow the model paints: weight by alpha before enlarging, or it leaks in as a light edge
    pre = cv2.resize(np.dstack([cut[..., :3] * a[..., None], a]), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    up = np.dstack([(pre[..., :3] / np.maximum(pre[..., 3:], 1e-3)).clip(0, 1), pre[..., 3]])
    A = up[..., 3].copy(); A[A < .02] = 0; A[A > .98] = 1
    s = max(1.0, W / w)                        # edge widths grow with the enlargement
    k = 2 * round(1.5 * s) + 1
    core = cv2.erode((A == 1).astype(np.float32), np.ones((k, k), np.uint8), borderType=cv2.BORDER_REPLICATE)
    keep = cv2.GaussianBlur(core, (0, 0), 1.25 * s) * core
    # where the model rebuilt a hidden part, the original shows something else: keep the model's pixels there
    small = cv2.resize(orig, (w, h), interpolation=cv2.INTER_AREA)
    diff = cv2.GaussianBlur(np.abs(small - cut[..., :3]).mean(2), (0, 0), 3)
    new = cv2.resize(np.clip((diff - .08) / .06, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)
    keep *= 1 - new
    rgb = orig * keep[..., None] + up[..., :3] * (1 - keep[..., None])
    solid = A == 1; n = max(1, int(solid.sum()))
    return np.dstack([rgb, A]), round(float((keep[solid] > .9).sum() / n), 3), round(float((new[solid] > .5).sum() / n), 3)


def self_test():
    rng = np.random.default_rng(0)
    for W, H in ((1536, 2752), (1001, 777), (640, 360)):
        small = (round(W * math.sqrt(2**20 / (W * H)) / 32) * 32, round(H * math.sqrt(2**20 / (W * H)) / 32) * 32)
        o = cv2.GaussianBlur(rng.random((H, W, 3)).astype(np.float32), (0, 0), 9)
        c = np.dstack([cv2.resize(o, small, interpolation=cv2.INTER_AREA), np.zeros(small[::-1], np.float32)])
        c[small[1] // 4:, small[0] // 4:3 * small[0] // 4, 3] = 1; c[-1:, :, 3] = 0
        out, kept, new = full_size(o, c)
        assert out.shape == (H, W, 4) and new == 0 and kept > .9, (out.shape, kept, new)
        assert np.array_equal(out[H // 2, W // 2, :3], o[H // 2, W // 2]), "the inside must be the original pixel"
        assert out[2, 2, 3] == 0 and out[-1, W // 2, 3] == 1, "outside empty, bottom edge not faded"
    c[..., :3] = 1 - c[..., :3] * .2
    assert full_size(o, c)[2] > .9, "a part that differs from the original must count as rebuilt"
    print("self-test passed")


def main():
    if sys.argv[1:] == ["--self-test"]: return self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("picture"); ap.add_argument("part"); ap.add_argument("--name", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--resume")
    a = ap.parse_args()
    for p, why in ((a.picture, "no such picture"), (a.out, "no such folder"), (VAE, "model missing"), (ADAPTER + "/alpha_decoder.safetensors", "model missing")):
        if not os.path.exists(p): sys.exit(f"{why}: {p}")
    im = ImageOps.exif_transpose(Image.open(a.picture)); icc = im.info.get("icc_profile")
    rgb = im.convert("RGB"); W, H = rgb.size
    stem = os.path.splitext(os.path.basename(a.picture))[0]
    out = os.path.join(a.out, f"{stem}_CUT_{a.name}_{W}x{H}.png")
    if os.path.exists(out): sys.exit(f"already there, not overwritten: {out}")
    s = math.sqrt(1024 * 1024 / (W * H)); w, h = (max(32, round(v * s / 32) * 32) for v in (W, H))
    tmp = tempfile.mkdtemp(prefix="bg_remove_"); t0 = time.time()
    st = comfy("cloud", "status"); before = st.get("credit_balance_usd")
    if (st.get("subscription") or {}).get("tier") != "PRO": sys.exit("Comfy Cloud account is not PRO")
    pid = a.resume
    if not pid:
        png = os.path.join(tmp, "in.png"); rgb.resize((w, h), Image.LANCZOS).save(png)
        up = comfy("upload", png)["uploads"][0]["cloud_name"]
        r = api("/api/prompt", {"prompt": graph(up, a.part, w, h, a.seed, f"CUT_{a.name}")})
        pid = r.get("prompt_id")
        if not pid: sys.exit(f"run not started: {json.dumps(r)[:600]}")
    print(f"run started: {pid}", file=sys.stderr, flush=True)
    end = time.time() + 1500                   # a run takes about 70 s, the rest is waiting in line
    while True:
        j = api(f"/api/jobs/{pid}")
        if j.get("status") == "completed": break
        if j.get("status") in ("failed", "error", "cancelled"): sys.exit(f"run {pid} {j['status']}: {json.dumps(j)[:600]}")
        if time.time() > end: sys.exit(f"still waiting. Do not start again. Finish with --resume {pid}")
        time.sleep(5)
    f = next((x for o in (j.get("outputs") or {}).values() for x in o.get("latents", [])), None)
    if not f: sys.exit(f"run {pid} finished with no latent. Outputs: {json.dumps(j.get('outputs'))[:400]}")
    lat = os.path.join(tmp, "x.latent")
    open(lat, "wb").write(api("/api/view?" + urllib.parse.urlencode({k: f.get(k, "") for k in ("filename", "subfolder", "type")}), raw=True))
    cut = decode(lat)
    if cut[..., 3].max() < .5: sys.exit(f"the cutout is empty: the words did not match a part of the picture. Run {pid}")
    res, kept, new = full_size(np.asarray(rgb).astype(np.float32) / 255, cut)
    Image.fromarray((res * 255).round().astype("uint8")).save(out, icc_profile=icc)
    assert Image.open(out).size == (W, H)
    after = comfy("cloud", "status").get("credit_balance_usd")
    print(json.dumps({"output": out, "size": [W, H], "seconds": round(time.time() - t0), "usd": round(before - after, 2) if None not in (before, after) else None,
                      "original_pixels_in_solid": kept, "rebuilt_in_solid": new, "prompt_id": pid}))


if __name__ == "__main__":
    main()
