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

## Prepared for the next application release

The local app preview now keeps the canvas and prompt visible in one desktop viewport, uses one settings scroll area, and remembers locations in internal template/folder windows. This is unreleased preview behavior: publish corresponding RU/EN feature notes only when that application build is released. The current website scope correction removes the built-in Civitai browser from marketing without claiming this preview is already downloadable.

Pending application release: show a persistent shutdown progress dialog while background engines stop; cleanup runs away from the UI thread. Closing to tray remains immediate and does not display a shutdown dialog. RU: при выходе показывается «Завершаем процессы…», остановка движков не блокирует интерфейс; сворачивание в трей не считается выходом.

Pending splitter/LoRA release copy (publish after the release pipeline succeeds):

- RU: «Настройте пространство под себя: перетаскивайте тонкий разделитель между холстом и промптом. Высота поля сохраняется в настройках. Каждую LoRA можно сбросить отдельно: очистить модель, вернуть вес к 1 и отключить слот».
- EN: “Make the workspace your own: drag the thin divider between the canvas and prompt. The prompt height is saved with your settings. Reset each LoRA separately to clear its model, restore weight 1, and disable the slot.”

Pending settings update: theme selection is available only in Settings. On first launch, select a supported system language or English as fallback; remember the choice for subsequent launches and settings backups. RU: тема меняется в настройках; язык системы определяется только при первом запуске, при отсутствии перевода используется английский, дальнейший выбор сохраняется.

Pending preview fix: new application launches show the branded empty canvas; the latest generated images remain visible during the current app session, including navigation away and back. Persistent history remains available separately. RU: при новом запуске показывается заставка, последние картинки сохраняются в предпросмотре только до выхода из приложения; история сохраняется.

Pending appearance fix: hover tooltip text uses explicit contrasting colors in both application themes. RU: исправлен контраст текста всплывающих подсказок в светлой и тёмной темах.


## Google Drive sync copy — pending application release

The current working copy updates privacy.html, security.html, terms.html, index.html, and script.js for the new Google Drive integration. Do not publish these changes until the associated app build and OAuth configuration are ready. They describe optional user-triggered settings/template sync, template previews, increasing save revisions (not app versions), drive.file scope, immutable revision files in a visible My Drive/Pikselvra AI folder, OS-keyring OAuth credentials, and local-only disconnect semantics. Each sync creates a new revision file; previous and concurrent versions are retained and never overwritten or deleted by the app. Cloud settings can contain third-party API credentials and paths. New saves default to AES-256-GCM with a shared extractable app key; optional password mode derives a private key locally with PBKDF2-HMAC-SHA256 (600,000 iterations). After successful sync, the password is saved per account in macOS Keychain / Windows Credential Manager and reused by native code on later launches; it is not returned to JavaScript. Users can turn encryption off. Existing copies, local data, and regular exports are unchanged. Source images, models, and generated output files are excluded. These statements must be checked against the final implementation before publication.


Pending Google Drive result screen (publish with the integration release):
- RU: «После синхронизации появляется отдельный анимированный экран: подтверждение с номером сохранения или понятная ошибка с кнопками повторной попытки и возврата. При синхронизации перед выходом успешный результат ненадолго показывается до закрытия приложения».
- EN: “After syncing, a dedicated animated screen shows the save revision on success, or an actionable error with retry and return buttons. Sync-and-exit briefly displays success before closing the app.”
Privacy/security/terms reviewed: this result-screen change introduces no additional data collection, transfer, permissions, or storage. Existing integration policy updates remain prepared for the same release.


Pending cloud encryption UI (same unreleased integration):
- RU: «Два переключателя: шифрование средствами приложения и свой пароль. Встроенный ключ доступен любой установке Pikselvra и может быть извлечён. Для своего пароля поле открывается вторым переключателем; после успешной синхронизации пароль сохраняется в системном хранилище, используется после перезапуска и не отправляется в Google. Неверный пароль отображается понятно и не приводит к применению нечитаемой копии».
- EN: “Two controls select app encryption and an optional custom password. The shared app key is available to any Pikselvra installation and can be extracted. The second control opens the password field; passwords are saved to the system credential store after successful sync, reused after restart, and never sent to Google. Incorrect passwords produce an actionable error without applying an unreadable copy.”
Privacy, security, and terms now describe the modes, file metadata, retained old copies, local plaintext settings/recovery scope and the unchanged legacy built-in-key export format, and password recovery limits.

Mode switches and the exit reminder are included in manual settings exports; the password and Google OAuth credentials are excluded. Cloud sync keeps these device choices local. After a password-protected save for an account, that device rejects unprotected replacement copies while password mode remains selected.

Password storage update: automatic per-account OS credential storage replaces session-only passwords. The UI shows saved status and “Forget on this device”; disconnect removes the saved password too. Incorrect input does not replace a saved password. OS storage failures are explicit, with no plaintext-file fallback. No additional Google permissions or cloud fields are introduced.
