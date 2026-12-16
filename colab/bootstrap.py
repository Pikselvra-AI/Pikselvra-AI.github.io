"""Public notebook bootstrap, independent of the private desktop repository.

No credentials are saved. Run in a Colab GPU runtime with paid compute units;
check Google's current rules before use. This does not bypass runtime limits.
"""
from __future__ import annotations

import atexit
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.request

API_COMMIT = "97e6216c70c5b5ee6a90098afa1543ee8defb33d"
CLOUDFLARED_VERSION = "2026.12.0"
CLOUDFLARED_SHA256 = "55a73f40dfac9bee4a3bde83d8e8ff9364ba35816c4921adca949dc4fb9ba3ef"
PUBLIC_ROOT = "https://pikselvra-ai.github.io/colab/"
# Updated together with bridge.py and the notebook; rejects a partial publication.
BRIDGE_SHA256 = "6ddb6bb6871cc6f3985cc6e450720974f7c6b5416e6055d5f0fa2889b460b63e"
ROOT = Path("/content/pikselvra")


def run(*args, cwd=None):
    subprocess.run([str(x) for x in args], cwd=cwd, check=True)


def download(url, target, sha256):
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read(64 * 1024 * 1024)
    if hashlib.sha256(data).hexdigest() != sha256:
        raise RuntimeError("Downloaded component checksum mismatch. Reopen the current notebook and run again.")
    target.write_bytes(data)


def startup_diagnostics(root: Path, secret_values=()) -> str:
    """Show bounded startup logs locally in Colab, never publish/upload them."""
    sections = []
    for label, path in (("bridge.log", root / "bridge.log"),
                        ("bridge-engine.log", root / "Fooocus-API" / "bridge-engine.log")):
        try:
            with path.open("rb") as handle:
                offset = max(0, path.stat().st_size - 12000)
                handle.seek(offset)
                data = handle.read(12000)
                if offset:
                    # Do not expose a credential fragment cut at the tail boundary.
                    data = data.partition(b"\n")[2]
                text = data.decode("utf-8", errors="replace")
        except OSError:
            continue
        for secret in sorted((value for value in secret_values if value), key=len, reverse=True):
            text = text.replace(secret, "[redacted]")
        text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)
        text = re.sub(r"(?im)(authorization\s*[:=]\s*)(?:bearer\s+)?[^\r\n]+", r"\1[redacted]", text)
        text = re.sub(r"https?://[^\s<>\"']+", "[remote URL]", text)
        if text.strip():
            sections.append(f"--- {label} (last lines / последние строки) ---\n{text.strip()}")
    return "\n\n".join(sections) or "Startup logs are empty or unavailable / Логи запуска пусты или недоступны."


def wait_health(process, token, deadline, *, root=ROOT, secret_values=()):
    request = urllib.request.Request("http://127.0.0.1:7866/v1/health", headers={"Authorization": "Bearer " + token})
    while time.monotonic() < deadline:
        exit_code = process.poll()
        if exit_code is not None:
            details = startup_diagnostics(root, (token, *secret_values))
            raise RuntimeError(f"Fooocus preparation stopped / Подготовка Fooocus остановлена (exit {exit_code}).\n{details}")
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                if json.load(response).get("ok"):
                    return
        except (OSError, ValueError):
            pass
        time.sleep(2)
    details = startup_diagnostics(root, (token, *secret_values))
    raise RuntimeError(f"Preparation exceeded 25 minutes / Подготовка длится дольше 25 минут.\n{details}")


def main(civitai_token=""):
    ROOT.mkdir(parents=True, exist_ok=True)
    for port in (7866, 8888):
        with socket.socket() as connection:
            connection.settimeout(1)
            if connection.connect_ex(("127.0.0.1", port)) == 0:
                raise RuntimeError("A server is already running. Stop its notebook cell or restart this runtime before running again.")
    if not os.path.exists("/dev/nvidia0"):
        raise RuntimeError("Choose Runtime → Change runtime type → GPU, then run all cells again.")
    # A separate Python 3.10 environment keeps Fooocus's pinned CUDA wheels
    # independent of whichever Python version Colab currently preinstalls.
    print("1/5 · Preparing Python 3.10 and isolated dependencies", flush=True)
    run(sys.executable, "-m", "pip", "-q", "install", "uv==0.9.18")
    uv = [sys.executable, "-m", "uv"]
    run(*uv, "python", "install", "3.10")
    venv = ROOT / "venv"
    if not (venv / "bin/python").exists():
        run(*uv, "venv", "--seed", "--python", "3.10", venv)
    python = venv / "bin/python"
    api = ROOT / "Fooocus-API"
    print("2/5 · Preparing the pinned Fooocus API", flush=True)
    if not (api / ".git").exists():
        run("git", "clone", "--filter=blob:none", "https://github.com/mrhan1993/Fooocus-API.git", api)
    run("git", "checkout", "--detach", API_COMMIT, cwd=api)
    run("git", "submodule", "update", "--init", "--recursive", cwd=api)
    run(python, "-m", "pip", "-q", "install", "numpy==1.26.4", "setuptools<81", "wheel")
    run(python, "-m", "pip", "-q", "install", "torch==2.1.0", "torchvision==0.16.0", "--index-url", "https://download.pytorch.org/whl/cu121")
    constraints = ROOT / "constraints.txt"
    constraints.write_text("torch==2.1.0\ntorchvision==0.16.0\nnumpy==1.26.4\n")
    run(python, "-m", "pip", "-q", "install", "--no-build-isolation", "-c", constraints, "-r", api / "requirements.txt")
    run(python, "-m", "pip", "-q", "install", "requests==2.32.5", "psutil==6.0.0")
    run(python, "-c", "import torch; assert torch.cuda.is_available(), 'CUDA GPU unavailable'; print('GPU:',torch.cuda.get_device_name(0))")
    bridge_path = ROOT / "bridge.py"
    download(PUBLIC_ROOT + "bridge.py", bridge_path, BRIDGE_SHA256)
    print("3/5 · Starting Fooocus; required engine defaults may download on first start", flush=True)
    token = secrets.token_urlsafe(36)
    env = dict(os.environ, PIKSELVRA_COLAB_TOKEN=token, CIVITAI_API_TOKEN=civitai_token,
               MPLBACKEND="Agg")
    log_path = ROOT / "bridge.log"
    log_path.touch(mode=0o600, exist_ok=True)
    os.chmod(log_path, 0o600)
    log = log_path.open("wb")
    child = subprocess.Popen([str(python), str(bridge_path), "--api-dir", str(api)], env=env, stdout=log, stderr=subprocess.STDOUT)
    tunnel = None
    tunnel_stream = None
    def cleanup():
        if tunnel is not None:
            tunnel.terminate()
            try:
                tunnel.wait(timeout=5)
            except subprocess.TimeoutExpired:
                tunnel.kill()
                tunnel.wait(timeout=5)
        if child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=20)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
        if tunnel_stream is not None:
            tunnel_stream.close()
        log.close()
    atexit.register(cleanup)
    try:
        wait_health(child, token, time.monotonic() + 1500, root=ROOT, secret_values=(civitai_token,))
        print("4/5 · Opening a temporary HTTPS connection", flush=True)
        cloudflared = ROOT / "cloudflared"
        download(f"https://github.com/cloudflare/cloudflared/releases/download/{CLOUDFLARED_VERSION}/cloudflared-linux-amd64", cloudflared, CLOUDFLARED_SHA256)
        cloudflared.chmod(0o700)
        tunnel_log = ROOT / "tunnel.log"
        tunnel_stream = tunnel_log.open("wb")
        tunnel = subprocess.Popen([str(cloudflared), "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:7866"], stdout=tunnel_stream, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + 90
        url = None
        while time.monotonic() < deadline:
            if tunnel.poll() is not None:
                raise RuntimeError("HTTPS tunnel failed; inspect /content/pikselvra/tunnel.log.")
            match = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", tunnel_log.read_text(errors="replace"))
            if match:
                url = match.group(0)
                break
            time.sleep(1)
        if not url:
            raise RuntimeError("Temporary HTTPS address was not received. Try running again later.")
        print("5/5 · Ready. Copy these two fields into Pikselvra AI → Google Colab.")
        print("Server URL:", url)
        print("Connection token:", token)
        print("Keep this cell running. Stop it to disconnect. Do not share the token or save notebook outputs.")
        # No keepalive/anti-idle simulation: Colab remains in charge of its limits.
        while child.poll() is None and tunnel.poll() is None:
            time.sleep(5)
        raise RuntimeError("The Colab server or tunnel stopped. Check the runtime and start again to get a new URL and token.")
    finally:
        cleanup()
        env.pop("CIVITAI_API_TOKEN", None)
        env.pop("PIKSELVRA_COLAB_TOKEN", None)


if __name__ == "__main__":
    from getpass import getpass
    main(getpass("Civitai API token (leave empty for public models): ").strip())
