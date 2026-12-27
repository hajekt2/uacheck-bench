"""Installs the checkers of tools.json below /opt/tools. Runs while the image is built."""
import glob
import hashlib
import json
import os
import subprocess
import urllib.request

ROOT = "/opt/tools"

for name, tool in json.load(open("/setup/tools.json")).items():
    home = f"{ROOT}/{name}"
    os.makedirs(home)
    if "pip" in tool:
        subprocess.run(["python3", "-m", "venv", home], check=True)
        subprocess.run([f"{home}/bin/pip", "install", "--quiet", "--no-cache-dir", tool["pip"]], check=True)
        continue
    archive = f"/tmp/{os.path.basename(tool['url'])}"
    urllib.request.urlretrieve(tool["url"], archive)
    digest = hashlib.sha256(open(archive, "rb").read()).hexdigest()
    if digest != tool["sha256"]:
        raise SystemExit(f"{name}: SHA-256 is {digest}, expected {tool['sha256']}")
    if archive.endswith(".zip"):  # The installer of veraPDF.
        subprocess.run(["unzip", "-q", archive, "-d", "/tmp/installer"], check=True)
        jar = glob.glob("/tmp/installer/*/*.jar")[0]
        subprocess.run(["java", "-jar", jar, "/setup/auto-install.xml"], check=True)
    elif ".tar." in archive:
        subprocess.run(["tar", "xf", archive, "-C", home], check=True)
    else:
        os.replace(archive, f"{home}/{tool['bin']}")
    os.chmod(f"{home}/{tool['bin']}", 0o755)
