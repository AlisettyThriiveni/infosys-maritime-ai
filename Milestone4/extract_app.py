"""Creates the app/ folder from the Milestone 4 notebook (every %%writefile cell + the front-end libraries cell).
Run once inside the Milestone4 folder:   python extract_app.py"""
import base64, glob, gzip, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
nbs = sorted(glob.glob(os.path.join(HERE, "*.ipynb")))
if not nbs: sys.exit("No .ipynb notebook found in this folder.")
nb_path = nbs[0]
print("Notebook:", os.path.basename(nb_path))
cells = json.load(open(nb_path, encoding="utf-8"))["cells"]
app = os.path.join(HERE, "app")
n = 0
for c in cells:
    src = "".join(c["source"])
    if src.startswith("%%writefile /content/app/"):
        first, body = src.split("\n", 1)
        rel = first.split("/content/app/", 1)[1].strip()
        path = os.path.join(app, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(body)
        n += 1
    elif "V={" in src and "/content/app/static/vendor/" in src:      # front-end libraries (ECharts, Leaflet, map, fonts)
        ns = {}
        exec(src.split("for n,b in")[0].replace("import base64, gzip, os", ""), {"base64": base64, "gzip": gzip, "os": os}, ns)
        for name, data in ns["V"].items():
            p = os.path.join(app, "static", "vendor", *name.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f: f.write(gzip.decompress(base64.b64decode(data)))
        print("Front-end libraries:", len(ns["V"]), "files")
print("App files written:", n, "->", app)
