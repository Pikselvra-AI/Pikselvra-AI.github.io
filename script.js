'use strict';

const english = {
  'faq.a17Size': 'Library size limits are reported separately from data corruption. Reaching a limit does not delete saved captions or trigger recovery. Large grouped TXT files use the library’s shared size budget.',
  'faq.a16Picker': 'Checkpoint and LoRA pickers also show models from the received catalog. “Not installed” means the selected engine does not currently list that file. Sync does not download the model files.',
  'faq.q17': 'What happens if a caption is damaged?',
  'faq.a17': 'When loading the library, the app attempts to recover readable captions. If it can identify a record containing an invalid word reference, it skips that record and retains the others. Invalid character metadata is cleared without removing the caption. Before saving the repaired library, the app writes the original data and a report to a separate local recovery file. If text boundaries cannot be determined or the archive cannot be saved, it preserves the original library and reports the error.',

  "faq.q15": "How do I connect Google Colab?", "faq.a15": "Choose Through Google Colab in the computer picker, open the notebook, choose Run all, and paste your Civitai token into the first password field. Add the resulting HTTPS URL and connection key to the app. This server supports Fooocus, not PixAI. The notebook confirms readiness after verifying public HTTPS access. If its network probe fails, the server stays running with an unverified-access notice so the desktop can check its own connection. Opening the URL in a browser shows connection instructions. If tunnel creation is rate-limited (HTTP 429), the notebook makes up to three attempts with pauses and keeps the engine running while waiting. If the limit remains, try later; the service does not provide a reset time. Receiving the finished result is shown as a separate stage. Images are delivered in small JSON packets with integrity checks; transfer errors include the stage and received-byte counters, distinguishing connection, response-header and body-read failures; connection failures include a DNS/TLS/network category and the available OS code. If a status response or image delivery is lost, continue checking and receiving the same task without another generation while the same session is available. This connection requires paid Colab with a positive compute-unit balance. If startup fails, the notebook displays recent startup log lines with credentials and download URLs redacted. The URL lasts while the notebook runs; Google determines GPU availability and session duration. Colab connections use the system proxy; if downloading a finished image fails, retry retrieval without starting a new generation. In regular generation, select Colab in the Computer field; a caption library is not required. Cleaning temporary outputs does not clear engine logs. When a local task fails, the app looks up its original error by task ID rather than displaying a stale preparation status. If the local engine responds without logs in this app session, the app explains how to stop and start it again. If logs are unavailable, the API response is retained; another task’s exception is never used for this task. Cascade generation can use a photo folder or the library of saved descriptions. For the library, select one or more collections and TXT files, order the files, and choose sequential, random without repeats, or one caption per file in round-robin order. Choose priority tags or saved character names from the selected TXT files: captions matching any complete selected tag or name come first, ignoring case and treating spaces and underscores as equivalent. Enable Continue with the remaining captions to use other texts afterwards; otherwise the pass stops after matching captions. The chosen order applies separately to each group. Saved texts go directly to generation, without photos or another description step. The library stays unchanged. A pass ends when texts run out or the selected cycle limit is reached; a stopped pass resumes from the remaining position when the file selection is unchanged. Colab is available for library sources; choose a regular computer for photo folders. Cascade processing through Colab uses Fooocus descriptions. The Colab server does not run standalone PixAI. Cascade HTTP delivery provides character_names for separate character names and character_sources for separate games, anime and other works. Library generation uses the TXT metadata; source tags in the form character (work) are parsed before parentheses are removed. A KeyTagNames field of type Template containing [{{character_names}}, {{character_sources}}] builds one JSON array and omits missing values. Other key tags can be added to the array; existing request templates are not rewritten automatically.",
  skip: 'Skip to content',
  'nav.features': 'Features', 'nav.workflow': 'Workflow', 'nav.start': 'Get started',
  'hero.eyebrow': 'YOUR DESKTOP AI STUDIO', 'hero.title1': 'Imagine.', 'hero.title2': 'Connect.', 'hero.title3': 'Create.',
  'hero.description': 'From a first prompt to an entire collection. Generation, models, and processing in one creative workspace.',
  'hero.explore': 'Explore Pikselvra', 'hero.setup': 'How it works', 'hero.note': 'Desktop · Fooocus · Windows + macOS',
  'preview.project': 'A new world, your perspective', 'preview.prompt': 'Soft light. New shapes. Your idea.',
  'preview.cascade': 'Your next collection', 'preview.cascadeSub': 'One block. Many possibilities.', 'preview.disclaimer': 'Illustrative workflow concept',
  'strip.caption': 'FROM IDEA TO IMAGE', 'strip.cascades': 'Cascades', 'strip.batch': 'Batch processing',
  'features.eyebrow': 'LESS REPETITION. MORE CREATION.', 'features.title': 'Everything connected.<br>Everything in your hands.',
  'features.description': 'Build your own way of working with images. Pikselvra brings your tools together in a considered workflow.',
  'features.generateTitle': 'A prompt is where<br>the story begins.', 'features.generateText': 'Generate with Fooocus: choose models, LoRAs, styles, dimensions, and a negative prompt. Save the settings that work as templates.',
  'features.promptDemo': 'Room for your next idea', 'features.cascadeTitle': 'Set it up once.<br>Make it your own.',
  'features.cascadeText': 'Named blocks, saved templates, and individual settings for each collection. Create independent blocks from a setup you already love.',
  'features.newBlock': 'New block from template', 'features.processTitle': 'Give your collection<br>its finishing touch.',
  'features.processText': 'Batch image descriptions, upscaling, and compression. Choose the stages you need and set rules for saving your files.',
  'features.libraryTitle': 'Your favorite models.<br>Always within reach.', 'features.libraryText': 'Choose checkpoints and LoRAs, adjust weights and prompt variants, and see which computers have a model and which templates use it.',
  'workflow.eyebrow': 'YOUR WORKFLOW. YOUR PACE.', 'workflow.title': 'Individual tools.<br>One shared workspace.',
  'workflow.intro': 'Start with one image or set up a batch. Choose a mode to explore an example workflow.',
  'workflow.tabGenerate': 'Generation', 'workflow.tabProcess': 'Processing', 'workflow.tabLibrary': 'Models',
  'control.eyebrow': 'A WORKSPACE THAT GOES FURTHER', 'control.title': 'Create here.<br>Compute there.',
  'control.description': 'Use this computer or connect PCs on your local network. Choose hosts for your blocks and follow task progress in the app.',
  'control.desktopTitle': 'Windows and macOS', 'control.desktopText': "Available for Windows and Macs with Apple Silicon. For generation on Mac, connect Fooocus on another networked computer or an available API.",
  'control.backupTitle': 'Your settings travel with you', 'control.backupText': 'Transfer settings, cascade blocks, templates, and model lists through a backup or Google Drive. Model files and source images stay on your computer.',
  'start.eyebrow': 'A SIMPLE FIRST STEP', 'start.title': 'Find your<br>creative flow.',
  'start.description': 'On Windows, generate images on this PC or connect to a remote Fooocus engine. On Mac, use a remote engine.',
  'start.step1Title': 'Prepare your engine', 'start.step1Text': 'To generate locally, open Settings → Engines &amp; processing and click “Download” under Fooocus-API. Pikselvra checks GPU compatibility the first time you start the engine. For remote generation, you need access to a compatible Fooocus API.',
  'start.step2Title': 'Connect your workspace', 'start.step2Text': 'Select “This computer” or another computer, then choose your models and an output folder.',
  'start.step3Title': 'Create your first result', 'start.step3Text': 'Enter a prompt and click “Generate”. Save your favorite settings as a template.',
  'faq.title': 'A few things<br>before you begin.',
  'faq.qInpaint': "How do I edit only part of a generated image?", 'faq.aInpaint': "Select the result, open the three-dot menu and choose Edit selected area. Paint with the brush or draw a rectangle. Use the eraser, Undo and Clear to refine the selection. To add or replace an object, describe the desired result in English. To remove an object, choose Remove an object; the prompt can be empty. The result is a separate image in history and the original stays available. Pixels outside the mask are retained from the source. Fooocus may download inpainting components on first use.",
  'faq.qImageEdit': "How do I change a character using a reference image?", 'faq.aImageEdit': "In Generation, open Edit from an image. Choose a file, drop an image or paste it from the clipboard. Describe the desired result in English in What to change, choose the freedom to change and click Generate. Automatic translation is not included. This text is added to your main prompt and the image is sent to Fooocus ImagePrompt. Similarity depends on the checkpoint, LoRA and reference influence. For Colab, run the current notebook and reconnect the server.",
  'faq.qGpu': 'When does Fooocus check my GPU?', 'faq.aGpu': 'The first time you start Fooocus on Windows, Pikselvra checks your NVIDIA GPU and driver, selects compatible versions of PyTorch and torchvision, and runs a CUDA test. Once the test passes, Pikselvra skips it on subsequent starts with the same configuration. It may run again if you change GPUs, update the driver or libraries, reinstall the engine, or encounter a startup failure.',
  'faq.qStartup': 'When does Fooocus start on Windows?',
  'faq.aStartup': 'By default, opening Pikselvra does not download or start Fooocus, even after an upgrade from an older version. When you select “This computer” and click “Generate”, Pikselvra starts the installed engine if needed and waits for its API to respond before submitting the job. To start an already installed engine automatically, go to Settings → General and turn on “Start Fooocus when the app opens”. The change takes effect the next time you open Pikselvra.',
  'faq.q1': 'Is Pikselvra a separate AI model?', 'faq.a1': 'No. It is a desktop app for organizing generation through the Fooocus API, managing models, and processing image batches. Results depend on your models and engine settings.',
  'faq.q2': 'Does every workstation need a powerful computer?', 'faq.a2': 'Generation can run on a connected computer on your local network. The required engines and models must be available on that machine; the app on your workstation manages the tasks.',
  'faq.qStopUpscale': 'How do I stop generation before upscaling?', 'faq.aStopUpscale': 'Click “Stop” in the local generation window or in a cascade block to cancel the next step. If Pikselvra has already sent the upscaling job to the engine, it asks the engine to stop it. Wait until “Generate” or “Start” is available again before starting another job.',
  'faq.qTemplates': 'Where can I see all my generation templates?',
  'faq.aTemplates': 'Open Generation → Templates. In Grid view, each page shows as many rows as fit in the window. Use the page numbers below the grid to see the rest.',
  'faq.q3': 'How do cascades differ from regular generation?', 'faq.a3': 'In the regular mode, you work with a prompt and the settings for a task. Cascade sections let you configure several blocks for generation collections or folder processing, name them, and save their settings as templates.',
  'faq.aCascadeResume': 'If local Fooocus is unavailable when you open Pikselvra, interrupted generation blocks that use it stay paused. Click “Start” in the block to resume.',
  'faq.qStorage': 'How can I move models or app data to another drive?',   'faq.aStorage': 'Open Settings → Data &amp; templates → Storage. Choose a folder for app data or for engines and models, then confirm. On restart the app creates a subfolder, copies and verifies the files, switches to the new location and removes the originals. When Fooocus starts, the app updates paths to the moved folders. External model, photo and output folders stay in place. Connect the drive before launching the app.', 'faq.q4': 'Can I move my settings to another computer?', 'faq.a4': "Yes. Connect Google Drive in Settings → Data &amp; templates. Send saves your settings and templates; Receive replaces them on this device with a newer cloud copy. Changes to settings and templates from different computers are not merged, so save important edits before receiving. You can protect the copy with your own password. Move models and source images separately.",
  'faq.q16': 'How do I find which computer has a model and where it’s selected?',
  'faq.a16': 'Open Settings → Integrations → Civitai → Models on devices. Search by model, folder, computer, or template and expand a row. You can see file paths, available Civitai details, and the generation settings, templates, cascade blocks, and model comparisons that use the model under “Selected in”.',
  'faq.a16Sync': 'Pikselvra checks the Fooocus folders on this computer. Lists for other devices come from the last copy you received. To exchange lists, connect the same Google Drive account on both computers. Choose Send on the computer with the settings you want to keep. On the second computer, choose Check for updates and then Receive. Receive replaces local settings and templates. If a locally installed model is missing from the copy, Pikselvra keeps its details. To see the second computer’s list on the first, send from the second and receive on the first. Download model files separately.',
  'faq.q5': 'Can I work offline?', 'faq.a5': 'A local or networked Fooocus instance can use already installed models without downloading new resources. New resource downloads, updates, and external APIs require access to their respective services.',
  'faq.q6': 'What should I do if Google Drive fails?', 'faq.a6': "Update the app and try again later. If sending was interrupted, first check whether a new cloud copy appeared. If the error continues, open View details and send the error code to support. Do not send passwords, tokens, or backups.",
  'faq.q7': 'Can I describe an image from the clipboard?', 'faq.a7': "Go to Generation → Tools → Describe image and click Import from clipboard. Check the image preview, then click Describe. The clipboard is read only when you click.",
  'faq.q9': "How do I compress an image or download a model?", 'faq.a9': "Open the three-dot menu beside generation to compress an image. Choose WebP or JPEG and quality; a separate copy is saved to Downloads. The original stays unchanged; metadata is removed and transparent backgrounds become white. When downloading a model by link, you can enter the character name immediately. The downloaded model appears in selectors without restarting the app.",
  'faq.q10': 'Do I need to download the whole cloud copy every time?', 'faq.a10': "No. Repeat transfers download only changed or missing data. The first transfer may take longer. Send and Receive are manual actions; there is no automatic exchange between devices.",
  'faq.q8': 'Do I need my Mac password for Google Drive?', 'faq.a8': "No. The current version does not request the Mac keychain password for Google Drive. Sign in to Google once and the app remembers the connection. If your cloud copy uses your own password, enter that separately. See the privacy policy for local storage details.",
  'faq.q11': 'Can a model have multiple names and a preview?', 'faq.a11': "A model can have multiple names or aliases, shown separated by commas in selectors. Hover over a linked Civitai model to see its preview. Loaded previews are stored for later viewing.",
    'faq.q13': "Which computers are supported?",
    'faq.a13': "Windows x64 and Macs with Apple Silicon. Choose the installer for your computer.",
  'faq.q12': "How does Descriptions work?", 'faq.a12': "Choose a photo folder, remove unwanted words, and sort texts using your rules. Save results as TXT files or in the app library. Resume after stopping and select multiple computers for parallel processing. Save rules as templates, and view, download, or delete texts with confirmation. Source-photo deletion is off by default. Each library TXT has a Characters button showing recognized names and caption counts. Names are saved separately when the description engine returns them; older texts without this metadata cannot provide a reliable list. The file viewer supports text search, multiple word or tag filters, a separate character filter, and sorting. Selected words can match all or any. Filters affect viewing only; downloads contain the complete TXT. In Characters, search by name and select one or more recognized games, anime, or other works. Processing errors appear as they occur, newest first; unreadable files are skipped while other photos continue processing. Files are processed as they are discovered, without counting the entire folder first. The app shows the processed count without a total. New files have priority; failed files get up to five additional retries after the main queue, then remain final failures until a new pass. Retry counts survive stopping. With deletion enabled, each photo is removed as soon as its text is saved, alongside the next description. Failed, skipped, and changed files remain. A source-deletion error does not stop other photos: the app shows a warning with details and keeps the file. Choose computers in one list; use “Add by IP and port” for a custom address. For PixAI, enter a positive whole number, such as 1000, and set a separate value for each selected computer. Large cycles use working batches of up to 20 images. Consider GPU capabilities: more images processed together need more VRAM, and an oversized working batch can slow processing down. Before a large GPU batch, the app estimates memory usage with one image and reduces the working batch when needed. Each completed batch is saved before the next batch starts on that computer; saving does not build up until stopping. The progress panel shows the current stage, described and saved counts, errors, images in progress, completed cycles, and elapsed time. Stopping interrupts the current PixAI computation. Previously saved captions remain; unfinished photos are processed on the next run. For remote batches, update the app on both computers. Switch sections while processing continues. Computers assigned to an active task in the app are marked In progress and cannot start another task; available computers can work in parallel. LoRA properties can store separate matching tags. Enable tag matching in cascade generation: manually enabled models are kept, character-name matches come first, then whole-tag matches fill the remaining slots, up to five. Matching ignores case and treats spaces and underscores as equivalent; each model is added once. Tags and the switch are saved in settings, templates, backups, and Google Drive transfers. Template previews are optimized when saved and when older templates load, using JPEG quality 80% and up to 768 px when re-encoded; a smaller source is retained. Hidden previews stay encrypted. Cloud service files use Google Drive\u0027s hidden app-data storage. After updating, reconnect and send data: the old visible folder moves to Trash only after the hidden copy is verified. Receiving it on another device also requires the updated app and reconnecting.",
  'faq.q14': 'How do I compare LoRAs on my own images?', 'faq.a14': "In Settings \u2192 Integrations \u2192 Model comparison, add LoRA links and source images. Choose an installed checkpoint, quality, and image variation. Local Fooocus creates one result for each LoRA and source pair with shared settings. Results appear side by side with model links. Save model opens a prefilled dialog; after the selected LoRA is saved successfully, temporary comparison files are removed. Previously installed models stay in place.",
  'closing.title': 'More room<br>for your ideas.', 'closing.back': 'Back to the top', 'footer.tagline': 'Your idea. Your workflow.',
  'footer.note': 'An independent project. Fooocus and Civitai are separate projects and services.',
};

const workflows = {
  ru: {
    generate: { kicker: 'TEXT TO IMAGE', title: 'Сначала — ваша идея.', description: 'Напишите промпт, выберите модель и стиль. Для серии используйте каскадные блоки с нужным количеством циклов, размерами и папкой результатов.', nodes: [['✎', 'Промпт', 'Текст или папка источников'], ['✦', 'Fooocus', 'Модель · LoRA · стиль'], ['▧', 'Ваша серия', 'Файлы в выбранной папке']] },
    process: { kicker: 'BATCH PROCESSING', title: 'Каждому кадру — внимание.', description: 'Выберите исходную папку и нужные этапы обработки: описание, повышение качества или сжатие. Настройте папку результатов и правила имён файлов.', nodes: [['▤', 'Папка', 'Исходные изображения'], ['◈', 'Обработка', 'Описание · качество · сжатие'], ['▧', 'Результаты', 'Сохранение по вашим правилам']] },
    library: { kicker: 'MODELS & PROMPTS', title: 'Соберите свой инструментарий.', description: 'Подключите движок, выберите доступный чекпоинт и добавьте LoRA с нужным весом. Сохраните сочетание моделей и промптов в шаблоне для следующих задач.', nodes: [['◇', 'Движок', 'Доступные чекпоинты и LoRA'], ['▤', 'Настройки', 'Модель · вес · промпт'], ['✦', 'Генерация', 'Ваш набор моделей в работе']] },
  },
  en: {
    generate: { kicker: 'TEXT TO IMAGE', title: 'Your idea comes first.', description: 'Write a prompt and choose a model and style. For a collection, use cascade blocks with the cycle count, dimensions, and output folder you need.', nodes: [['✎', 'Prompt', 'Text or a source folder'], ['✦', 'Fooocus', 'Model · LoRA · style'], ['▧', 'Your collection', 'Files in your chosen folder']] },
    process: { kicker: 'BATCH PROCESSING', title: 'Every image, considered.', description: 'Choose your source folder and processing stages: descriptions, upscaling, or compression. Set your output folder and file naming rules.', nodes: [['▤', 'Folder', 'Your source images'], ['◈', 'Processing', 'Describe · upscale · compress'], ['▧', 'Results', 'Saved with your own rules']] },
    library: { kicker: 'MODELS & PROMPTS', title: 'Build your creative toolkit.', description: 'Connect an engine, choose an available checkpoint, and add LoRAs with the weights you need. Save your models and prompts in a template for future tasks.', nodes: [['◇', 'Engine', 'Available checkpoints and LoRAs'], ['▤', 'Settings', 'Model · weight · prompt'], ['✦', 'Generation', 'Your models, put to work']] },
  },
};

const localizedElements = Array.from(document.querySelectorAll('[data-i18n]'));
const russian = Object.fromEntries(localizedElements.map(element => [element.dataset.i18n, element.innerHTML]));
const languageSelect = document.querySelector('.language-select');
const tabs = Array.from(document.querySelectorAll('[data-mode]'));
let language = 'ru';
let activeMode = 'generate';
const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');

function animateElement(element, keyframes, options = {}) {
  if (motionPreference.matches || !element?.animate) return;
  element.getAnimations?.().forEach(animation => animation.cancel());
  return element.animate(keyframes, { duration: 360, easing: 'cubic-bezier(.22, 1, .36, 1)', ...options });
}
language = window.PikselvraLanguage.initial(Array.from(languageSelect.options, option => option.value));

function renderWorkflow(mode, animate = false) {
  const panel = document.getElementById('workflow-panel');
  const previousHeight = panel.getBoundingClientRect().height;
  panel.getAnimations?.().forEach(animation => animation.cancel());
  activeMode = mode;
  const data = workflows[language][mode];
  document.getElementById('workflow-kicker').textContent = data.kicker;
  document.getElementById('workflow-title').textContent = data.title;
  document.getElementById('workflow-description').textContent = data.description;
  ['one', 'two', 'three'].forEach((number, index) => {
    document.getElementById(`node-icon-${number}`).textContent = data.nodes[index][0];
    document.getElementById(`node-${number}`).textContent = data.nodes[index][1];
    document.getElementById(`node-${number}-sub`).textContent = data.nodes[index][2];
  });
  tabs.forEach(tab => {
    const selected = tab.dataset.mode === mode;
    tab.setAttribute('aria-selected', String(selected));
    tab.tabIndex = selected ? 0 : -1;
  });
  panel.setAttribute('aria-labelledby', `tab-${mode}`);
  if (animate) {
    const nextHeight = panel.getBoundingClientRect().height;
    if (Math.abs(nextHeight - previousHeight) > 1) {
      animateElement(panel, [{ height: `${previousHeight}px` }, { height: `${nextHeight}px` }]);
    }
    animateElement(panel.querySelector('.workflow-panel-text'), [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }]);
    panel.querySelectorAll('.pipeline-node').forEach((node, index) => {
      animateElement(node, [{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'translateY(0)' }], { delay: index * 55, fill: 'backwards' });
    });
  }
}

function renderLanguage() {
  const messages = language === 'en' ? english : russian;
  localizedElements.forEach(element => {
    const content = messages[element.dataset.i18n];
    if (content !== undefined) element.innerHTML = content;
  });
  document.documentElement.lang = language;
  document.title = language === 'en' ? 'Pikselvra AI — Your visual workflow, connected.' : 'Pikselvra AI — Студия ваших идей';
  document.querySelector('meta[name="description"]').content = language === 'en'
    ? 'Pikselvra AI — a desktop studio for Fooocus generation, reusable cascades, model libraries, and batch image processing.'
    : 'Pikselvra AI — настольная студия генерации и каскадной обработки изображений с Fooocus, LoRA и работой по локальной сети.';
  languageSelect.value = language;
  languageSelect.setAttribute('aria-label', language === 'ru' ? 'Язык' : 'Language');
  document.querySelector('.desktop-nav').setAttribute('aria-label', language === 'ru' ? 'Главная навигация' : 'Main navigation');
  document.querySelector('.hero-visual').setAttribute('aria-label', language === 'ru' ? 'Иллюстрация рабочего процесса' : 'Illustrative visual workflow preview');
  document.querySelector('.workflow-tabs').setAttribute('aria-label', language === 'ru' ? 'Режимы работы' : 'Workflow modes');
  document.querySelector('.pipeline').setAttribute('aria-label', language === 'ru' ? 'Этапы работы' : 'Workflow steps');
  renderWorkflow(activeMode);
}

languageSelect.addEventListener('change', () => {
  language = languageSelect.value;
  window.PikselvraLanguage.save(language);
  renderLanguage();
  animateElement(document.querySelector('.hero-copy'), [{ opacity: .3 }, { opacity: 1 }], { duration: 260 });
});
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => renderWorkflow(tab.dataset.mode, true));
  tab.addEventListener('keydown', event => {
    let nextIndex;
    if (event.key === 'ArrowRight') nextIndex = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') nextIndex = (index - 1 + tabs.length) % tabs.length;
    if (event.key === 'Home') nextIndex = 0;
    if (event.key === 'End') nextIndex = tabs.length - 1;
    if (nextIndex === undefined) return;
    event.preventDefault();
    renderWorkflow(tabs[nextIndex].dataset.mode, true);
    tabs[nextIndex].focus();
  });
});

russian['legal.privacy'] = 'Конфиденциальность';
russian['legal.security'] = 'Безопасность';
russian['legal.terms'] = 'Условия использования';
english['legal.privacy'] = 'Privacy';
english['legal.security'] = 'Security';
english['legal.terms'] = 'Terms of use';
renderLanguage();

// Keep the vector mark if the optional shared organization avatar is unavailable.
const avatar = new Image();
avatar.alt = '';
avatar.width = 40;
avatar.height = 40;
avatar.onload = () => document.querySelector('.brand-icon').replaceChildren(avatar);
avatar.src = 'assets/avatar.png';


// Reveal content once as it enters the viewport. Content remains visible without JS or with reduced motion.
const revealTargets = Array.from(document.querySelectorAll('.section-heading, .feature-card, .control-graphic, .control-copy, .start-panel, .faq-section, .closing-section, .site-footer'));
let revealObserver;
function revealAll() {
  revealObserver?.disconnect();
  revealTargets.forEach(element => element.classList.add('is-visible'));
}
function setupReveals() {
  if (motionPreference.matches || !('IntersectionObserver' in window)) return;
  revealObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      revealObserver.unobserve(entry.target);
    });
  }, { threshold: .08, rootMargin: '0px 0px -24px 0px' });
  revealTargets.forEach(element => {
    element.classList.add('reveal');
    if (element.matches('.feature-card')) {
      element.style.setProperty('--reveal-delay', `${Array.from(element.parentElement.children).indexOf(element) % 2 * 80}ms`);
    }
    revealObserver.observe(element);
  });
}
if (!motionPreference.matches) document.documentElement.classList.add('motion-ready');
setupReveals();
motionPreference.addEventListener('change', () => {
  document.documentElement.classList.toggle('motion-ready', !motionPreference.matches);
  if (motionPreference.matches) {
    document.getAnimations?.().forEach(animation => animation.cancel());
    revealAll();
  } else setupReveals();
});

// Keep native details semantics while smoothly opening and closing answers, including keyboard activation.
document.querySelectorAll('.faq-list details').forEach(details => {
  const summary = details.querySelector('summary');
  let animation;
  let desiredOpen = details.open;
  details.addEventListener('toggle', () => {
    if (!animation) desiredOpen = details.open;
  });
  summary.addEventListener('click', event => {
    if (motionPreference.matches || !details.animate) return;
    if (!animation) desiredOpen = details.open;
    event.preventDefault();
    const from = details.getBoundingClientRect().height;
    animation?.cancel();
    desiredOpen = !desiredOpen;
    details.open = true;
    const style = getComputedStyle(details);
    const borders = parseFloat(style.borderTopWidth) + parseFloat(style.borderBottomWidth);
    const to = desiredOpen ? details.scrollHeight + borders : summary.getBoundingClientRect().height + borders;
    const currentAnimation = details.animate([{ height: `${from}px` }, { height: `${to}px` }], { duration: 320, easing: 'cubic-bezier(.22, 1, .36, 1)' });
    animation = currentAnimation;
    currentAnimation.onfinish = () => {
      if (animation !== currentAnimation) return;
      details.open = desiredOpen;
      animation = undefined;
    };
  });
  motionPreference.addEventListener('change', () => {
    if (!motionPreference.matches) return;
    if (animation) {
      animation.cancel();
      animation = undefined;
      details.open = desiredOpen;
    }
  });
});
