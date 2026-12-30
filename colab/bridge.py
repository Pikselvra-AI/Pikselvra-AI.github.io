"""Public, standalone Fooocus bridge. No desktop source or credentials required.

Run with Python 3.10, requests and psutil. The notebook installs the pinned engine.
Only this process is exposed through HTTPS; Fooocus stays on loopback.
"""
from __future__ import annotations

import argparse
import base64
import hmac
import hashlib
import ipaddress
import json
import os
import platform
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import dataclass, field
from email.parser import BytesParser
from email.policy import default as email_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urljoin, urlsplit, urlunsplit

import psutil
import requests

ADAPTER_REVISION = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
ENGINE_COMMIT = "97e6216c70c5b5ee6a90098afa1543ee8defb33d"
MAX_BODY = 32 * 1024 * 1024
MAX_IMAGE = 32 * 1024 * 1024
MAX_JSON_IMAGE_CHUNK = 1024 * 1024
MAX_MODEL = 12 * 1024**3
DISK_RESERVE = 3 * 1024**3
RESULT_BUDGET = 256 * 1024**2
JOB_TTL = 3600
JOB_TIMEOUT = 30 * 60
FILE_PATH = re.compile(r"^/files/[0-9]{4}-[0-9]{2}-[0-9]{2}/[A-Za-z0-9_.-]+\.(?:png|jpg|jpeg|webp)$")
PROXY_GET = {"/ping", "/v1/engines/all-models", "/v1/engines/styles", "/v1/generation/query-job"}
PROXY_POST = {"/v2/generation/image-inpaint-outpaint", "/v2/generation/image-prompt", "/v1/generation/text-to-image", "/v1/generation/image-upscale-vary",
              "/v1/tools/describe-image", "/v1/generation/stop", "/v1/engine/control/"}
IMAGE_FIELDS = {"input_image", "input_mask", "enhance_input_image", "cn_img1", "cn_img2", "cn_img3", "cn_img4"}


class BridgeError(Exception):
    def __init__(self, code: str, message: str = "", status: int = 400):
        super().__init__(message or code)
        self.code, self.status = code, status


def safe_name(value: str) -> str:
    """Keep the engine's portable flat filename contract; never resolve user paths."""
    name = str(value).replace("\\", "/").split("/")[-1]
    if not name or name in {".", ".."} or len(name.encode()) > 240 or any(ord(c) < 32 for c in name):
        raise BridgeError("MODEL_FILENAME_INVALID")
    if not name.lower().endswith(".safetensors"):
        raise BridgeError("MODEL_FORMAT_UNSUPPORTED", "Only safetensors model files are accepted.")
    return name


def model_relative(value: str) -> Path:
    raw = str(value).replace("\\", "/")
    parts = raw.split("/")
    if raw.startswith("/") or any(p in ("", ".", "..") or ":" in p or len(p.encode()) > 240 for p in parts):
        raise BridgeError("MODEL_FILENAME_INVALID")
    for part in parts:
        if any(ord(c) < 32 for c in part):
            raise BridgeError("MODEL_FILENAME_INVALID")
    safe_name(parts[-1])
    return Path(*parts)


def allowed_download(url: str, *, resolve: bool = True) -> None:
    """Validate every redirect as well as the initial URL. Never forward app auth."""
    p = urlsplit(url)
    host = (p.hostname or "").lower()
    allowed = host in {"civitai.com", "civitai.red", "huggingface.co", "cdn-lfs.huggingface.co",
                       "cdn-lfs-us-1.hf.co", "cdn-lfs-eu-1.hf.co", "cas-bridge.xethub.hf.co"}
    # Civitai downloads redirect to signed public object storage on these domains.
    allowed |= host.endswith(".civitai.com") or host.endswith(".civitai.red") or host.endswith(".r2.cloudflarestorage.com")
    if p.scheme != "https" or p.username or p.password or p.port not in (None, 443) or not allowed:
        raise BridgeError("MODEL_DOWNLOAD_ORIGIN_DENIED", "Use an HTTPS Civitai or Hugging Face model download link.")
    if resolve:
        try:
            addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        except OSError:
            raise BridgeError("MODEL_DOWNLOAD_DNS", "Model server could not be resolved.", 502) from None
        if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
            raise BridgeError("MODEL_DOWNLOAD_ORIGIN_DENIED", "Model links must resolve to public addresses.")


def collect_specs() -> dict:
    vm = psutil.virtual_memory()
    gpus = []
    try:
        out = subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,utilization.gpu,temperature.gpu",
                                       "--format=csv,noheader,nounits"], timeout=5, text=True)
        for line in out.splitlines():
            name, total, used, usage, temp = [s.strip() for s in line.rsplit(",", 4)]
            gpus.append({"name": name, "vramMb": int(total), "memoryUsedMb": int(used), "usage": float(usage), "temperature": float(temp)})
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return {"hostname": "Google Colab", "os": platform.system(), "cpu": platform.processor() or "Colab CPU",
            "cores": psutil.cpu_count() or 1, "physicalCores": psutil.cpu_count(logical=False),
            "ramTotalMb": vm.total // 1024**2, "ramAvailableMb": vm.available // 1024**2,
            "cpuUsage": psutil.cpu_percent(), "gpus": gpus}


def resource_profile(specs: dict) -> str:
    if not specs.get("gpus"):
        raise BridgeError("GPU_REQUIRED", "Select a GPU runtime in Colab, then run the notebook again.", 503)
    gpu = specs["gpus"][0]
    total = gpu.get("vramMb") or 0
    free = total - (gpu.get("memoryUsedMb") or 0)
    if total < 6000 or free < 5000 or specs["ramAvailableMb"] < 3000:
        raise BridgeError("RESOURCES_INSUFFICIENT", "This runtime has insufficient free GPU or system memory.", 503)
    # Fooocus recommends high-vram on the T4 Colab profile to avoid exhausting RAM.
    return "high-vram" if free >= 14000 and specs["ramAvailableMb"] < 14000 else "normal-vram"


def check_resources(root: Path, specs: dict | None = None, *, startup=False) -> str:
    specs = specs or collect_specs()
    if startup:
        profile = resource_profile(specs)
    else:
        # Resident engine weights legitimately occupy VRAM between requests. Do
        # not demand the same free memory twice after a successful first job.
        if not specs.get("gpus") or (specs["gpus"][0].get("vramMb") or 0) < 6000 or specs["ramAvailableMb"] < 512:
            raise BridgeError("RESOURCES_INSUFFICIENT", "GPU unavailable or system memory critically low.", 503)
        profile = "resident"
    if shutil.disk_usage(root).free < DISK_RESERVE:
        raise BridgeError("DISK_SPACE_LOW", "The Colab runtime disk is nearly full.", 507)
    return profile


def model_download(url: str, dest: Path, cancelled: threading.Event, update, http=None):
    session = http or requests.Session()
    session.trust_env = False
    partial = dest.with_name(dest.name + "." + uuid.uuid4().hex + ".part")
    response = None
    try:
        for _ in range(6):
            if cancelled.is_set():
                raise BridgeError("CANCELLED")
            allowed_download(url)
            parsed = urlsplit(url)
            # Session-only Civitai credential. Never attach it to HF, R2 or redirects.
            if parsed.hostname in {"civitai.com", "civitai.red"}:
                # Preserve signed redirect query bytes exactly: re-encoding %20
                # as '+' invalidates object-storage signatures.
                query = "&".join(p for p in parsed.query.split("&") if unquote(p.split("=", 1)[0]).lower() not in {"token", "api_key", "apikey"})
                url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, query, ""))
            token = os.environ.get("CIVITAI_API_TOKEN", "")
            headers = {"Authorization": "Bearer " + token} if token and parsed.hostname in {"civitai.com", "civitai.red"} else {}
            response = session.get(url, headers=headers, stream=True, allow_redirects=False, timeout=(15, 30))
            if response.status_code in (301, 302, 303, 307, 308):
                target = response.headers.get("Location", "")
                response.close()
                url = urljoin(url, target)
                continue
            break
        else:
            raise BridgeError("MODEL_TOO_MANY_REDIRECTS")
        if response.status_code in (401, 403):
            raise BridgeError("MODEL_DOWNLOAD_AUTH_REQUIRED", "Check the Civitai token and model download permissions in the notebook. Gated Hugging Face downloads are unavailable.", 403)
        if response.status_code != 200:
            raise BridgeError("MODEL_DOWNLOAD_HTTP", f"Model download returned HTTP {response.status_code}.", 502)
        content_type = response.headers.get("Content-Type", "").lower()
        if "text/" in content_type or "json" in content_type or "html" in content_type:
            raise BridgeError("MODEL_DOWNLOAD_NOT_A_MODEL", "The link returned a web page instead of a model file.")
        length = int(response.headers.get("Content-Length", 0))
        if length > MAX_MODEL:
            raise BridgeError("MODEL_TOO_LARGE")
        if shutil.disk_usage(dest.parent).free < max(length, 1024**3) + DISK_RESERVE:
            raise BridgeError("DISK_SPACE_LOW", "Not enough space for this model and working files.", 507)
        done, started = 0, time.monotonic()
        with partial.open("xb") as output:
            for chunk in response.iter_content(1024 * 1024):
                if cancelled.is_set():
                    raise BridgeError("CANCELLED")
                if not chunk:
                    continue
                done += len(chunk)
                if done > MAX_MODEL or shutil.disk_usage(dest.parent).free < DISK_RESERVE:
                    raise BridgeError("DISK_SPACE_LOW", "Download stopped before the runtime disk filled up.", 507)
                output.write(chunk)
                update(done, length, int(done / max(0.01, time.monotonic() - started)))
            output.flush()
            os.fsync(output.fileno())
        if done == 0 or (length and done != length):
            raise BridgeError("MODEL_DOWNLOAD_INCOMPLETE")
        # Safetensors begins with a bounded JSON metadata header, not a pickle.
        with partial.open("rb") as handle:
            header_len = int.from_bytes(handle.read(8), "little")
            if header_len < 2 or header_len > min(done - 8, 100 * 1024**2):
                raise BridgeError("MODEL_DOWNLOAD_NOT_A_MODEL")
            header = json.loads(handle.read(header_len))
            if not isinstance(header, dict) or not any(isinstance(v, dict) and "data_offsets" in v for v in header.values()):
                raise BridgeError("MODEL_DOWNLOAD_NOT_A_MODEL")
        os.replace(partial, dest)
    finally:
        partial.unlink(missing_ok=True)
        if response is not None:
            response.close()
        if http is None:
            session.close()


def build_request(settings: dict) -> dict:
    # This bridge intentionally accepts the public desktop settings contract only.
    fields = {"prompt": "prompt", "negativePrompt": "negative_prompt", "styleSelections": "style_selections",
              "performanceSelection": "performance_selection", "aspectRatio": "aspect_ratios_selection",
              "imageNumber": "image_number", "sharpness": "sharpness", "guidanceScale": "guidance_scale",
              "refinerSwitch": "refiner_switch", "outputFormat": "output_format"}
    result = {dest: settings[src] for src, dest in fields.items() if src in settings}
    if not str(settings.get("baseModelName", "")).strip():
        raise BridgeError("CHECKPOINT_REQUIRED")
    result["base_model_name"] = safe_name(settings["baseModelName"])
    refiner = settings.get("refinerModelName") or "None"
    result["refiner_model_name"] = "None" if refiner == "None" else safe_name(refiner)
    result["loras"] = [{"enabled": True, "model_name": safe_name(x["model_name"]), "weight": x["weight"]}
                       for x in settings.get("loras", []) if x.get("enabled") and x.get("model_name") not in (None, "", "None")]
    if len(result["loras"]) > 5:
        raise BridgeError("LORA_LIMIT", "This engine supports five LoRA slots.")
    count = result.get("image_number", 1)
    if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 32:
        raise BridgeError("IMAGE_COUNT_LIMIT", "Request between 1 and 32 images; they run sequentially.")
    result.update(image_seed=-1 if settings.get("randomSeed", True) else settings.get("imageSeed", -1),
                  async_process=True, require_base64=False, disable_preview=False, disable_intermediate_results=False)
    return result


def image_edit_request(request: dict, edit: dict):
    if not isinstance(edit, dict) or not isinstance(edit.get("prompt", ""), str):
        raise BridgeError("IMAGE_EDIT_INVALID")
    encoded = edit.get("imageBase64")
    if not isinstance(encoded, str) or len(encoded) > 2_800_000:
        raise BridgeError("IMAGE_EDIT_INVALID")
    try:
        image = base64.b64decode(encoded, validate=True)
    except (ValueError, TypeError):
        raise BridgeError("IMAGE_EDIT_INVALID") from None
    if not image.startswith(b"\xff\xd8\xff") or len(image) > 2 * 1024 * 1024:
        raise BridgeError("IMAGE_EDIT_INVALID")
    weights = {"close": 0.9, "balanced": 0.6, "free": 0.35}
    strength = edit.get("strength", "balanced")
    if not isinstance(strength, str) or strength not in weights:
        raise BridgeError("IMAGE_EDIT_INVALID")
    request["prompt"] = ", ".join(x.strip() for x in (request.get("prompt", ""), edit.get("prompt", "")) if x.strip())
    payload = dict(request)
    payload["save_extension"] = payload.pop("output_format", "png")
    payload["image_prompts"] = [{"cn_img": encoded, "cn_type": "ImagePrompt",
                                 "cn_stop": 0.5, "cn_weight": weights[strength]}]
    return payload


def inpaint_request(request: dict, edit: dict):
    if not isinstance(edit, dict) or edit.get("mode") not in ("modify", "remove") or not isinstance(edit.get("prompt"), str):
        raise BridgeError("INPAINT_INVALID")
    for key in ("imageBase64", "maskBase64"):
        value = edit.get(key)
        if not isinstance(value, str) or not value or len(value) > 7 * 1024 * 1024:
            raise BridgeError("INPAINT_INVALID")
        try:
            decoded = base64.b64decode(value, validate=True)
        except (ValueError, TypeError):
            raise BridgeError("INPAINT_INVALID") from None
        if not decoded.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
            raise BridgeError("INPAINT_INVALID")
    if edit["mode"] == "modify" and not edit["prompt"].strip():
        raise BridgeError("INPAINT_INVALID")
    result = dict(request)
    result["save_extension"] = "png"
    result.pop("output_format", None)
    result.update(input_image=edit["imageBase64"], input_mask=edit["maskBase64"],
                  image_number=1, image_prompts=[], outpaint_selections=[],
                  prompt=edit["prompt"].strip() if edit["mode"] == "remove" else request.get("prompt", ""),
                  inpaint_additional_prompt=edit["prompt"].strip() if edit["mode"] == "modify" else "")
    return result


def validate_proxy_body(body: bytes, content_type: str) -> dict:
    """Block upstream URL fetching and webhook/custom-model escape hatches."""
    if "application/json" in content_type:
        data = json.loads(body or b"{}")
    elif "multipart/form-data" in content_type:
        msg = BytesParser(policy=email_policy).parsebytes(b"Content-Type: " + content_type.encode() + b"\r\n\r\n" + body)
        data = {}
        for part in msg.iter_parts():
            name = part.get_param("name", header="content-disposition")
            if name and not part.get_filename():
                data[name] = part.get_payload(decode=True).decode("utf-8", errors="strict")
    elif not body:
        return {}
    else:
        raise BridgeError("CONTENT_TYPE_UNSUPPORTED")
    if not isinstance(data, dict):
        raise BridgeError("BAD_REQUEST")
    for key, value in data.items():
        if key in {"webhook_url", "loras_custom_urls"} and value not in (None, "", []):
            raise BridgeError("REMOTE_INPUT_UNSUPPORTED", "Upload image bytes and prepare models through the application.")
        if key in IMAGE_FIELDS and isinstance(value, str) and value.strip().lower().startswith(("http:", "https:", "file:", "ftp:")):
            raise BridgeError("REMOTE_INPUT_UNSUPPORTED", "Upload the image itself rather than a URL.")
        if key in {"base_model_name", "refiner_model_name"} and value not in (None, "", "None"):
            model_relative(value)
    if "image_prompts" in data:
        prompts = data["image_prompts"]
        if not isinstance(prompts, list) or len(prompts) > 4:
            raise BridgeError("IMAGE_EDIT_INVALID")
        for prompt in prompts:
            if not isinstance(prompt, dict):
                raise BridgeError("IMAGE_EDIT_INVALID")
            value = prompt.get("cn_img")
            if value is not None:
                image_edit_request({}, {"imageBase64": value})
    loras = data.get("loras", [])
    if isinstance(loras, str):
        loras = json.loads(loras)
    if not isinstance(loras, list) or len(loras) > 5:
        raise BridgeError("LORA_LIMIT")
    for lora in loras:
        if lora.get("enabled", True) and lora.get("model_name") not in (None, "", "None"):
            model_relative(lora["model_name"])
    if "image_number" in data:
        count = int(data["image_number"])
        if not 1 <= count <= 32:
            raise BridgeError("IMAGE_COUNT_LIMIT", "Request between 1 and 32 sequential images.")
    return data


class Backend:
    def __init__(self, root: Path):
        self.root, self.process, self.log = root, None, None
        self.base = "http://127.0.0.1:8888"
        self.ready = False
        self.profile = "normal-vram"

    def call(self, method, path, *, body=None, headers=None, json_body=None, files=None, data=None, limit=MAX_BODY):
        if not path.startswith("/") or path.startswith("//"):
            raise BridgeError("UPSTREAM_PATH_INVALID")
        with requests.Session() as session:
            session.trust_env = False
            with session.request(method, self.base + path, data=data if data is not None else body,
                                 json=json_body, files=files, headers=headers,
                                 timeout=(5, 90), allow_redirects=False, stream=True) as response:
                payload = bytearray()
                for chunk in response.iter_content(65536):
                    payload.extend(chunk)
                    if len(payload) > limit:
                        raise BridgeError("UPSTREAM_RESPONSE_TOO_LARGE", status=502)
                return response.status_code, response.headers.get("Content-Type", "application/octet-stream"), bytes(payload)

    def json(self, method, path, **kwargs):
        status, _, raw = self.call(method, path, **kwargs)
        if status >= 400:
            raise BridgeError("ENGINE_HTTP_ERROR", f"Fooocus returned HTTP {status}: {raw[:1600].decode(errors='replace')}", 502)
        try:
            return json.loads(raw)
        except ValueError:
            raise BridgeError("ENGINE_RESPONSE_INVALID", "Fooocus returned an unreadable response.", 502) from None

    def start(self, economical=False):
        self.stop()
        specs = collect_specs()
        profile = check_resources(self.root, specs, startup=True)
        if economical:
            if specs["ramAvailableMb"] < 8000:
                raise BridgeError("RESOURCES_INSUFFICIENT", "VRAM recovery requires more free system RAM.", 503)
            profile = "low-vram"
        self.profile, self.ready = profile, False
        log_path = self.root / "bridge-engine.log"
        log_path.touch(mode=0o600, exist_ok=True)
        os.chmod(log_path, 0o600)
        self.log = log_path.open("wb")
        args = [sys.executable, "main.py", "--host", "127.0.0.1", "--port", "8888", "--skip-pip",
                "--preset", "anime", "--queue-size", "1", "--queue-history", "4",
                "--always-" + profile]
        # Do not use --disable-image-log: this pinned Fooocus version puts final
        # images in temp_path with that flag, and its API excludes those files.
        # No auth secret in process arguments or upstream logs.
        env = {k: v for k, v in os.environ.items() if k not in {"PIKSELVRA_COLAB_TOKEN", "CIVITAI_API_TOKEN"}}
        env["PYTHONUNBUFFERED"] = "1"
        # Colab's inline backend belongs to its notebook Python environment.
        # The isolated API is headless and must not import notebook-only modules.
        env["MPLBACKEND"] = "Agg"
        self.process = subprocess.Popen(args, cwd=self.root, env=env, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
        deadline = time.monotonic() + 1200
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise BridgeError("ENGINE_START_FAILED", "Fooocus could not start. Open bridge-engine.log in Colab for dependency or download details.", 503)
            try:
                status, _, _ = self.call("GET", "/ping")
                if status == 200:
                    self.ready = True
                    return
            except (BridgeError, requests.RequestException):
                pass
            time.sleep(2)
        self.stop()
        raise BridgeError("ENGINE_START_TIMEOUT", "Fooocus startup exceeded 20 minutes; inspect the Colab log.", 503)

    def stop(self):
        self.ready = False
        if self.process is not None and self.process.poll() is None:
            os.killpg(self.process.pid, signal.SIGTERM)
            try:
                self.process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                os.killpg(self.process.pid, signal.SIGKILL)
                self.process.wait(timeout=8)
        if self.log:
            self.log.close()
        self.process, self.log = None, None

    def oom_since(self, offset):
        path = self.root / "bridge-engine.log"
        try:
            with path.open("rb") as handle:
                handle.seek(max(offset, path.stat().st_size - 256 * 1024))
                tail = handle.read(256 * 1024).decode(errors="replace").lower()
            return any(x in tail for x in ("out of memory", "outofmemoryerror", "cuda oom"))
        except OSError:
            return False


@dataclass
class Job:
    id: str = field(default_factory=lambda: "job-" + uuid.uuid4().hex)
    status: str = "queued"
    phase: str = "preparing"
    progress: int = 0
    message: str = ""
    error: str | None = None
    images: list = field(default_factory=list)
    seeds: list = field(default_factory=list)
    cancel: threading.Event = field(default_factory=threading.Event)
    created: float = field(default_factory=time.monotonic)
    download: dict = field(default_factory=dict)
    upstream: str = ""

    def view(self):
        return {"id": self.id, "status": self.status, "phase": self.phase, "progress": self.progress,
                "message": self.message, "error": self.error, "imageCount": len(self.images), "seeds": self.seeds[:],
                "previewBase64": None, "downloadFileName": "", "downloadProgress": 0,
                "downloadedBytes": 0, "totalBytes": 0, "bytesPerSecond": 0, **self.download}


class Bridge:
    def __init__(self, backend: Backend, token: str):
        if len(token) < 32:
            raise ValueError("A random session token of at least 32 characters is required")
        self.backend, self.token = backend, token
        self.session = str(uuid.uuid4())
        self.work = threading.Lock()
        self.jobs_lock = threading.RLock()
        self.cleanup_lock = threading.Lock()
        self.jobs = {}
        self.proxy_job = None

    def health(self):
        return {"ok": self.backend.ready, "id": self.session, "sessionId": self.session, "protocolVersion": 1,
                "adapterRevision": ADAPTER_REVISION, "name": "Google Colab", "capabilities": ["fooocus", "image-prompt", "image-prompt-v2", "inpaint-v2"], "busy": self.work.locked(),
                "allowModelDownload": True, "memoryProfile": self.backend.profile,
                "limitations": ["No PixAI", "Civitai or public Hugging Face safetensors downloads", "One active operation", "Temporary runtime storage"]}

    def sweep(self):
        if not self.cleanup_lock.acquire(blocking=False):
            return
        try:
            self._sweep()
        finally:
            self.cleanup_lock.release()

    def _sweep(self):
        with self.jobs_lock:
            finished = [j for j in self.jobs.values() if j.status not in ("running", "queued")]
            finished.sort(key=lambda j: j.created, reverse=True)
            budget = 0
            for i, job in enumerate(finished):
                budget += sum(len(x) for x in job.images)
                if i >= 4 or time.monotonic() - job.created > JOB_TTL or budget > RESULT_BUDGET:
                    self.jobs.pop(job.id, None)
        # Only generated images inside the owned API output tree; never model files.
        outputs = self.backend.root / "outputs" / "files"
        files = []
        for path in outputs.glob("*/*"):
            try:
                if path.is_file() and not path.is_symlink():
                    files.append((path, path.stat()))
            except FileNotFoundError:
                continue
        files.sort(key=lambda item: item[1].st_mtime, reverse=True)
        total = 0
        for p, stat in files:
            total += stat.st_size
            if (time.time() - stat.st_mtime > JOB_TTL or total > RESULT_BUDGET) and not self.work.locked():
                p.unlink(missing_ok=True)

    def ensure_models(self, links: list, job: Job):
        if not isinstance(links, list) or len(links) > 16:
            raise BridgeError("MODEL_LIST_INVALID")
        for link in links:
            if job.cancel.is_set():
                raise BridgeError("CANCELLED")
            role = link.get("role")
            if role not in ("checkpoint", "refiner", "lora"):
                raise BridgeError("MODEL_ROLE_INVALID")
            relative = model_relative(link.get("fileName") or link.get("engineName") or "")
            name = str(relative)
            directory = self.backend.root / "repositories" / "Fooocus" / "models" / ("loras" if role == "lora" else "checkpoints")
            directory.mkdir(parents=True, exist_ok=True)
            target = directory / relative
            if target.is_symlink() or not target.resolve().is_relative_to(directory.resolve()):
                raise BridgeError("MODEL_FILENAME_INVALID")
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_file() and target.stat().st_size > 8:
                continue
            url = link.get("downloadUrl") or ""
            if not url:
                version = link.get("versionId")
                if isinstance(version, int) and version > 0:
                    url = f"https://civitai.com/api/download/models/{version}"
                else:
                    raise BridgeError("MODEL_LINK_MISSING", f"Missing public download link for {name}.")
            job.phase, job.message = "downloading", "Downloading " + name
            def update(done, total, speed):
                job.download = {"downloadFileName": name, "downloadProgress": int(done * 100 / total) if total else 0,
                                "downloadedBytes": done, "totalBytes": total, "bytesPerSecond": speed}
            model_download(url, target, job.cancel, update)
        job.download = {}

    def verify_models(self, request: dict):
        inventory = self.backend.json("GET", "/v1/engines/all-models")
        def resolve(name, available):
            if name in available:
                return name
            matches = [x for x in available if safe_name(x).casefold() == safe_name(name).casefold()]
            if len(matches) == 1:
                return matches[0]
            raise BridgeError("MODEL_LINK_MISSING", "Model unavailable or ambiguous on Colab: " + str(name))
        for key in ("base_model_name", "refiner_model_name"):
            name = request.get(key, "None")
            if name and name != "None":
                request[key] = resolve(name, inventory.get("model_filenames", []))
        for lora in request.get("loras", []):
            if lora.get("enabled", True) and lora.get("model_name") not in (None, "", "None"):
                lora["model_name"] = resolve(lora["model_name"], inventory.get("lora_filenames", []))

    def new_job(self, payload: dict):
        if not self.backend.ready:
            raise BridgeError("ENGINE_NOT_READY", status=503)
        if not self.work.acquire(blocking=False):
            raise BridgeError("HOST_BUSY", "This runtime is already processing a task.", 409)
        job = Job()
        with self.jobs_lock:
            self.jobs[job.id] = job
        threading.Thread(target=self.run_job, args=(job, payload), daemon=True).start()
        return {"id": job.id}

    def poll_engine(self, job: Job, upstream: str):
        job.upstream = upstream
        deadline = time.monotonic() + JOB_TIMEOUT
        terminal, failures = False, 0
        try:
            while time.monotonic() < deadline:
                if job.cancel.is_set():
                    # Restart kills owned GPU work before admitting another job.
                    terminal = True
                    self.backend.start()
                    raise BridgeError("CANCELLED")
                try:
                    data = self.backend.json("GET", "/v1/generation/query-job?job_id=" + upstream)
                    failures = 0
                except (requests.RequestException, BridgeError):
                    failures += 1
                    if failures >= 3:
                        raise BridgeError("ENGINE_STATE_UNKNOWN", "Fooocus stopped responding. The worker was stopped; run the notebook again.", 502) from None
                    time.sleep(1)
                    continue
                stage = str(data.get("job_stage", "")).upper()
                job.progress = min(99, max(0, int(data.get("job_progress", 0))))
                job.message = str(data.get("job_status") or "Generating image")[:1000]
                if stage in ("ERROR", "FAILED"):
                    terminal = True
                    raise BridgeError("ENGINE_GENERATION_FAILED", job.message, 502)
                results = data.get("job_result") or []
                if stage == "SUCCESS":
                    terminal = True
                    if not results:
                        raise BridgeError("ENGINE_EMPTY_RESULT", "Fooocus completed without returning an image.", 502)
                    for item in results:
                        reason = str(item.get("finish_reason", "")).upper()
                        if "ERROR" in reason or not (item.get("url") or item.get("base64")):
                            raise BridgeError("ENGINE_GENERATION_FAILED", reason or job.message, 502)
                    return results
                time.sleep(1)
            terminal = True
            self.backend.start()
            raise BridgeError("ENGINE_TIMEOUT", "Generation exceeded 30 minutes. The worker was restarted.", 504)
        finally:
            if not terminal:
                # A lost poll response is not evidence that GPU work completed.
                self.backend.stop()

    def image(self, item):
        if item.get("base64"):
            raw = item["base64"].split(",", 1)[-1]
            if len(raw) > MAX_IMAGE * 4 // 3 + 16:
                raise BridgeError("IMAGE_TOO_LARGE")
            return base64.b64decode(raw, validate=True)
        path = self.output_path(item.get("url", ""))
        code, _, data = self.backend.call("GET", path, limit=MAX_IMAGE)
        if code != 200:
            raise BridgeError("RESULT_DOWNLOAD_FAILED", status=502)
        return data

    def output_path(self, value):
        parsed = urlsplit(value)
        if parsed.scheme and (parsed.scheme != "http" or parsed.netloc != "127.0.0.1:8888"):
            raise BridgeError("RESULT_URL_INVALID", status=502)
        if parsed.query or parsed.fragment or not FILE_PATH.fullmatch(parsed.path):
            raise BridgeError("RESULT_URL_INVALID", status=502)
        return parsed.path

    def run_job(self, job: Job, payload: dict):
        try:
            job.status = "running"
            check_resources(self.backend.root)
            kind = payload.get("kind", "generate")
            if kind not in ("generate", "prepare-models", "ensure-fooocus"):
                raise BridgeError("OPERATION_UNSUPPORTED")
            request = build_request(payload.get("settings", {})) if kind == "generate" else None
            self.ensure_models(payload.get("models", []), job)
            if request:
                self.verify_models(request)
                inpaint = inpaint_request(request, payload["inpaint"]) if payload.get("inpaint") is not None else None
                edit_request = image_edit_request(request, payload["imageEdit"]) if payload.get("imageEdit") is not None and not inpaint else None
                for attempt in range(2):
                    log_path = self.backend.root / "bridge-engine.log"
                    log_offset = log_path.stat().st_size if log_path.is_file() else 0
                    try:
                        job.phase = "inpainting" if inpaint else "generating"
                        job.upstream = ""
                        if inpaint:
                            reply = self.backend.json("POST", "/v2/generation/image-inpaint-outpaint", json_body=inpaint)
                        elif edit_request:
                            reply = self.backend.json("POST", "/v2/generation/image-prompt", json_body=edit_request)
                        else:
                            reply = self.backend.json("POST", "/v1/generation/text-to-image", json_body=request)
                        upstream = str(reply.get("job_id", ""))
                        if not re.fullmatch(r"[A-Za-z0-9_-]{1,120}", upstream):
                            raise BridgeError("ENGINE_RESPONSE_INVALID")
                        results = self.poll_engine(job, upstream)
                        break
                    except BridgeError as error:
                        oom = any(x in str(error).lower() for x in ("out of memory", "cuda oom")) or self.backend.oom_since(log_offset)
                        if attempt or not oom:
                            raise
                        job.message = "Recovering GPU memory; retrying the same settings once"
                        self.backend.start(economical=True)
                settings = payload["settings"]
                if not inpaint and settings.get("improveQuality") and settings.get("upscaleLevel", "Disabled") != "Disabled":
                    enhanced = []
                    job.phase = "upscaling"
                    for item in results:
                        form = {k: json.dumps(v) if isinstance(v, (list, dict, bool)) else str(v) for k, v in request.items()}
                        form.update(style_selections=",".join(request.get("style_selections", [])), uov_method=settings["upscaleLevel"], image_number="1", image_seed="-1")
                        form.pop("require_base64", None)
                        job.upstream = ""
                        reply = self.backend.json("POST", "/v1/generation/image-upscale-vary", data=form,
                                                  files={"input_image": ("source.png", self.image(item), "image/png")})
                        enhanced.extend(self.poll_engine(job, str(reply["job_id"])))
                    results = enhanced
                for item in results:
                    image = self.image(item)
                    if sum(len(x) for x in job.images) + len(image) > RESULT_BUDGET:
                        job.images.clear()
                        raise BridgeError("RESULT_BUDGET_EXCEEDED", "This result set is too large. Request fewer images or a smaller upscale.", 413)
                    job.images.append(image)
                    job.seeds.append(str(item.get("seed", "")))
            if job.cancel.is_set():
                raise BridgeError("CANCELLED")
            job.status, job.phase, job.progress, job.message = "done", "done", 100, "Ready"
        except Exception as error:
            if job.phase in ("generating", "upscaling", "inpainting") and not job.upstream:
                self.backend.stop()
            code = error.code if isinstance(error, BridgeError) else "BRIDGE_OPERATION_FAILED"
            job.status = "cancelled" if code == "CANCELLED" else "error"
            job.error = code + ": " + self.redact(str(error))
            job.message = code
        finally:
            self.work.release()
            self.sweep()

    def redact(self, text):
        text = text.replace(self.token, "[redacted]")
        secret = os.environ.get("CIVITAI_API_TOKEN", "")
        if secret:
            text = text.replace(secret, "[redacted]")
        # Signed model links must never be shown in diagnostics.
        return re.sub(r"https?://[^\s<>\"']+", "[remote URL]", text)[:3000]

    def rewrite(self, data):
        if isinstance(data, list):
            return [self.rewrite(x) for x in data]
        if isinstance(data, dict):
            return {k: self.rewrite(v) for k, v in data.items()}
        if isinstance(data, str) and (data.startswith(self.backend.base + "/files/") or data.startswith("/files/")):
            # Keep Fooocus's relative path shape. The desktop native adapter
            # adds /v1/fooocus once when fetching this authenticated image.
            return self.output_path(data)
        return data

    def proxy(self, method, path, body, content_type):
        parsed = urlsplit(path)
        route = parsed.path
        if (method == "GET" and route not in PROXY_GET and not FILE_PATH.fullmatch(route)) or (method == "POST" and route not in PROXY_POST):
            raise BridgeError("PROXY_ROUTE_UNSUPPORTED", status=404)
        # Query API permits only job id and preview flag, never arbitrary target URLs.
        allowed_query = {"image_type"} if route == "/v1/tools/describe-image" else {"job_id", "require_step_preivew", "require_step_preview"}
        query = parse_qs(parsed.query)
        if any(k not in allowed_query for k in query):
            raise BridgeError("PROXY_QUERY_UNSUPPORTED")
        if "image_type" in query and query["image_type"] not in (["Photo"], ["Anime"]):
            raise BridgeError("DESCRIBE_TYPE_INVALID")
        data = validate_proxy_body(body, content_type) if method == "POST" else {}
        if route == "/v2/generation/image-inpaint-outpaint":
            inpaint_request(data, {"imageBase64": data.get("input_image"), "maskBase64": data.get("input_mask"),
                                   "mode": "remove", "prompt": ""})
        heavy = route in {"/v2/generation/image-inpaint-outpaint", "/v2/generation/image-prompt", "/v1/generation/text-to-image", "/v1/generation/image-upscale-vary", "/v1/tools/describe-image"}
        acquired = False
        if heavy:
            if not self.backend.ready:
                raise BridgeError("ENGINE_NOT_READY", "Run the Colab notebook again.", 503)
            if route != "/v1/tools/describe-image" and str(data.get("async_process", "true")).lower() != "true":
                raise BridgeError("ASYNC_REQUIRED", "Cloud generation must be asynchronous.")
            check_resources(self.backend.root)
            acquired = self.work.acquire(blocking=False)
            if not acquired:
                raise BridgeError("HOST_BUSY", status=409)
        dispatched = False
        try:
            if heavy and route != "/v1/tools/describe-image":
                models = {k: data[k] for k in ("base_model_name", "refiner_model_name", "loras") if k in data}
                if isinstance(models.get("loras"), str):
                    models["loras"] = json.loads(models["loras"])
                self.verify_models(models)
                if "application/json" in content_type:
                    data.update(models)
                    body = json.dumps(data).encode()
                elif "multipart/form-data" in content_type:
                    from email.policy import SMTP
                    msg = BytesParser(policy=SMTP).parsebytes(b"Content-Type: " + content_type.encode() + b"\r\n\r\n" + body)
                    for part in msg.iter_parts():
                        name = part.get_param("name", header="content-disposition")
                        if name in models and not part.get_filename():
                            value = models[name]
                            part.set_payload((json.dumps(value) if isinstance(value, list) else str(value)).encode())
                    body = msg.as_bytes().split(b"\r\n\r\n", 1)[1]
            dispatched = True
            code, mime, raw = self.backend.call(method, path, body=body or None,
                                               headers={"Content-Type": content_type} if content_type else {})
            if "json" in mime:
                result = json.loads(raw)
                if acquired and code < 400 and isinstance(result, dict) and result.get("job_id"):
                    job = Job(status="running", phase="generating")
                    self.proxy_job = job
                    def watch():
                        try:
                            self.poll_engine(job, str(result["job_id"]))
                        except Exception:
                            pass
                        finally:
                            self.proxy_job = None
                            self.work.release()
                            self.sweep()
                    threading.Thread(target=watch, daemon=True).start()
                    acquired = False
                raw = json.dumps(self.rewrite(result)).encode()
            return code, mime, raw
        except Exception:
            if acquired and dispatched:
                # Submission/description timeouts do not prove GPU completion.
                self.backend.stop()
            raise
        finally:
            if acquired:
                self.work.release()


def landing_page(accept_language=""):
    """Public static help only. No worker state, credentials or runtime URLs."""
    preferences = []
    for index, entry in enumerate(accept_language[:512].split(",")):
        parts = entry.strip().split(";")
        tag = parts[0].strip().lower().split("-")[0]
        quality = 1.0
        try:
            for parameter in parts[1:]:
                if parameter.strip().startswith("q="):
                    quality = float(parameter.strip()[2:])
        except ValueError:
            continue
        if 0 < quality <= 1:
            preferences.append((quality, -index, tag))
    language = "ru" if preferences and max(preferences)[2] == "ru" else "en"
    text = {
        "ru": ("Сервер доступен", "Вернитесь в Pikselvra AI", "Это адрес API для приложения. Генерация запускается в Pikselvra AI, а эта вкладка помогает проверить, что сервер отвечает.",
               "Как подключиться", "В запущенном блокноте Colab скопируйте адрес сервера и ключ подключения.",
               "В Pikselvra AI откройте список компьютеров и выберите Google Colab.",
               "Вставьте адрес и ключ в окно подключения. Оставьте ячейку блокнота запущенной.",
               "Ключ вводится только в приложении. На этой странице вводить ничего не нужно.", "Подключение через Google Colab"),
        "en": ("Server reachable", "Return to Pikselvra AI", "This is an API address for the app. Start generation in Pikselvra AI; this browser page confirms that the server responds.",
               "How to connect", "Copy the server address and connection key from your running Colab notebook.",
               "In Pikselvra AI, open the computer picker and choose Google Colab.",
               "Paste the address and key into the connection dialog. Keep the notebook cell running.",
               "Enter the key only in the app. There is nothing to enter on this page.", "Google Colab connection"),
    }[language]
    badge, title, description, steps, first, second, third, note, footer = text
    return f"""<!doctype html>
<html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pikselvra AI · Google Colab</title><style>
*{{box-sizing:border-box}}html{{color-scheme:dark}}body{{margin:0;min-height:100vh;min-height:100svh;display:grid;place-items:center;padding:32px 20px;background:radial-gradient(ellipse at 18% 0%,#292039 0,transparent 58%),#101014;color:#f2eff8;font:16px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
main{{width:min(100%,600px);padding:38px;border:1px solid #37313f;border-radius:28px;background:#1a1921;box-shadow:0 24px 80px #0004}}
.brand{{display:flex;align-items:center;gap:12px;font-weight:650;letter-spacing:-.02em}}.logo{{display:grid;place-items:center;width:42px;height:42px;background:#302542;border-radius:13px;color:#cbb6ff;font-size:23px}}.badge{{display:inline-flex;align-items:center;gap:8px;margin-top:30px;padding:5px 11px;border:1px solid #395346;border-radius:99px;background:#23332c;color:#b8e3c8;font-size:13px}}.dot{{width:6px;height:6px;border-radius:50%;background:#a9dfbf}}
h1{{font-size:clamp(25px,5vw,34px);line-height:1.2;letter-spacing:-.035em;margin:19px 0 14px}}p{{color:#aba5b8;margin:0}}h2{{font-size:14px;margin:27px 0 13px;color:#d9d3e4}}ol{{list-style:none;padding:0;margin:0;display:grid;gap:14px;counter-reset:step}}li{{counter-increment:step;display:flex;align-items:flex-start;gap:12px;color:#d8d2e0;font-size:14px}}li:before{{content:counter(step);flex:0 0 26px;height:26px;display:grid;place-items:center;border-radius:8px;background:#30283d;color:#cdb5ff;font-size:12px}}.note{{margin-top:27px;padding-top:20px;border-top:1px solid #322d3b;font-size:13px}}footer{{margin-top:22px;color:#81798e;font-size:12px}}@media(max-width:480px){{body{{padding:16px}}main{{padding:25px;border-radius:22px}}}}
</style></head><body><main><div class="brand"><span class="logo" aria-hidden="true">P</span>Pikselvra AI</div>
<div class="badge"><span class="dot" aria-hidden="true"></span>{badge}</div><h1>{title}</h1><p>{description}</p>
<h2>{steps}</h2><ol><li>{first}</li><li>{second}</li><li>{third}</li></ol><p class="note">{note}</p><footer>{footer}</footer>
</main></body></html>""".encode("utf-8")


def handler_for(bridge: Bridge):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def setup(self):
            super().setup()
            self.connection.settimeout(30)

        def log_message(self, *_):
            pass  # Avoid access logs containing user prompts or tokens.

        def reply(self, status, data, mime="application/json", extra_headers=None, *, diagnostic=None):
            raw = json.dumps(data).encode() if mime == "application/json" else data
            if diagnostic:
                print(f"delivery_start {diagnostic} status={status} body_bytes={len(raw)}", file=sys.stderr, flush=True)
            self.connection.settimeout(120)
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Connection", "close")
            for name, value in (extra_headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            deadline = time.monotonic() + 120
            view = memoryview(raw)
            written = 0
            try:
                for offset in range(0, len(view), 65536):
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError("Response write deadline exceeded")
                    self.connection.settimeout(remaining)
                    chunk = view[offset:offset + 65536]
                    self.wfile.write(chunk)
                    written += len(chunk)
            except (OSError, TimeoutError) as error:
                # Count only fully acknowledged local writes, not remote receipt.
                # Never log exception strings, request URLs, headers or content.
                print(f"response_write_failed expected_bytes={len(raw)} completed_write_bytes={written} exception_class={type(error).__name__}", file=sys.stderr, flush=True)
                raise
            self.close_connection = True
            if diagnostic:
                # This confirms local socket writes, not remote client receipt.
                print(f"delivery_complete {diagnostic} status={status} body_bytes={written}", file=sys.stderr, flush=True)

        def reply_image(self, image, mime):
            # Immutable byte snapshot: no resizing, conversion, or re-encoding.
            size = len(image)
            etag = '"' + hashlib.sha256(image).hexdigest() + '"'
            headers = {"Accept-Ranges": "bytes", "ETag": etag}
            query = parse_qs(urlsplit(self.path).query, keep_blank_values=True)
            if query.get("encoding") == ["base64"]:
                # Small JSON bodies take the same transport path as working status
                # requests. Offsets refer to original bytes, never re-encoded images.
                if set(query) != {"encoding", "offset", "length"} or any(len(v) != 1 for v in query.values()):
                    raise BridgeError("IMAGE_CHUNK_INVALID")
                try:
                    start, length = int(query["offset"][0]), int(query["length"][0])
                except ValueError:
                    raise BridgeError("IMAGE_CHUNK_INVALID") from None
                if start < 0 or start >= size or not 1 <= length <= MAX_JSON_IMAGE_CHUNK:
                    raise BridgeError("IMAGE_CHUNK_INVALID")
                chunk = image[start:start + length]
                self.reply(200, {"offset": start, "total": size, "maxChunkBytes": MAX_JSON_IMAGE_CHUNK, "sha256": etag[1:-1],
                                 "contentType": mime, "data": base64.b64encode(chunk).decode("ascii")},
                           diagnostic=f"route=image transport=json offset={start} total={size}" if start == 0 or start + len(chunk) == size else None)
                return
            requested = self.headers.get("Range")
            if not requested or (self.headers.get("If-Range") and self.headers["If-Range"] != etag):
                self.reply(200, image, mime, headers, diagnostic=f"route=image transport=binary offset=0 total={size}")
                return
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", requested)
            if len(requested) > 256 or not match or not any(match.groups()) or size == 0:
                self.reply(416, b"", mime, {**headers, "Content-Range": f"bytes */{size}"})
                return
            first, last = match.groups()
            if first:
                start = int(first)
                end = min(int(last), size - 1) if last else size - 1
            else:
                suffix = int(last)
                start, end = max(0, size - suffix), size - 1
                if suffix == 0:
                    start = size
            if start >= size or end < start:
                self.reply(416, b"", mime, {**headers, "Content-Range": f"bytes */{size}"})
                return
            self.reply(206, image[start:end + 1], mime,
                       {**headers, "Content-Range": f"bytes {start}-{end}/{size}"},
                       diagnostic=f"route=image transport=range offset={start} total={size}" if start == 0 or end + 1 == size else None)

        def do_GET(self):
            self.dispatch("GET")

        def do_POST(self):
            self.dispatch("POST")

        def dispatch(self, method):
            self.connection.settimeout(30)
            # Exact root GET is static help only; every API request still passes
            # the Bearer gate, including public-looking health and file routes.
            if method == "GET" and self.path == "/":
                self.reply(200, landing_page(self.headers.get("Accept-Language", "")), "text/html; charset=utf-8", {
                    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'",
                    "Referrer-Policy": "no-referrer"})
                return
            if not hmac.compare_digest(self.headers.get("Authorization", ""), "Bearer " + bridge.token):
                self.reply(401, {"error": "UNAUTHORIZED"})
                return
            try:
                if self.headers.get("Transfer-Encoding"):
                    raise BridgeError("BODY_ENCODING_UNSUPPORTED")
                length = int(self.headers.get("Content-Length", "0"))
                if length < 0 or length > MAX_BODY:
                    raise BridgeError("BODY_TOO_LARGE", status=413)
                body = self.rfile.read(length) if length else b""
                if len(body) != length:
                    raise BridgeError("BODY_INCOMPLETE")
                path = urlsplit(self.path).path
                if unquote(path) != path or ".." in path or "\\" in path:
                    raise BridgeError("PATH_INVALID")
                if path.startswith("/v1/fooocus/"):
                    file_path = path[len("/v1/fooocus"):]
                    if method == "GET" and file_path.startswith("/files/"):
                        if not FILE_PATH.fullmatch(file_path):
                            raise BridgeError("NOT_FOUND", status=404)
                        checked = bridge.output_path(file_path)
                        root = (bridge.backend.root / "outputs" / "files").resolve()
                        target = root / checked[len("/files/"):]
                        if not target.resolve().is_relative_to(root) or target.is_symlink():
                            raise BridgeError("RESULT_URL_INVALID", status=400)
                        try:
                            with target.open("rb") as handle:
                                image = handle.read(MAX_IMAGE + 1)
                        except FileNotFoundError:
                            raise BridgeError("IMAGE_NOT_FOUND", status=404) from None
                        if len(image) > MAX_IMAGE:
                            raise BridgeError("IMAGE_TOO_LARGE", status=413)
                        self.reply_image(image, "image/" + ("jpeg" if target.suffix.lower() in (".jpg", ".jpeg") else target.suffix[1:].lower()))
                        return
                    code, mime, raw = bridge.proxy(method, self.path[len("/v1/fooocus"):], body, self.headers.get("Content-Type", ""))
                    self.reply(code, raw, mime if mime != "application/json" else "application/json; charset=utf-8")
                elif method == "GET" and path == "/v1/health":
                    self.reply(200, bridge.health())
                elif method == "GET" and path == "/v1/specs":
                    self.reply(200, collect_specs())
                elif method == "POST" and path == "/v1/jobs":
                    data = json.loads(body)
                    if not isinstance(data, dict):
                        raise BridgeError("BAD_REQUEST")
                    self.reply(200, bridge.new_job(data))
                elif path.startswith("/v1/jobs/"):
                    parts = path.split("/")
                    bridge.sweep()
                    with bridge.jobs_lock:
                        job = bridge.jobs.get(parts[3])
                        if not job:
                            raise BridgeError("JOB_NOT_FOUND", status=404)
                        if method == "GET" and len(parts) == 4:
                            response = (200, job.view(), "application/json")
                        elif method == "GET" and len(parts) == 6 and parts[4] == "images" and parts[5].isdigit():
                            index = int(parts[5])
                            if index >= len(job.images):
                                raise BridgeError("IMAGE_NOT_FOUND", status=404)
                            image = job.images[index]
                            mime = "image/png" if image.startswith(b"\x89PNG") else "image/webp" if image.startswith(b"RIFF") else "image/jpeg"
                            response = (200, image, mime)
                        elif method == "POST" and len(parts) == 5 and parts[4] == "cancel":
                            job.cancel.set()
                            response = (200, {"ok": True}, "application/json")
                        else:
                            raise BridgeError("NOT_FOUND", status=404)
                    # The immutable byte reference survives retention cleanup;
                    # socket backpressure must not block polling/cancellation.
                    if response[2].startswith("image/"):
                        self.reply_image(response[1], response[2])
                    else:
                        terminal = response[1].get("status") if isinstance(response[1], dict) else None
                        diagnostic = f"route=job-status result={terminal}" if terminal in ("done", "error", "cancelled") else None
                        self.reply(*response, diagnostic=diagnostic)
                elif path in ("/v1/describe", "/v1/describe-batch", "/v1/describe-cancel"):
                    raise BridgeError("CAPABILITY_UNAVAILABLE", "PixAI is not installed on this Colab server. Select Fooocus or another computer.", 501)
                elif method == "POST" and path == "/v1/discard":
                    raise BridgeError("DISCARD_UNSUPPORTED", "Colab outputs expire automatically; immediate discard is unavailable.", 501)
                else:
                    raise BridgeError("NOT_FOUND", status=404)
            except BridgeError as error:
                self.reply(error.status, {"error": error.code, "message": bridge.redact(str(error))})
            except (ValueError, KeyError, TypeError):
                self.reply(400, {"error": "BAD_REQUEST"})
            except requests.RequestException:
                self.reply(502, {"error": "ENGINE_UNREACHABLE", "message": "Fooocus is unavailable; check the Colab runtime."})
            except (BrokenPipeError, ConnectionResetError, TimeoutError):
                self.close_connection = True
            except Exception:
                self.reply(500, {"error": "BRIDGE_INTERNAL_ERROR"})
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-dir", type=Path, required=True)
    parser.add_argument("--port", type=int, default=7866)
    args = parser.parse_args()
    token = os.environ.get("PIKSELVRA_COLAB_TOKEN", "")
    backend = Backend(args.api_dir.resolve())
    bridge = Bridge(backend, token)
    def terminate(_signal, _frame):
        raise SystemExit(0)
    signal.signal(signal.SIGTERM, terminate)
    print(f"Bridge adapter revision={ADAPTER_REVISION}", flush=True)
    try:
        backend.start()
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(bridge))
        server.daemon_threads = True
        print("Bridge ready on loopback. Keep this notebook runtime connected.", flush=True)
        server.serve_forever()
    finally:
        backend.stop()


if __name__ == "__main__":
    main()
