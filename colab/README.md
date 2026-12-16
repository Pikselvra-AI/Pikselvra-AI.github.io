# Public Colab adapter

This directory is intentionally public, standalone integration code. It contains
no desktop application source, user models, OAuth credentials or saved tokens.
Only `Pikselvra.ipynb`, `bootstrap.py` and `bridge.py` need publishing at
`https://pikselvra-ai.github.io/colab/`.

The notebook opens directly in Colab. The first executed cell asks for an optional
Civitai token with `getpass`; the value is held in the running Python session and
the bridge process environment, never inserted into notebook source or written
to a credential file. The final cell prints a separate random connection token
and HTTPS address. Do not save or share its outputs. The saved notebook has no
outputs. Stopping the cell stops the owned server and tunnel. Rerunning while an
owned port is occupied is rejected instead of starting duplicate GPU workers.

## Runtime and protocol

Bootstrap installs an isolated Python 3.10 environment, Torch 2.1.0 / torchvision
0.16.0 CUDA 12.1 and the requirements of Fooocus-API commit
`97e6216c70c5b5ee6a90098afa1543ee8defb33d`. That commit includes its Fooocus
code directly under `repositories/Fooocus`; it is not a Git submodule. The upstream
entrypoint may download required anime engine defaults during startup. There is
no predefined list of user models. Selected missing models download on request.

The isolated server explicitly uses Matplotlib's headless `Agg` backend instead
of inheriting Colab's notebook-only inline backend. If startup fails, the notebook
shows bounded tails of both startup logs with credentials and remote URLs redacted;
logs are displayed in the user's notebook and are not uploaded to the project.

Image logging must stay enabled in this pinned Fooocus version: disabling it moves
final images into its temporary folder, which its API excludes from returned
results. The API moves accepted final images into its served output directory.
Fooocus diagnostic and HTML logs can contain prompts/model names and remain in
the user's Colab runtime until it is cleared; they are not exposed by the bridge.

The bridge binds to loopback; a Cloudflare Quick Tunnel provides temporary HTTPS.
Cloudflared 2026.12.0's Linux amd64 SHA256 was checked against the official GitHub
release API on 2026-12-16:
`55a73f40dfac9bee4a3bde83d8e8ff9364ba35816c4921adca949dc4fb9ba3ef`.
Bootstrap verifies downloaded cloudflared and bridge bytes before use. The
notebook verifies bootstrap bytes. Updates therefore require all three assets
to be published together.

Supported authenticated routes:

- `GET /v1/health`, `GET /v1/specs`: session/protocol version, Fooocus capability,
  busy flag and actual GPU/RAM information.
- `POST /v1/jobs`: `generate` (default), `prepare-models`, `ensure-fooocus`.
  Generation accepts public desktop `settings` and `models` payloads; text-to-image
  and optional upscale preserve requested settings. Results are polled at
  `GET /v1/jobs/{id}` and fetched from `/v1/jobs/{id}/images/{index}`.
- `POST /v1/jobs/{id}/cancel`: cancels download or restarts the owned GPU worker
  to ensure no prior generation continues before admitting another task.
- `/v1/fooocus/*`: explicit allowlist of Fooocus ping/models/styles, asynchronous
  generation/upscale, query-job, stop/control and synchronous image description.
  Multipart images are supported. Output URLs stay `/files/...`; the native
  desktop adapter adds the authenticated proxy prefix once.

PixAI returns `501 CAPABILITY_UNAVAILABLE`, never silently uses another device.
Immediate `/v1/discard` returns `501 DISCARD_UNSUPPORTED`; generated outputs are
temporary and expire under the retention limits instead. Clients must treat this
as an unsupported optional operation, rather than promising immediate erasure.

## Resource and security limits

One operation owns the GPU at a time, including descriptions. Startup checks GPU,
available RAM and disk. Fooocus's normal memory manager handles typical cases;
the T4-style profile with ample VRAM and limited RAM uses high-VRAM mode as
recommended by upstream. Resident model allocations do not count as a second
startup requirement on each request. Text-to-image OOM may retry once with the
same seed/settings and an economical profile if sufficient system RAM exists.
No resolution, refiner, LoRA or quality setting is silently dropped. This is a
conservative admission policy, not a guarantee against OOM for arbitrary models.
If upstream task state becomes unknown, the worker is stopped before the GPU
lock is released. Rerun the notebook to reconnect. Generation timeout is 30 min;
startup may take 20 min. Synchronous Fooocus description is limited by the 90 s
upstream request timeout and may fail while models warm up. PixAI is unavailable.

Every exposed route requires a constant-time compared Bearer token. Tokens are
never accepted in URLs. No CORS access is enabled. Upstream Fooocus is reachable
only over loopback. Only Civitai or public Hugging Face safetensors model links and
their allowlisted signed storage redirects are accepted; every redirect is checked
for HTTPS, public DNS and permitted origin. Civitai credentials are attached only
to exact Civitai API origins and never to HF or object storage. Signed redirect
queries are preserved byte for byte. Model writes use temporary files, validation
and atomic rename; cancellation removes partial files. Relative subdirectories
are checked against path traversal and symlink escape. URL image inputs, webhooks
and arbitrary upstream model URL fetches are rejected; clients upload image bytes.

HTTP request/image limit: 32 MiB. Model limit: 12 GiB; disk reserve: 3 GiB.
Image downloads support authenticated single HTTP byte ranges on both job-result
and Fooocus file routes. Each response includes `Accept-Ranges: bytes` and a quoted
SHA256 `ETag` of the complete original bytes. Valid ranges return 206 with exact
`Content-Range`; invalid, unsatisfiable or multiple ranges return 416 with
`Content-Range: bytes */size`. A missing Range returns the full 200 response.
An `If-Range` ETag mismatch also returns the complete 200 response. Clients may
reassemble 256 KiB chunks and verify the full SHA256 without regenerating the
image. Every chunk requires the Bearer header. Proxy images are read from the
owned `outputs/files` tree directly, preserving the original encoded file;
there is no quality change or re-encoding. Request reads use a 30 s socket timeout;
response writes use 64 KiB chunks and a 120 s total deadline. Socket writes never
hold the job-registry lock, so polling and cancellation remain available during
a stalled download. A cancellation request on an already completed job does not
erase or change its result bytes. Existing retention/size limits still apply.
Body-write failures emit only expected byte count, completed local write byte
count and exception class to the bridge log. These counters do not prove remote
receipt. Request URLs, headers, prompts, tokens and raw exception text are omitted.
Generation requests accept 1–32 sequential images, matching the desktop setting.
Returned result sets: at most 256 MiB; oversized sets fail explicitly. Last four
completed bridge jobs and temporary upstream outputs expire after an hour and
under a 256 MiB output budget. Runtime model cache persists only for that Colab
session and is limited by available disk. There is no cross-session cloud storage.
Do not treat temporary outputs as a backup.

Google processes notebook/runtime data, Cloudflare terminates tunnel TLS, and
model hosts receive downloads. This is not end-to-end encryption through
Cloudflare. Colab external web UI restrictions require an appropriate paid
compute-unit balance. No anti-idle traffic or restriction bypass is implemented.
Paid plans do not guarantee GPU allocation, unlimited runtime or model support.

Primary references: [Colab FAQ](https://research.google.com/colaboratory/faq.html),
[Fooocus Colab resources](https://github.com/lllyasviel/Fooocus#colab),
[Fooocus-API](https://github.com/mrhan1993/Fooocus-API),
[Cloudflare Quick Tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/),
[verified cloudflared release](https://github.com/cloudflare/cloudflared/releases/tag/2026.12.0).

## Validation and maintenance

Run `python3 integrations/colab/refresh_notebook.py` after **any** bridge or
bootstrap edit, then publish the three generated assets together. This refreshes
both hashes and recreates an output-free notebook. Keep the public website copy
byte-identical to these files.

Install `requests` and `psutil` for local tests, then run:

```sh
python3 -m unittest discover -s integrations/colab/tests -v
python3 -m py_compile integrations/colab/bridge.py integrations/colab/bootstrap.py
```

Tests use local HTTP servers with a mock Fooocus engine and mocked downloads;
they cover protocol/auth/busy/results, traversal/SSRF, signed redirects, credential
scoping, cancellation, resource profiles, worker failure handling and notebook
hashes. They do not execute the notebook, install/run the real GPU engine or
prove current Colab/CUDA/model compatibility. A real paid Colab GPU E2E smoke test
is still required before describing this integration as verified in Colab.

Image delivery starts with an authenticated 64 KiB base64 JSON envelope and negotiates up to 1 MiB per later envelope, with original-byte
offsets, total length and SHA256. This avoids dependence on intermediary binary
response handling and does not change the image format or quality. Each chunk
requires the same Bearer credential. Original binary ranges remain supported for
older applications. The app preserves only whitelisted numeric transfer counters
and fixed stage/error names in diagnostics; prompts, connection URLs and tokens
are not included. The JSON client path requires rebuilding the desktop app as
well as opening the refreshed notebook. Updating the notebook alone does not
update an installed app.

Tunnel provisioning HTTP 429 is distinct from image delivery and generation.
Bootstrap makes at most three provisioning attempts. Explicit creation throttles
wait 60–75 seconds, then 120–135 seconds, without restarting Fooocus during the
wait. These local delays do not predict the provider's limit-reset time. Other
startup errors fail immediately with a bounded, redacted tunnel-log tail. A
90-second address-discovery timeout stops the owned tunnel process. Terminal
failure cleans up owned processes; no automatic runtime reset, alternate identity
or limit bypass is attempted. This bootstrap-only change needs a fresh notebook,
not another desktop app rebuild.

Delivery diagnostics print the public adapter-source revision at startup and
include it in authenticated health responses. Terminal job-status responses and
first/final image chunks log local write start/completion with fixed labels and
numeric counters. A completed local write does not prove receipt by the desktop.
Tokens, URLs, job IDs, prompts, image contents and image hashes are excluded from
these diagnostic lines. The desktop error includes its public build revision,
app version and safe transport counters. Submitted-task recovery keeps the task
ID/settings only in memory and continues the same task after a transient polling
failure; it does not automatically submit a replacement generation.

Verified readiness requires an authenticated public HTTPS health request matching the
local session and protocol, not merely a hostname printed by cloudflared. The
bootstrap allows up to 120 seconds for DNS/gateway propagation and never follows
a redirect with the connection key. A network-only failure keeps the owned server/tunnel alive, prints an explicit
unverified status and allows the desktop to verify its own network path.
Authentication, identity, redirect and process failures remain fatal. A public GET / landing page gives
RU/EN connection instructions only; API routes still require Bearer auth. The
root page exposes no readiness/session/specs/job information or credentials.
Connection-dialog errors preserve safe codes/counters instead of replacing all
failures with a generic connection hint. The notebook-side readiness check and
landing page do not require a desktop rebuild; richer dialog errors do.

The desktop reuses one credential-free HTTP client/connection pool for a runtime
session; Bearer auth is attached separately to each request. Registering a new
session/tunnel creates a new pool. Transfer deadlines remain bounded and are not
reset for each chunk. Negotiation keeps compatibility with 64 KiB-only adapters.
Safe timeout diagnostics identify connect/headers/body, elapsed milliseconds,
validated byte offset and total size when known. A fast connect timeout is not
evidence that the overall transfer deadline expired.

Notebook public probes use normal HTTPS/proxy environment settings, matching
component downloads; redirects with the Bearer key remain blocked and TLS
verification remains enabled. Probe failures distinguish DNS, TLS/certificate,
timeout, refused/reset connection and invalid response using fixed codes and
numeric reason codes. Raw exception strings, proxy values and credentials are
not included. A notebook unable to call its own public hostname does not prove
that the user's desktop cannot reach it. Such a failure must not tear down the
local engine or advertise verified Ready. This corrective change is notebook-only.
