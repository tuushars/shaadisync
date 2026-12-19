"""Package the browser interface and solver as a Lambda console-upload ZIP."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root = Path(__file__).resolve().parents[1]
path = root / "deploy" / "shaadisync-lambda.zip"
path.parent.mkdir(exist_ok=True)
with ZipFile(path, "w", ZIP_DEFLATED) as z:
    for name in ["solver.py", "web_handler.py"]:
        z.write(root / "backend" / name, name)
    for name in ["index.html", "style.css", "config.js", "src/app.js", "src/demo.js", "sample-guests.csv"]:
        if name == "config.js":
            z.writestr("frontend/config.js", 'export const OPTIMIZE_URL = "/api/optimize";\n')
        else:
            z.write(root / "frontend" / name, "frontend/" + name)
print(path)
