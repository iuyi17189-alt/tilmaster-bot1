import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

try:
    import imageio_ffmpeg
    src_bin = imageio_ffmpeg.get_ffmpeg_exe()
    bindir = os.path.join(HERE, "bin")
    os.makedirs(bindir, exist_ok=True)
    dst_bin = os.path.join(bindir, "ffmpeg")
    if not os.path.exists(dst_bin):
        os.symlink(src_bin, dst_bin)
    os.environ["PATH"] = bindir + os.pathsep + os.environ["PATH"]
except Exception as e:
    print("ffmpeg topilmadi:", e)

TOKEN = os.environ["TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

nb_name = os.environ.get("NOTEBOOK", "bot.ipynb")
nb = json.load(open(os.path.join(HERE, nb_name), encoding="utf-8"))

others = []
runner = []
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"])
    src = "\n".join(l for l in src.split("\n") if not l.strip().startswith(("!", "%")))
    src = re.sub(r"^TOKEN\s*=.*$", "", src, flags=re.M)
    src = re.sub(r"^ADMIN_ID\s*=.*$", "", src, flags=re.M)
    if os.environ.get("KARTA"):
        src = re.sub(r"^KARTA\s*=.*$", "KARTA = " + repr(os.environ["KARTA"]), src, flags=re.M)
    if os.environ.get("KARTA_EGASI"):
        src = re.sub(r"^KARTA_EGASI\s*=.*$", "KARTA_EGASI = " + repr(os.environ["KARTA_EGASI"]), src, flags=re.M)
    if not src.strip():
        continue
    if "run_polling" in src:
        runner.append(src)
    else:
        others.append(src)

code = "\n\n".join(others + runner)

if os.path.isdir("/data"):
    os.chdir("/data")

exec(compile(code, "bot", "exec"), {"__name__": "__main__", "TOKEN": TOKEN, "ADMIN_ID": ADMIN_ID})
