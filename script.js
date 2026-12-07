'use strict';

const english = {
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
  'features.libraryTitle': 'Your favorite models.<br>Always within reach.', 'features.libraryText': 'Choose available checkpoints and LoRAs from your connected engine, adjust their weights and prompt variants, and save combinations as generation templates.',
  'workflow.eyebrow': 'YOUR WORKFLOW. YOUR PACE.', 'workflow.title': 'Individual tools.<br>One shared workspace.',
  'workflow.intro': 'Start with one image or set up a batch. Choose a mode to explore an example workflow.',
  'workflow.tabGenerate': 'Generation', 'workflow.tabProcess': 'Processing', 'workflow.tabLibrary': 'Models',
  'control.eyebrow': 'A WORKSPACE THAT GOES FURTHER', 'control.title': 'Create here.<br>Compute there.',
  'control.description': 'Use this computer or connect PCs on your local network. Choose hosts for your blocks and follow task progress in the app.',
  'control.desktopTitle': 'Windows and macOS', 'control.desktopText': 'A desktop interface built with Tauri. On Mac, use Fooocus on another networked computer or an available API.',
  'control.backupTitle': 'Your settings travel with you', 'control.backupText': 'Move settings, cascade blocks, and templates using a backup or optional sync with your Google Drive. Models and source images stay on your computer.',
  'start.eyebrow': 'A SIMPLE FIRST STEP', 'start.title': 'Find your<br>creative flow.',
  'start.description': 'Pikselvra is a workspace around your generation engine. To get started, you need the app and an available Fooocus instance.',
  'start.step1Title': 'Prepare your engine', 'start.step1Text': 'Run a compatible Fooocus API locally or on an accessible computer.',
  'start.step2Title': 'Connect your workspace', 'start.step2Text': 'Select a host, choose your models, and set an output folder in the app.',
  'start.step3Title': 'Create your first result', 'start.step3Text': 'Start with a prompt. Save your settings as a template when you find your style.',
  'faq.title': 'A few things<br>before you begin.',
  'faq.q1': 'Is Pikselvra a separate AI model?', 'faq.a1': 'No. It is a desktop app for organizing generation through the Fooocus API, managing models, and processing image batches. Results depend on your models and engine settings.',
  'faq.q2': 'Does every workstation need a powerful computer?', 'faq.a2': 'Generation can run on a connected computer on your local network. The required engines and models must be available on that machine; the app on your workstation manages the tasks.',
  'faq.q3': 'How do cascades differ from regular generation?', 'faq.a3': 'In the regular mode, you work with a prompt and the settings for a task. Cascade sections let you configure several blocks for generation collections or folder processing, name them, and save their settings as templates.',
  'faq.q4': 'Can I move my settings to another computer?', 'faq.a4': 'Yes. Connect your Google Drive in storage settings. Send saves this computer’s settings; Check for updates reads the cloud revision; Receive replaces local settings with a newer copy after confirmation. Changes from different devices are not merged. Settings sections and individual templates with previews are separate files; subsequent sends upload only changed files. Unchanged data does not increase the revision. A local recovery copy is saved before receiving. You can use built-in encryption or your own password remembered on this device. Prepare models and source images separately.',
  'faq.q5': 'Can I work offline?', 'faq.a5': 'A local or networked Fooocus instance can use already installed models without downloading new resources. New resource downloads, updates, and external APIs require access to their respective services.',
  'faq.q6': 'What should I do if Google Drive fails?', 'faq.a6': 'Version 1.0.8 removes an unnecessary preliminary write request that could stop Send while preparing protection. For temporary HTTP 429/500/502/503/504 errors, reads are retried up to three total attempts with delays; writes are not retried automatically. If a publication response is lost or the server returns an error, the copy may have been saved: check the cloud version first. Update the app; if the issue continues, report the code, stage, and request category from View details. Do not send passwords, tokens, or backups. Version 1.0.9 fixes template-folder import on macOS: receiving a copy no longer creates a hidden folder marker. On an application failure, local settings are restored from the pre-transfer copy.',
  'faq.q7': 'Can I describe an image from the clipboard?', 'faq.a7': 'From version 1.0.9, Generation → Tools → Describe image includes Import from clipboard. Copy an image, click the button, and check its preview. The clipboard is read only when you click; use Describe separately to send it to the selected engine.',
  'faq.q9': 'What is new in generation and model downloads?', 'faq.a9': 'From version 1.0.11: Compress image in the three-dot menu beside generation, with WebP/JPEG, quality selection, and a separate copy saved to Downloads. Compression runs on your device; metadata is not carried over and transparency becomes white. The model download-by-link dialog lets you enter the character name in advance. After downloading, local-engine model lists refresh across tabs without restarting the app.',
  'faq.q10': 'Do I need to download the whole cloud copy every time?', 'faq.a10': 'From version 1.0.11, repeat receives download only missing or changed parts of a cloud copy. Verified parts are retained in a local cache and reused; a part is downloaded again if its cache is missing, corrupt, or no longer matches. Repeat sends continue to upload only changed files. Prepared previews are also reused when the source image has not changed. Send and Receive remain manual actions: there is no automatic exchange or merging between devices. The first transfer may still need the complete set.',
  'faq.q8': 'Do I need my Mac password for Google Drive?', 'faq.a8': 'From version 1.0.10, the app does not use Keychain for Google Drive or trigger its password dialogs. Sign-in data and the encryption password are remembered locally on this Mac. After updating, sign in to Google once again; the old Keychain storage is not read. Local file protection depends on your OS account security; see the privacy policy for details.',
  'faq.q11': 'Can a model have multiple names and a preview?', 'faq.a11': 'In the upcoming update, a model can have separate fields for names, aliases, or identities. Model selectors show them separated by commas; automatic LoRA matching recognizes any listed name. Names are included in settings exports and transfers. Hovering or keyboard focus shows a preview card for a linked Civitai model. Opening the list preloads known previews; retained images can be shown offline while a matching cache is available. The compression menu icon is also fixed.',
    'faq.q13': 'Can Mac and Windows releases be published separately?',
    'faq.a13': 'Local publishing support has been prepared: a Mac builds macOS Apple Silicon and Windows x64; Windows builds Windows x64 only. A Windows-only release has no new macOS installer or update; an older Mac build is never presented as a new version. Check the available platforms in the download section. Previous releases are removed only after the new public downloads have been verified. Local builds do not consume GitHub Actions minutes.',
  'faq.q12': 'What is coming for batch captions and routing templates?', 'faq.a12': 'The upcoming update adds a dedicated Descriptions page: choose an image folder, optionally include subfolders, and generate captions through your selected Fooocus or PixAI engine. Then remove specified words, normalize separators, deduplicate tags, and route captions to the first matching block using AND/OR conditions and exclusions, with keywords at the beginning and end. Unmatched captions can be saved separately or skipped. Export one TXT per block or per image, with a “- ” prefix and a blank line between records. The preview keeps source filenames and their order; Start resumes unfinished photos and failed attempts. Continuation in the same TXT files after stopping or restarting on this computer is being prepared: completed photos are skipped and new entries are added without duplicates. External TXT continuation uses the same folders, format, and routing settings. Library collections are identified by name: saving with the same name adds to the existing collection instead of creating a duplicate. Older same-name collections are combined automatically; a local copy of the original data is saved before the combined library is first written. A computer picker and manual address mode are also being prepared. Optional source-image deletion is off by default and runs permanently only after TXT writing succeeds; skipped, failed, and changed images are kept. The page is being refined with compact stage cards, consistent fields, and separate areas for matching conditions and exclusions; the block template library icon is also fixed. Shared named routing templates are available in this page and both cascade sections; templates with nested rules or file/HTTP actions can only be applied in cascades. Page settings and the template bank are included in settings exports and manual Google Drive transfers. This is a preview: these features are not yet available in the current public build. A storage choice is being prepared: ordinary TXT files in a folder or a compact in-app library. The library supports viewing and downloading TXT; a shared dictionary stores repeated words once while preserving text order. The library is included in backups and manual Google Drive transfers, without source photos. Size savings depend on repeated vocabulary. Within each library collection, files are split by block, such as Forest and Desert, or by image, just like folder exports. Open a collection in a searchable dialog with 30 files per page. Viewing TXT opens a separate page with 50 captions at a time; new results appear immediately at the top while TXT keeps source order. Collections or individual TXT files can be deleted after confirmation. New TXT filenames have no generated numbering: the same filename within a collection selects one TXT. Older numbered library files with the same name are combined while preserving captions. Search options are labeled Whole word only and Anywhere in text, with examples in the dropdown. Multi-computer captioning is being prepared for up to 16 computers: each handles one photo and takes the next when free. Select PCs or enter one address per line. TXT keeps source order; after stopping, change computers and resume unfinished photos. If the output folder disappears, continuation creates new files from saved captions. Start library synchronization in Settings → Data & templates.',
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
