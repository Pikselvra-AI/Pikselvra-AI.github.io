"""Public notebook bootstrap, independent of the private desktop repository.

No credentials are saved. Run in a Colab GPU runtime with paid compute units;
check Google's current rules before use. This does not bypass runtime limits.
"""
from __future__ import annotations

import atexit
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import socket
import ssl
import subprocess
import sys
import time
import urllib.request
import urllib.error

API_COMMIT = "97e6216c70c5b5ee6a90098afa1543ee8defb33d"
CLOUDFLARED_VERSION = "2026.12.0"
CLOUDFLARED_SHA256 = "55a73f40dfac9bee4a3bde83d8e8ff9364ba35816c4921adca949dc4fb9ba3ef"
PUBLIC_ROOT = "https://pikselvra-ai.github.io/colab/"
# Updated together with bridge.py and the notebook; rejects a partial publication.
BRIDGE_SHA256 = "b514347f603cddc445d18aae8dbd9ba26200ad3a462e1cffda7aadc020b0f0f7"
ROOT = Path("/content/pikselvra")


def run(*args, cwd=None):
    subprocess.run([str(x) for x in args], cwd=cwd, check=True)


def download(url, target, sha256):
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read(64 * 1024 * 1024)
    if hashlib.sha256(data).hexdigest() != sha256:
        raise RuntimeError("Downloaded component checksum mismatch. Reopen the current notebook and run again.")
    target.write_bytes(data)


def startup_diagnostics(root: Path, secret_values=(), *, tunnel_only=False) -> str:
    """Show bounded startup logs locally in Colab, never publish/upload them."""
    sections = []
    logs = (("tunnel.log", root / "tunnel.log"),) if tunnel_only else (
        ("bridge.log", root / "bridge.log"),
        ("bridge-engine.log", root / "Fooocus-API" / "bridge-engine.log"))
    for label, path in logs:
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
                value = json.load(response)
                if value.get("ok"):
                    return value
        except (OSError, ValueError):
            pass
        time.sleep(2)
    details = startup_diagnostics(root, (token, *secret_values))
    raise RuntimeError(f"Preparation exceeded 25 minutes / Подготовка длится дольше 25 минут.\n{details}")


def stop_tunnel(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def start_tunnel(cloudflared, child, *, root=ROOT, secret_values=()):
    """Retry only explicit provisioning throttles, without restarting Fooocus.

    cloudflared does not expose Retry-After here. These are bounded conservative
    local delays, not a promise that the provider's limit will reset by then.
    """
    path = root / "tunnel.log"
    for attempt in range(3):
        path.touch(mode=0o600, exist_ok=True)
        os.chmod(path, 0o600)
        stream = path.open("wb")
        process = None
        connected = False
        try:
            process = subprocess.Popen([str(cloudflared), "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:7866"],
                                       stdout=stream, stderr=subprocess.STDOUT)
            deadline = time.monotonic() + 90
            limited = False
            while time.monotonic() < deadline:
                if child.poll() is not None:
                    raise RuntimeError("The local Colab server stopped while opening HTTPS / Локальный сервер остановился при подключении HTTPS.")
                exit_code = process.poll()
                details = startup_diagnostics(root, secret_values, tunnel_only=True)
                if exit_code is not None:
                    limited = bool(re.search(r"quick tunnel provisioning failed with status 429\b", details, re.I))
                    if not limited:
                        raise RuntimeError(f"HTTPS tunnel failed / Ошибка HTTPS-туннеля (exit {exit_code}).\n{details}")
                    break
                # The actual address is read only locally and printed on success.
                match = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", path.read_text(errors="replace"))
                if match:
                    connected = True
                    return process, stream, match.group(0)
                time.sleep(1)
            if not limited:
                raise RuntimeError("Temporary HTTPS address was not received within 90 seconds / HTTPS-адрес не получен за 90 секунд.\n" +
                                   startup_diagnostics(root, secret_values, tunnel_only=True))
        finally:
            # Successful return transfers ownership to main's cleanup routine.
            if process is not None and not connected:
                stop_tunnel(process)
                stream.close()
            elif process is None:
                stream.close()
        if attempt == 2:
            raise RuntimeError("TUNNEL_RATE_LIMITED: Cloudflare refused tunnel creation (HTTP 429) after 3 attempts. "
                               "Try again later; the reset time is not provided. This is separate from generation or image delivery. / "
                               "Cloudflare отклонил создание туннеля (HTTP 429) после 3 попыток. "
                               "Повторите позже; срок снятия ограничения неизвестен. Это отдельная ошибка подключения.\n" +
                               startup_diagnostics(root, secret_values, tunnel_only=True))
        delay = 60 * (2 ** attempt) + secrets.randbelow(16)
        print(f"4/5 · Cloudflare HTTP 429: waiting {delay}s before attempt {attempt + 2}/3; Fooocus stays ready. / "
              f"Ограничение Cloudflare: ждём {delay} с перед попыткой {attempt + 2}/3; движок остаётся запущенным.", flush=True)
        until = time.monotonic() + delay
        while time.monotonic() < until:
            if child.poll() is not None:
                raise RuntimeError("The Colab server stopped during tunnel retry wait / Сервер остановился во время ожидания туннеля.")
            time.sleep(min(1, max(0, until - time.monotonic())))
    raise RuntimeError("TUNNEL_RATE_LIMITED")


class NoTunnelRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward the Bearer key to another address.
        return None


class PublicHealthUnavailable(RuntimeError):
    """The notebook's network path failed; the desktop must check independently."""


def network_failure(error):
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    if isinstance(reason, socket.gaierror):
        return f"TUNNEL_DNS_FAILED dnsCode={reason.errno}"
    if isinstance(reason, ssl.SSLCertVerificationError):
        return f"TUNNEL_TLS_VERIFY_FAILED verifyCode={getattr(reason, 'verify_code', 0)}"
    if isinstance(reason, ssl.SSLError):
        return "TUNNEL_TLS_FAILED"
    if isinstance(reason, (TimeoutError, socket.timeout)):
        return "TUNNEL_PROBE_TIMEOUT"
    if isinstance(reason, ConnectionRefusedError):
        return "TUNNEL_CONNECTION_REFUSED"
    if isinstance(reason, ConnectionResetError):
        return "TUNNEL_CONNECTION_RESET"
    return "TUNNEL_NETWORK_FAILED"


def report_connection(url, token, verified, failure=None):
    if verified:
        print("5/5 · Ready. Public HTTPS verified. Copy these two fields into Pikselvra AI → Google Colab.")
    else:
        print("5/5 · Local server and tunnel are running; public access is NOT verified. / "
              "Локальный сервер и туннель работают; публичная доступность НЕ подтверждена.", flush=True)
        # Keep the connection fields visible; full diagnostics remain in files.
        print(str(failure).split("\n", 1)[0], flush=True)
        print("Try connecting from the desktop app; it verifies HTTPS and the key independently. / "
              "Попробуйте подключиться из приложения: оно отдельно проверит HTTPS и ключ.", flush=True)
    print("Server URL:", url)
    print("Connection token:", token)
    print("Keep this cell running. Stop it to disconnect. Do not share the token or save notebook outputs.")


def wait_public_health(url, token, session_id, child, tunnel, deadline, *, root=ROOT, secret_values=()):
    """An assigned hostname is not proof of a functioning public connection."""
    # Use the same normal HTTPS/proxy environment as component downloads.
    # Redirect handling remains strict and TLS verification stays enabled.
    opener = urllib.request.build_opener(NoTunnelRedirect())
    request = urllib.request.Request(url + "/v1/health", headers={"Authorization": "Bearer " + token,
                                                                 "Accept-Encoding": "identity"})
    last_failure = "TUNNEL_CONNECTION_PENDING"
    while time.monotonic() < deadline:
        if child.poll() is not None or tunnel.poll() is not None:
            raise RuntimeError("TUNNEL_STOPPED: The server or tunnel stopped before public readiness / Сервер или туннель остановился до проверки подключения.\n" +
                               startup_diagnostics(root, (token, *secret_values), tunnel_only=True))
        try:
            with opener.open(request, timeout=min(5, max(.1, deadline - time.monotonic()))) as response:
                raw = response.read(65537)
                if len(raw) > 65536:
                    raise ValueError("health response too large")
                value = json.loads(raw)
                if not isinstance(value, dict):
                    raise ValueError("invalid health response")
                if value.get("sessionId") != session_id:
                    raise RuntimeError("TUNNEL_SESSION_MISMATCH: The HTTPS address returned another server / HTTPS-адрес ответил от другой сессии.")
                if value.get("ok") is True and value.get("protocolVersion") == 1:
                    return
                last_failure = "TUNNEL_SERVER_NOT_READY"
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
            if status in (401, 403):
                raise RuntimeError(f"TUNNEL_AUTH_FAILED: Public health returned HTTP {status} / Проверка HTTPS-подключения вернула HTTP {status}.") from None
            if 300 <= status < 400:
                raise RuntimeError("TUNNEL_REDIRECT_REJECTED: Public endpoint requested a redirect / Публичный адрес запросил перенаправление.") from None
            last_failure = f"HTTP {status}"
        except http.client.IncompleteRead:
            last_failure = "TUNNEL_NETWORK_INCOMPLETE"
        except OSError as error:
            last_failure = network_failure(error)
        except http.client.HTTPException:
            last_failure = "TUNNEL_INVALID_HTTP"
        except ValueError:
            last_failure = "TUNNEL_INVALID_HEALTH"
        time.sleep(min(2, max(0, deadline - time.monotonic())))
    error_type = PublicHealthUnavailable if (last_failure.startswith(("TUNNEL_DNS_", "TUNNEL_TLS_", "TUNNEL_PROBE_TIMEOUT", "TUNNEL_CONNECTION_", "TUNNEL_NETWORK_"))
                                            or last_failure in ("HTTP 429", "HTTP 502", "HTTP 503", "HTTP 504")) else RuntimeError
    raise error_type(f"TUNNEL_PUBLIC_UNREACHABLE: Public HTTPS connection was not ready within 120 seconds ({last_failure}). "
                       "The notebook has not advertised readiness. / Публичное HTTPS-подключение не стало доступно за 120 секунд; готовность не подтверждена.\n" +
                       startup_diagnostics(root, (token, *secret_values), tunnel_only=True))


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
            stop_tunnel(tunnel)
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
        local_health = wait_health(child, token, time.monotonic() + 1500, root=ROOT, secret_values=(civitai_token,))
        print("4/5 · Opening a temporary HTTPS connection", flush=True)
        cloudflared = ROOT / "cloudflared"
        download(f"https://github.com/cloudflare/cloudflared/releases/download/{CLOUDFLARED_VERSION}/cloudflared-linux-amd64", cloudflared, CLOUDFLARED_SHA256)
        cloudflared.chmod(0o700)
        tunnel, tunnel_stream, url = start_tunnel(cloudflared, child, root=ROOT, secret_values=(token, civitai_token))
        print("4/5 · Verifying the public HTTPS connection / Проверяем доступность через HTTPS", flush=True)
        probe_failure = None
        try:
            wait_public_health(url, token, local_health["sessionId"], child, tunnel, time.monotonic() + 120,
                               root=ROOT, secret_values=(civitai_token,))
        except PublicHealthUnavailable as error:
            # A failed self-request is not evidence that the desktop cannot
            # connect. Keep the owned processes alive without claiming Ready.
            probe_failure = error
        report_connection(url, token, probe_failure is None, probe_failure)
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
