(() => {
  'use strict';
  const project = document.documentElement.dataset.project;
  const prefix = 'project2107:' + project + ':';
  const status = document.getElementById('status');
  let toastTimer;
  const read = (key, fallback = null) => { try { const raw = localStorage.getItem(prefix + key); return raw === null ? fallback : JSON.parse(raw); } catch { return fallback; } };
  const write = (key, value) => { try { localStorage.setItem(prefix + key, JSON.stringify(value)); return true; } catch { return false; } };
  const notify = message => { status.textContent = message; clearTimeout(toastTimer); toastTimer = setTimeout(() => { status.textContent = ''; }, 4500); };
  const theme = read('theme', 'light');
  document.documentElement.dataset.theme = theme === 'dark' ? 'dark' : 'light';
  document.getElementById('theme').addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next; write('theme', next);
  });
  const pages = [...document.querySelectorAll('.page')];
  const launch = document.getElementById('l2-launch');
  if (launch) {
    function setupPicker(group, initial) {
      const buttons = [...launch.querySelectorAll('[data-pick-' + group + ']')];
      const blocks = [...launch.querySelectorAll('[data-launch-' + group + ']')];
      const value = b => b.getAttribute('data-pick-' + group);
      function choose(option) {
        buttons.forEach(b => b.setAttribute('aria-pressed', value(b) === option));
        blocks.forEach(x => { x.hidden = x.getAttribute('data-launch-' + group) !== option; });
      }
      buttons.forEach(b => b.addEventListener('click', () => choose(value(b))));
      choose(initial);
    }
    const unix = /Mac|Linux/i.test(navigator.platform) && !/Android|iPhone|iPad/i.test(navigator.userAgent);
    setupPicker('os', unix ? 'unix' : 'win');
    setupPicker('mode', 'new');
  }
  const guide = document.getElementById('l2-pr');
  function choosePR(group, attr, value) {
    if (!guide) return;
    if (group === 'task' && guide.querySelector('[data-pick-task][aria-pressed=true]')?.dataset.pickTask !== value) {
      choosePR('start','start','new');
    }
    guide.querySelectorAll('[data-pick-' + group + ']').forEach(button => {
      button.setAttribute('aria-pressed', String(button.getAttribute('data-pick-' + group) === value));
    });
    guide.querySelectorAll('[data-pr-' + attr + ']').forEach(el => {
      el.hidden = el.getAttribute('data-pr-' + attr) !== value;
    });
  }
  if (guide) {
    guide.querySelectorAll('[data-pick-task]').forEach(button => button.addEventListener('click', () => {
      const num = button.dataset.pickTask;
      choosePR('task','for',num);
      history.replaceState(null, '', '#lessons/2/pr-' + num);
    }));
    guide.querySelectorAll('[data-pick-start]').forEach(button => button.addEventListener('click', () => {
      choosePR('start','start',button.dataset.pickStart);
    }));
  }
  const primer = document.getElementById('l2-learn');
  function updatePrimerTip() {
    const example = primer?.querySelector('[data-learn-panel]:not([hidden]) pre');
    if (example && example.clientWidth) {
      example.parentElement.querySelector('[data-scroll-tip]').hidden = example.scrollWidth <= example.clientWidth;
    }
  }
  function choosePrimer(number) {
    if (!primer) return;
    primer.querySelectorAll('[data-learn-tab]').forEach(tab => {
      if (tab.dataset.learnTab === number) tab.setAttribute('aria-current', 'true');
      else tab.removeAttribute('aria-current');
    });
    primer.querySelectorAll('[data-learn-panel]').forEach(panel => {
      panel.hidden = panel.dataset.learnPanel !== number;
    });
  }
  if (primer) {
    window.addEventListener('resize', updatePrimerTip);
    const clearQuestion = row => {
      row.querySelectorAll('[data-answer]').forEach(b => b.setAttribute('aria-pressed','false'));
      row.querySelector('.learn-hint').textContent = '';
      delete row.dataset.result;
    };
    primer.addEventListener('click', event => {
      const button = event.target.closest('[data-answer], [data-learn-reset]');
      if (!button) return;
      const panel = button.closest('[data-learn-panel]');
      const rows = [...panel.querySelectorAll('.learn-question')];
      if (button.hasAttribute('data-learn-reset')) {
        rows.forEach(clearQuestion);
        rows[0].querySelector('button').focus();
      } else {
        const row = button.closest('.learn-question');
        clearQuestion(row);
        button.setAttribute('aria-pressed', 'true');
        row.dataset.result = button.dataset.answer;
        const message = button.dataset.answer === '1' ? 'Верно! ' : 'Попробуй ещё. ';
        row.querySelector('.learn-hint').textContent = message + button.dataset.note;
      }
      const done = rows.filter(row => row.dataset.result === '1').length;
      panel.querySelector('[data-learn-progress]').textContent = 'Верно ' + done + ' из ' + rows.length;
    });
  }
  choosePrimer('11');
  function navigate() {
    const [pageName, sub, target] = location.hash.slice(1).split('/');
    const numbers = [...document.querySelectorAll('[data-lesson]')].map(el => el.dataset.lesson);
    let number = numbers.includes(sub) ? sub : numbers[numbers.length - 1];
    let slot = /^\d+$/.test(sub) ? target : sub;
    // Старые ссылки из личных задач первого занятия ведут к общей схеме.
    if (pageName === 'lessons' && sub === '1' && /^task-[1-3]$/.test(slot)) {
      slot = 'schema';
      history.replaceState(null, '', '#lessons/1/schema');
    }
    if (pageName === 'lessons' && /^\d+$/.test(sub) && !numbers.includes(sub)) {
      history.replaceState(null, '', '#lessons/' + number);
    }
    if (pageName === 'lessons' && number === '2' && /^learn(?:-1[123])?$/.test(slot)) {
      choosePrimer(slot.split('-')[1] || '11');
      slot = 'learn';
    }
    if (pageName === 'lessons' && number === '2' && /^pr-1[123]$/.test(slot)) {
      choosePR('task','for',slot.slice(3));
      slot = 'pr';
    }
    // Ссылки из первых раздаточных материалов продолжают открывать те же упражнения.
    const practice = pageName === 'lessons' && ['2','3'].includes(number) && ['data','lab','draft'].includes(slot);
    const separate=!!document.getElementById('l3-data');
    if (practice && number === '2' && numbers.includes('3') && !separate) {
      number = '3';
      history.replaceState(null, '', '#lessons/3/' + slot);
    }
    if (practice && number === '2') document.getElementById('l2-next').open = true;
    const anchor = pageName === 'lessons' && slot ? 'l' + (practice && !separate ? '2' : number) + '-' + slot : slot;
    document.querySelectorAll('[data-lesson]').forEach(p => { p.hidden = p.dataset.lesson !== number; });
    document.querySelectorAll('[data-tab]').forEach(a => {
      if (a.dataset.tab === number) a.setAttribute('aria-current','step');
      else a.removeAttribute('aria-current');
    });
    const page = pages.find(p => p.id === pageName) || pages[0];
    pages.forEach(p => { p.hidden = p !== page; });
    document.querySelectorAll('.nav a').forEach(a => {
      if (a.hash === '#' + page.id) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    document.getElementById('breadcrumb').textContent = page.dataset.title;
    if (pageName === 'lessons' && number === '2') updatePrimerTip();
    if (anchor) document.getElementById(anchor)?.scrollIntoView(); else window.scrollTo(0, 0);
  }
  window.addEventListener('hashchange', navigate); navigate();
  // При открытии HTML с диска Chrome показывает соседний PNG вместо скачивания.
  if (location.protocol === 'file:') {
    const photo = document.querySelector('#l1-comparison a[download]');
    if (photo) { photo.removeAttribute('download'); photo.textContent = 'Открыть PNG ↗'; }
  }
  const lab = document.getElementById('lab-choice');
  if (lab) {
    const draw = () => document.querySelectorAll('[data-record]').forEach(node => {
      node.hidden = node.dataset.record !== lab.value;
    });
    lab.addEventListener('change', draw);
    draw();
  }
  const checks = [...document.querySelectorAll('input[data-check]')];
  let stored = read('checks', {});
  if (!stored || typeof stored !== 'object' || Array.isArray(stored)) stored = {};
  function progress() {
    const studentChecks = checks;
    const done = studentChecks.filter(c => c.checked).length;
    document.querySelectorAll('[data-progress]').forEach(p => { p.max = studentChecks.length; p.value = done; });
    document.querySelectorAll('[data-progress-text]').forEach(p => { p.textContent = `${done} из ${studentChecks.length} шагов отмечено`; });
  }
  checks.forEach(c => {
    c.checked = stored[c.dataset.check] === true;
    c.addEventListener('change', () => {
      stored[c.dataset.check] = c.checked;
      if (!write('checks', stored)) notify('Браузер не сохранил отметки. Скачайте отчёт перед закрытием.');
      progress();
    });
  }); progress();
  document.querySelectorAll('textarea[data-draft]').forEach(input => {
    const key = 'draft:' + input.dataset.draft;
    const saved = read(key, null);
    if (typeof saved === 'string') input.value = saved;
    const hint = document.getElementById(input.id+'-status') || document.getElementById('draft-status'), normal = hint.textContent;
    input.addEventListener('input', () => {
      hint.textContent = write(key, input.value) ? normal : 'Браузер не сохранил черновик. Скопируй ответ до закрытия страницы.';
    });
  });
  document.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const target = document.getElementById(b.dataset.copy);
    const draft = target instanceof HTMLTextAreaElement;
    const text = (draft ? target.value : target.textContent).trim();
    if (!text) { notify('Сначала введи ответ.'); return; }
    try { await navigator.clipboard.writeText(text); notify(draft && target.id!=='sig-sql' ? 'Ответ скопирован. Вставь его в чат.' : 'Текст скопирован'); }
    catch {
      if (draft) { target.focus(); target.select(); }
      else { const range = document.createRange(); range.selectNodeContents(target); const selection = window.getSelection(); selection.removeAllRanges(); selection.addRange(range); }
      notify('Текст выделен. Скопируйте его сочетанием клавиш.');
    }
  }));
  document.querySelectorAll('[data-print]').forEach(b => b.addEventListener('click', () => window.print()));
  const download = (name, body, type) => { const url = URL.createObjectURL(new Blob([body], { type })); const a = document.createElement('a'); a.href = url; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); };
  document.querySelectorAll('[data-export]').forEach(b => b.addEventListener('click', () => {
    const n = Number(b.dataset.export);
    const group = checks.filter(c => c.dataset.group === 'lesson'+n);
    download(project+'-lesson'+n+'-checklist.json', JSON.stringify({project,lesson:n,exportedAt:new Date().toISOString(),checks:group.map(c=>({task:c.parentElement.textContent.trim(),done:c.checked}))},null,2),'application/json');
  }));
  const defaultRepo = document.documentElement.dataset.repository || '';
  let links = read('links', {}); if (!links || typeof links !== 'object' || Array.isArray(links)) links = {};
  if (!links.repo) links.repo = defaultRepo;
  const validLink = value => { try { const u = new URL(value); return u.protocol === 'https:' && u.hostname === 'github.com' && !u.username && !u.password; } catch { return false; } };
  function renderLinks() {
    document.querySelectorAll('[data-repo-links]').forEach(container => {
      container.replaceChildren();
      [['repo','Репозиторий'],['issues','Задачи'],['board','Доска команды']].forEach(([key,label]) => {
        const value = key === 'issues' && typeof links.repo === 'string' ? links.repo.replace(/\/$/, '') + '/issues' : links[key];
        if (typeof value === 'string' && validLink(value)) { const a = document.createElement('a'); a.href = value; a.textContent = label; a.className = 'btn'; a.target = '_blank'; a.rel = 'noopener noreferrer'; container.appendChild(a); }
      });
      if (!container.childElementCount) { const p = document.createElement('p'); p.className='empty-link'; p.textContent='Ссылки на учебный репозиторий и доску появятся после их создания.'; container.appendChild(p); }
    });
  }
  ['repo','board'].forEach(key => { document.getElementById(key).value = typeof links[key] === 'string' ? links[key] : ''; });
  document.getElementById('link-form').addEventListener('submit', event => {
    event.preventDefault(); const next = {};
    for (const key of ['repo','board']) { const value = document.getElementById(key).value.trim(); if (value && !validLink(value)) { notify('Укажите HTTPS-ссылку на github.com.'); return; } next[key]=value; }
    if (!next.repo) next.repo = defaultRepo;
    links=next; const ok=write('links',links); renderLinks(); notify(ok?'Ссылки сохранены в этом браузере':'Ссылки показаны до закрытия страницы; сохранение недоступно');
  }); renderLinks();
})();
