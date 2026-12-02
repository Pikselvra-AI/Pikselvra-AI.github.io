# Pikselvra AI website

The public information website for **Pikselvra AI**, a desktop workspace for Fooocus image generation, cascade generation, model libraries, and batch image processing.

**Website:** https://pikselvra-ai.github.io/  
**Organization:** https://github.com/Pikselvra-AI

The desktop application's source remains in the organization's private `app` repository. This repository contains only the public website and brand assets. It contains no application source, credentials, models, or installers.

## Content

- Russian and English copy; language selection follows the browser on first visit and can be changed using the language select (also on policy pages); unsupported browser languages fall back to English.
- Generation, reusable cascade blocks, processing, selection of available checkpoints and LoRAs, LAN hosts, and settings backups.
- Interactive workflow tabs, keyboard navigation, native FAQ disclosures, and responsive layouts.
- Scroll reveals, gentle illustration motion, smooth workflow and FAQ transitions, and hover feedback. System reduced-motion preferences disable animation and preserve visible content.
- Illustrative interface artwork built with CSS. It is labeled as a concept and is not presented as an application screenshot.
- No tracking, remote fonts, build dependencies, or third-party JavaScript.

## Local preview

```sh
python3 -m http.server 4173
```

Open http://localhost:4173/ from this directory. Source files are `index.html`, `styles.css`, and `script.js`.

## Deployment

This is the organization root GitHub Pages site. The repository name must be **`Pikselvra-AI.github.io`**.

1. Enable **Settings → Pages → Source → GitHub Actions**.
2. Push to `main`, or manually run the **Deploy website** workflow.
3. The workflow publishes the landing page, privacy/security/terms pages, their CSS and JavaScript, `.nojekyll`, and `assets/`.

No secrets or package installation are required. The workflow uses GitHub's official Pages artifact and deployment actions.

When a public installer becomes available, update both languages and replace the availability note with a verified release destination. Do not link unauthenticated visitors to private repository pages as a download path.

## Brand assets

`assets/mark.svg` is the vector fallback and favicon. `assets/avatar.png` is the shared organization avatar. The header loads the avatar after it is available and keeps the vector fallback if loading fails.

## Privacy

The site uses optional browser local storage solely to remember the selected language. All other interactions run locally. GitHub Pages hosts the site under GitHub's service and privacy policies.

## Application changes

Follow [AGENTS.md](AGENTS.md): update both site languages and relevant policies whenever user-facing application behavior changes. Verify browser navigation and publication; distinguish unreleased previews from published features.

The site describes selecting models supplied by a connected engine. It does not promise an in-app Civitai discovery browser. Optional existing Civitai integration and its data handling remain documented in the privacy page.

## Application information for v1.0.3

Application v1.0.3 has been published successfully. The RU/EN landing page, privacy, security, and terms describe manual Google Drive synchronization, template previews, save revisions, animated result screens, and cloud encryption.

- Sync is manual. Every save creates an immutable revision in the visible Pikselvra AI folder; previous and concurrent copies remain available.
- App-key encryption is enabled by default. Its shared key is extractable; it does not provide user-exclusive confidentiality. Optional password encryption uses AES-256-GCM and PBKDF2-HMAC-SHA256 with 600,000 iterations.
- A validated password is stored per account in macOS Keychain / Windows Credential Manager after successful sync and restored by native code on later launches. The stored secret is not returned to JavaScript or included in JSON preferences, exports, or cloud payloads. OS storage failure is explicit; there is no plaintext-file fallback. Forgetting the password on this device or disconnecting deletes the local saved password.
- Manual settings exports include encryption-mode and exit-reminder switches, excluding passwords and Google OAuth credentials. Local settings/recovery files remain plaintext; normal exports keep their previous built-in-key format.
- OAuth uses drive.file. Model binaries, source images, and generated output files are excluded; template previews and settings, including any service credentials in them, are included.
- Google still receives file metadata. New encryption choices apply to new saves; old copies are unchanged. Forgetting a password does not delete cloud copies or revoke Google's OAuth grant.

The site artwork is an illustrative workflow concept. It must not be presented as an application screenshot. No private application code, credentials, or logs belong in this repository.

Release infrastructure: the Mac installer still targets Apple Silicon, but the workflow compiles it on a standard Intel Mac runner during hosted arm64 capacity shortages. The packaged executable architecture is verified before upload. This does not change supported platforms or public installation instructions.

## Connection interface in version 1.0.4 and upcoming transfers

Version 1.0.4 is now published and includes the app-language OAuth completion page, verified connection result, progress messages, and expandable safe diagnostics. The FAQ and pending privacy/security/terms sections describe the newer directional transfer format, which is not yet in published installers. The update also adds a validated pre-sync local recovery action and blocks synchronization after incomplete recovery. Sync remains manual; encryption modes and uploaded data are unchanged. Terms were reviewed: existing cloud-sync responsibilities and third-party availability wording remain applicable.

Publish these prepared changes with the corresponding application release, then remove the pending-release qualifiers only after verifying the installers. The Pages workflow already includes all modified public files; no new public assets or routes were introduced.

Prepared December 2 update (not released): explicit Send/Receive, per-section and per-template files, only changed files uploaded, strictly newer revision required for receiving, no timestamp/DAG merging. First format-2 send creates the new workspace without deleting legacy archives. Privacy, security, and terms reviewed and pending RU/EN copy added.
