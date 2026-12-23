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

// Тренажёр занятия 02. Нет обращений к HTTP API и к файлам ученика.
(() => {
  'use strict';
  const root = document.getElementById('sql-lab');
  if (!root) return;
  const $ = id => document.getElementById('lab-' + id);
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  const labels = {printing:'Печатается', cancelled:'Отменена', review:'Нужно решение',
    completed:'Нужна проверка', queued:'В очереди'};
  const fields = ['id','part_name','quantity','material_id','status'];
  const initialRows = JSON.parse($('data').textContent);
  const records = new Map();
  const ids = [27, 29];
  const query = $('query'), choice = $('choice'), message = $('message');
  const grid = root.querySelector('.lab-table'), copy = root.querySelector('[data-copy="lab-report"]');
  const select = id => 'SELECT * FROM requests WHERE id = ' + id + ';';
  const examples = [
    ['№ 27', select(27)], ['№ 29', select(29)],
    ['Запуски № 27', 'SELECT r.part_name, a.job_id, a.status\nFROM requests r JOIN print_attempts a\nON r.id = a.request_id\nWHERE r.id = 27 ORDER BY a.id;'],
    ['В очереди', "SELECT * FROM requests\nWHERE status = 'queued' ORDER BY id;"],
    ['По статусам', 'SELECT status, COUNT(*) AS total\nFROM requests GROUP BY status\nORDER BY status;'],
    ['Поставить 5', 'UPDATE requests SET quantity = 5\nWHERE id = 27;'],
    ['Вернуть 2', 'UPDATE requests SET quantity = 2\nWHERE id = 27;']
  ];
  for (const [title, sql] of examples) {
    const button = el('button',title,'btn');
    button.type = 'button';
    button.addEventListener('click', () => {
      query.value = sql;
      if (sql === select(27) || sql === select(29)) preview(sql === select(27) ? 27 : 29);
      edited();
    });
    $('examples').append(button);
  }

  function preview(id) {
    choice.value = id;
    const row = records.get(id);
    $('name').textContent = row[1];
    $('qty').textContent = row[2] + ' шт.';
    $('state').textContent = row[4];
    $('json').textContent = JSON.stringify(Object.fromEntries(fields.map((f,i)=>[f,row[i]])), null, 2);
  }
  function updateList() {
    choice.replaceChildren(...Array.from(records, ([id,r]) => new Option('№ ' + id + ' · ' + r[1], id)));
  }
  function say(text, tone = '') {
    message.textContent = text;
    message.dataset.tone = tone;
  }
  function edited() {
    grid.hidden = true;
    [...$('examples').children].forEach((btn, i) => btn.setAttribute('aria-pressed', query.value.trim() === examples[i][1]));
    $('run').disabled = !query.value.trim();
    say('Пример заполняет редактор. Для запуска нажми «Выполнить» или Ctrl / ⌘ + Enter.');
  }
  choice.addEventListener('change', () => {
    preview(Number(choice.value));
    query.value = select(choice.value);
    edited();
  });
  query.addEventListener('input', edited);
  query.addEventListener('keydown', event => {
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
      event.preventDefault();
      if (!event.repeat) $('run').click();
    }
  });

  // Библиотека загружается с этого же сайта при первом запуске SQL.
  let engine;
  function loadEngine() {
    if (!engine) engine = new Promise((resolve, reject) => {
      const script = el('script');
      script.src = 'sqlite.js?v=ac27161d927e';
      const timer = setTimeout(fail, 15000);
      function fail() {
        clearTimeout(timer);
        script.remove();
        engine = null;
        reject(Error('Не удалось загрузить SQLite. Проверь подключение и повтори запуск.'));
      }
      script.onerror = fail;
      script.onload = () => {
        clearTimeout(timer);
        if (!window.lessonWorkerSource) return fail();
        resolve(new Blob([window.lessonWorkerSource], {type:'text/javascript'}));
      };
      document.head.append(script);
    });
    return engine;
  }
  async function execute(sql) {
    const url = URL.createObjectURL(await loadEngine());
    let worker, timer;
    try {
      worker = new Worker(url);
      return await new Promise((resolve, reject) => {
        timer = setTimeout(() => reject(Error('Запрос превысил 4 секунды. Упрости его или добавь LIMIT. Данные сохранены.')), 4000);
        worker.onerror = () => reject(Error('Не удалось выполнить запрос. Попробуй более простой пример.'));
        worker.onmessage = ({data}) => data.error ? reject(Error(data.error)) : resolve(data);
        worker.postMessage({query:sql, records:[...records.values()]});
      });
    } finally {
      clearTimeout(timer);
      worker?.terminate();
      URL.revokeObjectURL(url);
    }
  }
  function showTable({headers, rows, more, changed}) {
    const tr = (values, tag) => {
      const row = el('tr');
      for (const value of values) {
        const cell = el(tag, value ?? 'NULL');
        if (tag === 'th') cell.scope = 'col';
        row.append(cell);
      }
      return row;
    };
    grid.querySelector('thead').replaceChildren(tr(headers, 'th'));
    grid.querySelector('tbody').replaceChildren(...rows.map(row => tr(row, 'td')));
    grid.hidden = false;
    grid.scrollTo(0,0);
    if (changed) {
      records.set(changed[0],changed);
      updateList();
      preview(changed[0]);
      clearMarks();
      say('Заявка № ' + changed[0] + ' обновлена. Сверь карточку с таблицей и проверь подписи заново.', 'ok');
    } else {
      const index = headers.indexOf('id');
      if (rows.length === 1 && headers.includes('part_name') && records.has(rows[0][index])) preview(rows[0][index]);
      say(more ? 'Показаны первые 100 строк. Уточни условие WHERE.' :
        rows.length ? 'Строк в результате — ' + rows.length : 'Совпадений нет. Проверь условие WHERE.', 'ok');
    }
  }
  $('run').addEventListener('click', async () => {
    const controls = [query, choice, $('run'), $('reset'), ...$('examples').children];
    controls.forEach(node => node.disabled = true);
    grid.hidden = true;
    say('Выполняем запрос…');
    try { showTable(await execute(query.value)); }
    catch (error) { say(error.message, 'error'); }
    finally { controls.forEach(node => node.disabled = false); }
  });

  for (const id of ids) {
    const box = el('fieldset'), input = el('input'), state = el('select');
    input.type = 'text';
    input.id = 'lab-label-' + id;
    input.maxLength = 140;
    input.placeholder = 'Название · количество шт.';
    state.id = 'lab-status-' + id;
    state.add(new Option('Выбери статус', ''));
    for (const text of Object.values(labels)) state.add(new Option(text,text));
    const mark = el('p', '', 'lab-mark');
    mark.id = 'lab-mark-' + id;
    box.append(el('legend', 'Заявка № ' + id));
    for (const [title, control] of [['Подпись',input],['Статус',state]]) {
      const label = el('label', title);
      label.htmlFor = control.id;
      control.setAttribute('aria-describedby',mark.id);
      box.append(label, control);
    }
    box.append(mark);
    root.querySelector('.lab-pair').append(box);
  }
  function clearMarks() {
    for (const id of ids) $('mark-' + id).textContent = '';
    $('score').textContent = '';
    $('report').textContent = '';
    $('report').hidden = true;
    copy.hidden = true;
  }
  $('answers').addEventListener('input', clearMarks);
  const normalize = s => s.trim().replace(/\s+/g,' ').toLocaleLowerCase('ru');
  function checkRow(id) {
    const [, name, qty,, status] = records.get(id);
    const input = $('label-' + id).value.trim(), state = $('status-' + id).value;
    const parts = normalize(input).match(/^(.+?)\s*(?:[·•×—–,:-]|\s)\s*(\d+)\s*шт\.?$/u);
    const hints = [];
    if (!parts) hints.push('Запиши название, число и «шт.» по образцу.');
    else {
      if (normalize(parts[1]) !== normalize(name)) hints.push('Сверь название с part_name.');
      if (Number(parts[2]) !== qty) hints.push('Сверь число с текущим quantity.');
    }
    if (state !== labels[status]) {
      const clues = {review:'Решение о выдаче ещё не принято.',queued:'Заявка ждёт свободного принтера.',
        printing:'Принтер работает прямо сейчас.',completed:'Печать завершена, деталь нужно осмотреть.',
        cancelled:'Печать отменили.'};
      hints.push(state ? 'Проверь статус. ' + clues[status] : 'Выбери перевод статуса.');
    }
    const mark = $('mark-' + id);
    mark.textContent = hints.join(' ') || 'Верно! Подпись и статус совпали.';
    mark.dataset.tone = hints.length ? 'error' : 'ok';
    return hints.length ? null : '№ ' + id + ' · ' + input + ' · ' + state;
  }
  $('answers').addEventListener('submit', event => {
    event.preventDefault();
    clearMarks();
    const results = ids.map(checkRow).filter(Boolean);
    const value = $('count').value.trim();
    const queued = [...records.values()].filter(r => r[4] === 'queued').length;
    const countOK = !value || value === String(queued);
    const done = results.length === ids.length && countOK;
    $('score').dataset.tone = done ? 'ok' : 'error';
    $('score').textContent = 'Правильных карточек — ' + results.length + ' из 2.' +
      (value ? countOK ? ' Число заявок в очереди верное.' : ' Пересчитай строки по запросу «В очереди».' : '') +
      (done ? ' Покажи результат руководителю.' : '');
    if (done) {
      if (value) results.push('В очереди — ' + value);
      $('report').textContent = ['Мейкерспейс · практика в браузере', ...results].join('\n');
      $('report').hidden = false;
      copy.hidden = false;
    }
  });
  function reset() {
    records.clear();
    for (const row of initialRows) records.set(row[0],row);
    updateList();
    preview(27);
    query.value = select(27);
    edited();
    $('answers').reset();
    clearMarks();
  }
  $('reset').addEventListener('click', () => {
    reset();
    say('Восстановлены исходные 15 заявок. Ответы тренажёра очищены.');
  });
  reset();
})();

// Занятие 03. Проверяем локально по исходным учебным данным.
(() => {
  'use strict';
  const form = document.getElementById('l3-table');
  if (!form) return;
  const byId = id => document.getElementById(id);
  const reference = JSON.parse(byId('ms-practice-data').textContent);
  const key = 'project2107:makerspace:lesson3:attempts:v1';
  const result = byId('ms-result');
  const storage = byId('ms-storage');
  const fields = reference.flatMap(([n, ...values]) => values.map((value, col) => ({
    input: byId('ms-' + n + '-' + col), value, col
  })));
  const hints = [
    'Сверь название с part_name. Количество и «шт.» здесь не нужны.',
    'Смотри quantity в заявке. Это число заказанных деталей.',
    'Сосчитай все объекты в print_attempts для этого request_id, включая отменённые запуски.',
    'В ответе print_attempts посчитай только объекты со status = completed.',
    'В ответе print_attempts посчитай только объекты со status = cancelled.'
  ];
  const validText = s => s.trim().normalize('NFC').toLocaleLowerCase('ru');
  function verdict({input, value, col}) {
    const text = input.value.trim();
    if (!text) return 'empty';
    const ok = col === 0 ? validText(text) === validText(value)
                         : /^[0-9]+$/.test(text) && Number(text) === value;
    return ok ? 'ok' : 'wrong';
  }

  function mark(field, state) {
    const el = field.input;
    el.dataset.state = state;
    el.nextElementSibling.textContent = ({ok:'✓', wrong:'×', empty:'…'})[state] || '';
    if (state === 'wrong' || state === 'empty') el.setAttribute('aria-invalid','true');
    else el.removeAttribute('aria-invalid');
    const hint = state === 'wrong' ? hints[field.col] : state === 'empty' ? 'Заполни поле' : '';
    el.title = state === 'ok' ? 'Верно' : hint;
  }

  function render(checked) {
    const filled = fields.filter(f => f.input.value.trim()).length;
    const correct = fields.filter(f => f.input.dataset.state === 'ok').length;
    byId('ms-progress').textContent = (checked ? 'Верно ' + correct : 'Заполнено ' + filled) + ' из ' + fields.length;
    result.replaceChildren();
    result.dataset.tone = '';
    if (!checked) return;
    if (correct === fields.length) {
      result.dataset.tone = 'ok';
      result.textContent = 'Все четыре строки верны! Объясни, почему количество деталей и число запусков могут различаться. Теперь сравни свой способ подсчёта с Kotlin.';
      byId('ms-kotlin').open = true;
      return;
    }
    const error = fields.find(f => f.input.dataset.state === 'wrong');
    const first = error || fields.find(f => f.input.dataset.state === 'empty');
    const label = first.input.getAttribute('aria-label');
    let message = hints[first.col];
    if (error && first.col && !/^[0-9]+$/.test(first.input.value.trim())) {
      message = 'Введи целое число от нуля без единиц измерения.';
    }
    result.dataset.tone = 'check';
    const summary = document.createElement('strong');
    const empty = fields.length - filled;
    const wrong = filled - correct;
    summary.textContent = ['Верно ' + correct + ' из ' + fields.length,
      wrong && 'исправить ' + wrong, empty && 'заполнить ' + empty].filter(Boolean).join(' · ');
    const hint = document.createElement('div');
    hint.textContent = label + '. ' + message;
    const jump = document.createElement('button');
    jump.type = 'button';
    jump.className = 'btn';
    jump.textContent = 'К полю';
    jump.addEventListener('click', () => first.input.focus());
    result.append(summary, hint, jump);
  }

  function store(checked) {
    const answers = Object.fromEntries(fields.map(({input})=>[input.id, input.value]));
    try {
      localStorage.setItem(key,JSON.stringify({answers,checked}));
      storage.textContent = 'Ответы сохранены в этом браузере.';
    } catch {
      storage.textContent = 'Браузер не сохраняет ответы. До конца работы оставь вкладку открытой.';
    }
  }

  function check() {
    fields.forEach(f=>mark(f,verdict(f)));
    render(true);
  }

  let saved;
  try { saved = JSON.parse(localStorage.getItem(key)); }
  catch { storage.textContent = 'Не удалось прочитать ответы. Можно заполнить таблицу заново.'; }
  for (const f of fields) {
    const previous = saved?.answers?.[f.input.id];
    if (typeof previous === 'string') f.input.value = previous;
    f.input.addEventListener('input',()=>{
      mark(f,'');
      render(false);
      store(false);
    });
  }
  if (saved?.checked === true) check();
  else render(false);
  form.addEventListener('submit', event=>{
    event.preventDefault();
    check();
    store(true);
  });
  byId('ms-clear').addEventListener('click',()=>{
    if (fields.some(f=>f.input.value) && !window.confirm('Очистить только ответы в таблице запусков?')) return;
    for (const f of fields) { f.input.value=''; mark(f,''); }
    render(false);
    byId('ms-kotlin').open=false;
    try {
      localStorage.removeItem(key);
      storage.textContent='Ответы остаются в этом браузере.';
    } catch {
      storage.textContent='Удалось очистить только текущую вкладку.';
    }
    fields[0].input.focus();
  });
})();

// Один и тот же пример для кода, буфера обмена и карточки.
(() => {
  const lab = document.getElementById('l3-lab');
  if (!lab) return;
  const cases = JSON.parse(lab.querySelector('#ms-examples').textContent);
  const preview = lab.querySelector('.ms-output');
  const code = lab.querySelector('#ms3-example');
  const checked = id => lab.querySelector('#ms-' + id).checked;

  function updateExample() {
    const example = cases[lab.querySelector('[name="ms-pair"]:checked').value];
    const column = checked('column');
    const padded = checked('pad');
    const large = checked('size');
    const bold = checked('bold');
    const mono = checked('mono');
    const colored = checked('color');
    const layout = column ? 'Column' : 'Row';
    const edge = column ? 'top' : 'start';
    const pad = 'Modifier.padding(' + edge + ' = 8.dp)';
    const args = [example.fields[1]];
    if (padded) args.push('modifier = ' + pad);
    if (large) args.push('fontSize = 18.sp');
    if (bold) args.push('fontWeight = FontWeight.Bold');
    if (mono) args.push('fontFamily = androidx.compose.ui.text.font.FontFamily.Monospace');
    if (colored) args.push('color = tint');
    const second = large || bold || mono || colored
      ? 'Text(\n        ' + args.join(',\n        ') + '\n    )'
      : 'Text(' + example.fields[1] + (padded ? ', ' + pad : '') + ')';
    code.textContent = (colored ? example.tint + '\n' : '') + [
      layout + ' {',
      '    Text(' + example.fields[0] + ')',
      '    ' + second,
      '}'
    ].join('\n');
    lab.querySelector('#ms-param').textContent = 'Параметр · ' + example.param;
    lab.querySelector('#ms-mono-tip').hidden = !mono;
    lab.querySelectorAll('.ms-compare label span').forEach((el, i) => {
      el.textContent = example.states[i][0];
    });
    const [, first, value, highlight] = example.states[lab.querySelector('[name="ms-state"]:checked').value];
    lab.querySelector('#ms-note').textContent = example.note;
    preview.dataset.flow = layout.toLowerCase();
    preview.dataset.pad = padded;
    preview.dataset.large = large;
    preview.dataset.bold = bold;
    preview.dataset.mono = mono;
    preview.dataset.tint = colored;
    preview.style.setProperty('--ms-tint', '#' + (highlight ? example.accent : example.regular));
    preview.children[0].textContent = first;
    preview.children[1].textContent = value;
  }
  lab.addEventListener('change', event => {
    if (event.target.name === 'ms-pair') lab.querySelector('[name="ms-state"][value="0"]').checked = true;
    updateExample();
  });
  updateExample();
})();

// В карточке и в описании PR должен быть один и тот же номер Issue.
(() => {
  const role = document.getElementById('ms3-role');
  if (!role) return;
  const draft = document.getElementById('ms3-draft');
  const status = document.getElementById('ms3-draft-status');
  const copy = document.getElementById('ms3-copy-pr');
  const current = document.getElementById('ms3-current');
  const prefix = 'project2107:makerspace:lesson3:pr:';
  const memory = new Map();
  function read(key) {
    if (memory.has(key)) return memory.get(key);
    try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
  }
  function save(key, value) {
    memory.set(key, value);
    try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch { return false; }
  }
  // Оставляем доступ к заметкам, написанным до привязки задач.
  const legacy = read(document.getElementById('overview') ?
    'project2107:makerspace:draft:lesson3-compose' : '2107.compose.ms3-draft');
  if (typeof legacy === 'string' && legacy) role.options[0].textContent = 'Прежний черновик без роли';
  const hint = 'Для каждой роли черновик хранится отдельно в этом браузере.';
  function show(issue) {
    role.value = issue || '';
    if (!role.value) role.selectedIndex = 0;
    const option = role.selectedOptions[0];
    current.hidden = !role.value;
    draft.hidden = !role.value && !legacy;
    draft.readOnly = !role.value;
    copy.disabled = !role.value;
    if (!role.value) {
      draft.value = legacy || '';
      status.textContent = legacy ? 'Прежние заметки доступны для чтения. Выбери роль для нового описания PR.' : 'Сначала выбери свою роль.';
      return;
    }
    const task = document.getElementById('l3-task-' + option.dataset.role);
    const line = task.querySelector('[data-closes]').textContent;
    current.querySelector('a').href = task.querySelector('[data-issue]').href;
    current.querySelector('a').textContent = 'Issue #' + role.value + ' ↗';
    current.querySelector('code').textContent = line;
    const template = draft.defaultValue.replace('{issue}',role.value)
      .replace('{role}','MS-' + option.dataset.role.padStart(2,'0')).replace('{file}',option.dataset.file);
    draft.value = read(prefix + role.value) ?? template;
    status.textContent = hint;
  }
  function choose(issue) {
    show(issue);
    save(prefix + 'selected',role.value);
  }
  document.querySelectorAll('[data-pr-issue]').forEach(a => {
    a.addEventListener('click',() => choose(a.dataset.prIssue));
  });
  role.addEventListener('change',() => choose(role.value));
  draft.addEventListener('input',() => {
    if (role.value) status.textContent = save(prefix + role.value,draft.value)
      ? hint : 'Хранилище недоступно. Скопируй текст до закрытия страницы.';
  });
  copy.addEventListener('click',async () => {
    const expected = current.querySelector('code').textContent;
    const lines = draft.value.split(/\r?\n/).map(x => x.trim());
    const links = draft.value.match(/\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+(?:[\w.-]+\/[\w.-]+)?#\d+/gi) || [];
    if (!lines.includes(expected) || links.length !== 1) {
      status.textContent = 'Проверь описание. Оставь одну отдельную строку «' + expected + '».';
      draft.focus();
      return;
    }
    try {
      await navigator.clipboard.writeText(draft.value.trim());
      status.textContent = 'Описание скопировано. Вставь его в PR вместо шаблона GitHub.';
    } catch {
      draft.focus();
      draft.select();
      status.textContent = 'Текст выделен. Нажми Ctrl+C или ⌘C, затем вставь в описание PR.';
    }
  });
  show(read(prefix + 'selected'));
})();

;(() => {
  const frame = document.getElementById('fh-frame');
  if (!frame) return;
  const block = document.getElementById('l4-lab');
  let step = 'api';
  const full = document.getElementById('fh-full');
  const updateLink = () => { full.href = frame.dataset.src + '#' + step; };
  const er=document.getElementById('l4-er');
  const display = () => {
    if(location.hash==='#lessons/4/er'){
      if(er.hidden)document.getElementById('l4-model').scrollIntoView();
      else{er.open=true;er.scrollIntoView()}
      return;
    }
    if(location.hash==='#lessons/4/lab-draft')history.replaceState(null,'','#lessons/4/lab-mermaid');
    const route = location.hash.match(/^#lessons\/4\/lab(?:-(live|mermaid|A|B|C|end))?$/);
    if (!route && !frame.hasAttribute('src')) return;
    if (route) step = route[1] || 'api';
    updateLink();
    if (!frame.hasAttribute('src')) frame.src = frame.dataset.src + '#' + step;
    else if (route) frame.contentWindow.postMessage({openFullHeat:step}, '*');
    if (route) block.scrollIntoView();
  };
  window.addEventListener('message', event => {
    if (event.source !== frame.contentWindow || !event.data) return;
    const h = event.data.fullHeatHeight;
    if (Number.isFinite(h) && h > 200 && h < 80000) frame.style.height = Math.ceil(h) + 2 + 'px';
    const dest = event.data.fullHeatStep;
    if (['api','live','mermaid','A','B','C','end'].includes(dest) && dest !== step && !block.closest('[hidden]')) {
      step = dest;
      updateLink();
      history.replaceState(null, '', '#lessons/4/lab' + (step === 'api' ? '' : '-' + step));
      block.scrollIntoView();
    }
  });
  const observer = new IntersectionObserver(entries => {
    if (entries.some(x => x.isIntersecting)) {
      if (!frame.hasAttribute('src')) frame.src = frame.dataset.src;
      observer.disconnect();
    }
  }, {rootMargin:'350px'});
  observer.observe(frame);
  window.addEventListener('hashchange', display);
  document.addEventListener('click', event => {
    const a=event.target.closest('a');
    if (a && a.hash === location.hash && a.hash.startsWith('#lessons/4/lab')) display();
  });
  display();
})();

;(()=>{
  // Разметка одна для портала и автономного практикума.
  const model={"entities": {
    "print_requests": {"title": "Заявка", "pair": "", "why": "Одна строка на заказ. Номер заявки сохраняется, даже когда уточняют, что и в каком количестве нужно напечатать.", "fields": {
        "id": ["INTEGER", 28, "Номер заявки, по которому мы находим её в системе."],
        "status": ["TEXT", "awaiting_review", "Этап заказа. Здесь печать завершена и заявка ожидает проверки. Добавление учебного акта само по себе этот статус не меняет."]
      }},
    "request_revisions": {"title": "Версия заявки", "pair": "", "why": "Сохраняет условия заказа на конкретный момент. Если количество деталей изменилось, можно создать новую версию и сохранить прежнюю.", "fields": {
        "id": ["INTEGER", 128, "Внутренний номер записи о версии."],
        "request_id": ["INTEGER", 28, "К какой заявке относится версия."],
        "revision_no": ["INTEGER", 1, "Порядковый номер версии внутри заявки. У разных заявок может быть версия 1."],
        "title": ["TEXT", "Втулка", "Название детали в этой версии заказа."],
        "quantity": ["INTEGER", 1, "Сколько деталей попросил заказчик. В заявке № 28 нужна одна втулка."]
      }},
    "print_runs": {"title": "Плановая работа", "pair": "", "why": "Что мастерская собирается напечатать, на каком принтере и по какой версии заявки. Работа может появиться раньше печати. Например, работа № 104 по заявке № 29 ещё стоит в очереди.", "fields": {
        "id": ["INTEGER", 103, "Номер запланированной работы."],
        "request_id": ["INTEGER", 28, "Номер заказа. Он должен совпасть с заказом выбранной версии."],
        "revision_id": ["INTEGER", 128, "По какой версии заявки готовят печать."],
        "printer_id": ["INTEGER", 1, "На каком принтере запланирована работа."],
        "planned_quantity": ["INTEGER", 1, "Сколько деталей планируют изготовить за эту работу."],
        "state": ["TEXT", "awaiting_review", "Этап работы. В примере работа ожидает проверки."]
      }},
    "printers": {"title": "Принтер", "pair": "", "why": "Одна строка на устройство. На один принтер можно запланировать много работ, а его историю хранить по периодам.", "fields": {
        "id": ["INTEGER", 1, "Внутренний номер устройства."],
        "name": ["TEXT", "FullHeat", "Уникальное имя принтера в мастерской."]
      }},
    "printer_sessions": {"title": "Период истории", "pair": "", "why": "Объединяет записи одной истории принтера. После сброса истории коды могут повториться. Новое чтение через GET само по себе период не меняет.", "fields": {
        "id": ["INTEGER", 11, "Номер периода, внутри которого сравниваем задания."],
        "printer_id": ["INTEGER", 1, "Какому принтеру принадлежит этот период."]
      }},
    "printer_jobs": {"title": "Задание принтера", "pair": "А", "why": "Хранит один фактический запуск из истории. Файл можно печатать несколько раз. Запуск 0000C6 остаётся здесь, хотя руководитель пока не подтвердил его связь с заказом.", "fields": {
        "id": ["INTEGER", 9, "Внутренний номер строки. В попытке печати на него ссылается printer_job_id."],
        "printer_session_id": ["INTEGER", 11, "Период истории задания. У запуска 0000C9 это период № 11. В printer_sessions он ведёт к принтеру № 1 (FullHeat)."],
        "external_job_id": ["TEXT", "moonraker:0000C9:1.7758538443052092E9", "Внешняя метка из кода запуска и времени старта с префиксом moonraker. В одном периоде такая метка встречается один раз."],
        "job_id": ["TEXT", "0000C9", "Код из ответа принтера. Храним как текст, чтобы сохранить начальные нули."],
        "filename": ["TEXT", "3_втулка.gcode", "Имя файла G-code. В архиве оно совпадает у четырёх запусков."],
        "outcome": ["TEXT", "completed", "Исход, который сообщил принтер. Здесь печать завершена. Если исход ещё неизвестен, допустим NULL."]
      }},
    "print_attempts": {"title": "Попытка печати", "pair": "Б", "why": "Соединяет одну плановую работу с одним заданием принтера после подтверждения руководителя. У заказа № 28 три попытки. В примере показана последняя.", "fields": {
        "id": ["INTEGER", 203, "Номер попытки в базе мастерской."],
        "run_id": ["INTEGER", 103, "Ссылка на работу. В строке № 103 таблицы print_runs уже указаны заявка № 28 и принтер № 1."],
        "printer_job_id": ["INTEGER", 9, "Внутренний номер задания в printer_jobs. Для кода 0000C9 это строка 9."],
        "outcome": ["TEXT", "completed", "Состояние или исход попытки. После completed деталь ещё нужно осмотреть."]
      }},
    "quality_checks": {"title": "Акт приёмки", "pair": "В", "why": "Фиксирует результат проверки человеком. До приёмки у попытки № 203 акта нет. В примере показана запись, которая появляется после отметки о приёмке втулки.", "fields": {
        "id": ["INTEGER", 3, "Номер акта осмотра."],
        "attempt_id": ["INTEGER", 203, "Ссылка на проверенную попытку. От акта № 3 идём к попытке № 203, затем к работе № 103 и заявке № 28."],
        "accepted_quantity": ["INTEGER", 1, "Сколько деталей признали годными."],
        "rejected_quantity": ["INTEGER", 0, "Сколько изготовленных деталей забраковали."],
        "not_produced_quantity": ["INTEGER", 0, "Сколько деталей из плана не изготовили. Сумма трёх количеств равна плану работы."]
      }}
  }, "links": [
    ["print_requests", ["id"], "request_revisions", ["request_id"], "0..N"],
    ["request_revisions", ["request_id", "id"], "print_runs", ["request_id", "revision_id"], "0..N"],
    ["printers", ["id"], "print_runs", ["printer_id"], "0..N"],
    ["printers", ["id"], "printer_sessions", ["printer_id"], "0..N"],
    ["printer_sessions", ["id"], "printer_jobs", ["printer_session_id"], "0..N"],
    ["printer_jobs", ["id"], "print_attempts", ["printer_job_id"], "0..1"],
    ["print_runs", ["id"], "print_attempts", ["run_id"], "0..1"],
    ["print_attempts", ["id"], "quality_checks", ["attempt_id"], "0..1"]
  ]};
  const {entities,links}=model;
  const keys=Object.keys(entities);
  const fieldsOf=t=>Object.keys(entities[t].fields);
  const role=(t,k)=>k==='id'?'PK':links.some(([, ,child,fields])=>child===t&&fields.includes(k))?'FK':'';
  const theme={
    order:['#875016','#fff3df'],device:['#195d88','#e8f4fd'],
    job:['#086a60','#ddf5ee'],attempt:['#5c4092','#f1eafe'],check:['#8e3b57','#fbeaf1']
  };
  const pos={
    print_requests:[16,16,'order'], printers:[424,16,'device'], printer_sessions:[832,16,'device'],
    request_revisions:[16,190,'order'], print_runs:[424,190,'order'], printer_jobs:[832,190,'job'],
    quality_checks:[16,490,'check'], print_attempts:[424,490,'attempt']
  };
  const width=330, height=t=>62+24*fieldsOf(t).length;
  function box(t){
    const [x,y,tint]=pos[t], [ink,bg]=theme[tint], {title,pair,fields}=entities[t];
    let h=height(t);
    const rows=fieldsOf(t).map((field,i)=>{
      const key=role(t,field),top=57+24*i;
      return `<g transform="translate(0 ${top})">
        ${i%2?'<rect x="2" width="326" height="24" fill="#f3f6f9"/>':''}
        ${key?`<rect x="10" y="3" width="30" height="18" rx="4" fill="${key==='PK'?'#ffebc1':'#dbeef7'}"/>
        <text x="25" y="16" text-anchor="middle" fill="${key==='PK'?'#814312':'#16546e'}" font-size="12" font-weight="700">${key}</text>`:''}
        <text x="48" y="17" font-size="15" class="mono">${field}</text>
        <text x="318" y="17" font-size="13" class="mono" text-anchor="end" fill="#485d70">${fields[field][0]}</text>
      </g>`
    }).join('');
    return `<g class="entity" data-t="${t}" role="button" aria-label="${title} · ${t}. Показать поля и связи" tabindex="0" transform="translate(${x} ${y})">
      <title>${title} · ${t}</title>
      <rect width="330" height="${h}" rx="10" fill="#fff"/>
      <path d="M0 10Q0 0 10 0H320Q330 0 330 10V54H0Z" fill="${bg}"/>
      <text x="13" y="22" font-size="18" font-weight="700" fill="${ink}">${title}</text>
      <text x="13" y="43" class="mono" font-size="15" font-weight="600" fill="${ink}">${t}</text>
      ${pair?`<rect x="254" y="14" width="64" height="25" rx="7" fill="${ink}"/>
      <text x="286" y="31" font-size="14" fill="#fff" text-anchor="middle" font-weight="700">SQL · ${pair}</text>`:''}
      ${rows}
      <rect class="edge" fill="none" stroke="${ink}" stroke-width="1.5" width="330" height="${h}" rx="10"/>
    </g>`
  }
  function line([parent,,child,,howMany]){
    const [x0,y0]=pos[parent], [x1,y1]=pos[child];
    const label=(x,y,text)=>`<text x="${x}" y="${y}">${text}</text>`;
    let d,labels;
    if(x0===x1){
      const x=x0+width/2,y=y0+height(parent);
      d=`M${x} ${y}V${y1-5}`;
      labels=label(x+18,y+18,'1')+label(x+27,y1-10,howMany);
    }else if(y0===y1){
      const dir=x0<x1?1:-1,x=x0+(dir===1?width:0),end=x1+(dir===1?0:width),y=y0+height(parent)/2;
      d=`M${x} ${y}H${end-5*dir}`;
      labels=label(x+dir*11,y-10,'1')+label(end-26*dir,y-10,howMany);
    }else{
      // Задание принтера → попытка. Обходим правый нижний угол схемы.
      const x=x0+width/2,y=y0+height(parent),end=x1+width,h=y1+height(child)/2;
      d=`M${x} ${y}V${h-12}Q${x} ${h} ${x-12} ${h}H${end+5}`;
      labels=label(x+18,y+20,'1')+label(end+28,h-10,howMany);
    }
    return `<g data-link="${parent} ${child}" text-anchor="middle" font-weight="700" font-size="15" fill="#344e63">
      <path d="${d}" fill="none" stroke="#51697c" stroke-width="2.4" marker-end="url(#arr)"/>${labels}</g>`
  }
  function diagram(){
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1178 714" width="1178" height="714" role="group"
      aria-label="ER-диаграмма учебной базы мастерской" font-family="Arial, sans-serif" fill="#17344a">
      <title>Мейкерспейс · Восемь таблиц учебной базы</title>
      <desc>Заявка и версия ведут к плановой работе. Принтер связан с работой и периодами истории. Работа и задание встречаются в попытке. После осмотра появляется акт.</desc>
      <style>
       .mono{font-family:Menlo,Consolas,monospace}
       .entity[role=button]{cursor:pointer}
       .entity[role=button]:is(:focus,:hover) .edge,.entity[aria-pressed=true] .edge{stroke-width:4}
       .entity:focus{outline:none}
       .lit path{stroke:#0b8476;stroke-width:4}
      </style>
      <defs><marker id="arr" markerWidth="12" markerHeight="12" refX="8" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L10 5L0 10Z" fill="#51697c"/></marker></defs>
      <rect width="1178" height="714" fill="#f8fafc" rx="12"/>
      ${links.map(line).join('')}${Object.keys(pos).map(box).join('')}
      <g transform="translate(815 615)" font-size="15">
        <text font-weight="700" fill="#814312" y="12">PK</text><text x="58" y="12">Первичный ключ</text>
        <text font-weight="700" fill="#16546e" y="33">FK</text><text x="58" y="33">Поле внешнего ключа</text>
        <text font-weight="700" y="54">0..N</text><text x="58" y="54">Ноль, одна или много строк</text>
        <text font-weight="700" y="75">0..1</text><text x="58" y="75">Ноль или одна строка</text>
      </g>
    </svg>`;
  }
  const skin=`
  :host{display:block;color:var(--ink,#193547);font:16px/1.5 system-ui,sans-serif;overflow-wrap:anywhere;--border:var(--line,#cedbe1);--paper:var(--panel,#fff);--pale:var(--bg,#f4f7f9);--tint:var(--accent,#09645d)}
  *{box-sizing:border-box}
  p{margin:8px 0 14px}h3{margin:0 0 8px;line-height:1.28;font-size:21px}
  .bar,.buttons{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
  .bar{justify-content:space-between;margin-bottom:12px}
  button,select{cursor:pointer;max-width:100%;border:1px solid var(--border);border-radius:8px;color:inherit;background:var(--paper);font:600 14px/1.45 system-ui,sans-serif;padding:9px 12px}
  button:hover,button[aria-pressed=true]{border-color:var(--tint);color:var(--tint)}
  button:focus-visible,select:focus-visible,.paper:focus-visible{outline:3px solid var(--tint);outline-offset:3px}
  .paper{overflow:auto;max-width:100%;border:1px solid #cbd9e2;border-radius:12px;background:#f8fafc;scrollbar-color:#879cac #e5ecf2}
  .paper svg{display:block;width:100%;min-width:860px;height:auto}
  .paper.zoom svg{min-width:1280px}
  .paper.fit svg{min-width:0}
  .sub{font-size:14px;color:var(--muted,#455d71)}
  .chip{flex:1 1 200px;min-width:0;padding:10px 12px;border-radius:9px;background:var(--pale);font-size:14px}
  .chip b{display:block;font-size:15px}
  label{display:block;min-width:0}
  code{font:500 14px/1.5 ui-monospace,Menlo,Consolas,monospace;overflow-wrap:anywhere}
  .pick{margin-top:22px;border-top:1px solid var(--border);padding:16px 0 0;scroll-margin-top:16px}
  .pick:focus{outline:none}
  .title{font-size:19px;font-weight:700}
  .pair{display:inline-block;font-size:13px;font-weight:650;border-radius:6px;padding:3px 8px;background:var(--pale);color:var(--tint)}
  dl{margin:14px 0 18px;font-size:15px}
  dl>div{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1.9fr) minmax(0,.92fr);gap:12px;padding:11px 9px;border-bottom:1px solid var(--border);align-items:start}
  dt,dd{margin:0;min-width:0}
  dt code{font-weight:650}
  dd:last-child{font-size:14px}
  dt small{display:block;font-size:12px;margin:2px 0;color:var(--muted,#435b6d)}
  .link{margin:10px 0 0;background:var(--pale);padding:12px 14px;border-radius:10px}
  .link p{margin:2px 0 8px;font-size:14px}
  .match{display:grid;grid-template-columns:1fr minmax(46px,auto) 1fr;gap:10px;align-items:center}
  .match code{font-size:13.5px}
  .match b{font-size:14px;color:var(--tint);text-align:center}
  .match code:first-child{text-align:right}
  .link button{margin-top:8px;padding:6px 10px;font-size:13px}
  .back{margin-top:14px}
  @container diagram (max-width:675px){
   dl>div{grid-template-columns:1fr;gap:4px;padding:12px 0}
   .match{display:flex;flex-direction:column;gap:1px;padding:6px 0}
   .match code{text-align:center!important}
   .match+.match{border-top:1px solid var(--border)}
   .chip{flex-basis:100%}
   button,select{font-size:13px}
   .paper:not(.zoom):not(.fit) svg{min-width:840px}
  }
  @media print{.paper svg{min-width:0!important}.buttons,.back,button,select{display:none}.paper{break-inside:avoid}dl>div,.link{break-inside:avoid}}
  `;
  class FullHeatER extends HTMLElement{
    connectedCallback(){
      if(this.shadowRoot)return;
      const root=this.attachShadow({mode:'open'});
      const $=s=>root.querySelector(s);
      root.innerHTML=`<style>${skin}</style><div style="container:diagram / inline-size">
        <h3>От заявки до приёмки</h3>
        <p>На ER-диаграмме каждый прямоугольник — таблица. Начните с заявки № 28 и проследите путь до акта. Затем найдите, где к этой цепочке присоединяется задание принтера <code>0000C9</code>.</p>
        <div class="bar">
          <div class="chip"><b>PK · Первичный ключ</b>Отличает одну строку от всех остальных в таблице.</div>
          <div class="chip"><b>FK · Внешний ключ</b>Одно поле или несколько полей вместе указывают на строку другой таблицы.</div>
          <div class="chip"><b>Как читать стрелку</b>От одной строки к связанным с ней. Например, у заявки может быть несколько версий.</div>
        </div>
        <div class="bar">
          <div class="buttons"><button type="button" class="scale" aria-pressed="false">Увеличить</button>
            <button type="button" class="fit" aria-pressed="false">Вся схема</button>
            <button type="button" class="download">↓ Скачать SVG</button></div>
          <button type="button" class="jump">К описанию полей ↓</button>
        </div>
        <div class="paper" tabindex="0" role="region" aria-label="Схема с прокруткой">${diagram()}</div>
        <p class="sub">Нажмите на таблицу или выберите её ниже. Каждая пара проектировала все три новые таблицы. Метки «SQL» показывают, какую из них пара доработает в SQLite.</p>
        <div class="pick" tabindex="-1">
          <div class="bar"><span class="title">Поля и связи</span>
            <label>Таблица <select>${keys.map(t=>`<option value="${t}">${entities[t].title} · ${t}</option>`).join('')}</select></label>
          </div>
          <div class="info" aria-live="polite"></div>
          <button type="button" class="back">↑ Вернуться к диаграмме</button>
        </div>
        <p class="sub">Это учебная база SQLite. Пример показывает заявку № 28 после добавления акта. Для проверки правил в SQL используйте <code>UNIQUE</code> для уникальности и <code>CHECK</code> для проверки условия.</p>
      </div>`;
      const paper=$('.paper'),pick=$('.pick'),choice=$('select'),info=$('.info');
      const jumpTo=target=>{target.focus({preventScroll:true});target.scrollIntoView({block:'start'})};
      function render(t){
        const {fields,title,why,pair}=entities[t];
        choice.value=t;
        root.querySelectorAll('[data-t]').forEach(node=>node.setAttribute('aria-pressed',String(node.dataset.t===t)));
        root.querySelectorAll('[data-link]').forEach(node=>node.classList.toggle('lit',node.dataset.link.split(' ').includes(t)));
        const entries=fieldsOf(t).map(k=>{
          const [type,value,help]=fields[k];
          return `<div><dt><code>${k}</code><small>${[type,role(t,k)].filter(Boolean).join(' · ')}</small></dt>
            <dd>${help}</dd><dd><span class="sub">Пример</span><br><code>${value}</code></dd></div>`
        }).join('');
        const nearby=links.filter(([a,,b])=>a===t||b===t);
        const matches=nearby.map(([a,left,b,right,count])=>{
          const other=t===a?b:a;
          return `<div class="link">
            <p><b>${entities[a].title} → ${entities[b].title}</b> · 1 → ${count}</p>
            ${left.map((k,i)=>`<div class="match"><code>${a}.${k}</code><b>= ${entities[a].fields[k][1]} =</b><code>${b}.${right[i]}</code></div>`).join('')}
            <button type="button" data-other="${other}">Открыть · ${entities[other].title} →</button></div>`
        }).join('');
        info.innerHTML=`<div class="title">${title} · <code>${t}</code> <span class="pair">${pair?'SQL · пара '+pair:'Готовая таблица'}</span></div>
          <p>${why}</p>
          <div class="sub">Пример одной строки для заявки № 28 после приёмки втулки</div>
          <dl>${entries}</dl>
          <div class="title">Какие значения должны совпасть?</div>
          <p class="sub">В каждом блоке показана одна связь.${nearby.some(([,columns])=>columns.length>1)?' В составном внешнем ключе должны совпасть все указанные значения.':''}</p>${matches}`;
      }
      const select=t=>{render(t);jumpTo(pick)};
      const start=this.getAttribute('start');
      render(keys.includes(start)?start:'print_attempts');
      choice.onchange=()=>render(choice.value);
      info.onclick=e=>{const b=e.target.closest('[data-other]');if(b)select(b.dataset.other)};
      $('.jump').onclick=()=>jumpTo(pick);
      $('.back').onclick=()=>{
        jumpTo(paper);
        const box=$('[data-t="'+choice.value+'"]');
        const rect=box.getBoundingClientRect(),area=paper.getBoundingClientRect();
        paper.scrollLeft+=rect.x-area.x+(rect.width-area.width)/2
      };
      paper.onclick=e=>{const node=e.target.closest('[data-t]');if(node)select(node.dataset.t)};
      paper.onkeydown=e=>{
        if(e.target.dataset.t&&['Enter',' '].includes(e.key)){e.preventDefault();select(e.target.dataset.t)}
      };
      function scale(mode){
        const next=paper.classList.contains(mode)?'':mode;
        for(const [cls,btn] of [['zoom','.scale'],['fit','button.fit']]){
          paper.classList.toggle(cls,cls===next);
          $(btn).setAttribute('aria-pressed',String(cls===next));
        }
      }
      $('.scale').onclick=()=>scale('zoom');
      $('button.fit').onclick=()=>scale('fit');
      $('.download').onclick=()=>{
        const svg=$('svg').cloneNode(true);
        svg.querySelectorAll('[data-t]').forEach(el=>{
          for(const k of ['tabindex','aria-label','role','aria-pressed'])el.removeAttribute(k)
        });
        svg.querySelectorAll('.lit').forEach(el=>el.classList.remove('lit'));
        const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml;charset=utf-8'}));
        const a=document.createElement('a');a.download='FullHeat-04-ER.svg';a.href=url;a.click();
        setTimeout(()=>URL.revokeObjectURL(url),2000)
      }
    }
  }
  customElements.define('fullheat-erd',FullHeatER)
})();

;(()=>{
  // Странице и встроенному практикуму достаточно одного запроса на двоих.
  const lesson=document.getElementById('l4-er'), block=lesson||document.getElementById('lab-er');
  if(!block)return;
  const slot=block.querySelector('[data-er-slot]');
  let enabled=false;
  function apply(){
    const visible=enabled && (lesson || !document.querySelector('[data-step="api"][aria-pressed=true],[data-step="live"][aria-pressed=true]'));
    block.hidden=!visible;
    for(const node of document.querySelectorAll('[data-er-link]'))node.hidden=!visible;
    if(!visible){block.open=false;slot.replaceChildren();return}
    if(!slot.firstElementChild)slot.append(document.createElement('fullheat-erd'));
  }
  window.syncHeatReference=apply;
  function received(value){
    const changed=enabled!==value;
    enabled=value;apply();
    if(changed && !block.hidden && location.hash===(lesson?'#lessons/4/er':'#er')){
      block.open=true;block.scrollIntoView({block:'start'})
    }
  }
  if(!lesson && window.parent!==window){
    try{
      if(window.frameElement?.id==='fh-frame' && window.parent.watchHeatReference){
        const off=window.parent.watchHeatReference(received);
        window.addEventListener('pagehide',event=>{if(!event.persisted)off()});
        return
      }
    }catch{} // У файлов на диске нет общего источника.
  }
  const listeners=new Set([received]);
  if(lesson)window.watchHeatReference=fn=>{
    listeners.add(fn);fn(enabled);return ()=>listeners.delete(fn)
  };
  function update(value){if(value!==enabled)for(const fn of listeners)fn(value)}
  const url='https://raw.githubusercontent.com/Vonagu3/makerspace-2107/lesson-controls/fullheat-04/';
  let request=null;
  const active=()=>!document.hidden && navigator.onLine!==false && !block.parentElement.closest('[hidden]');
  async function refresh(){
    if(!active()){
      if(!navigator.onLine||block.parentElement.closest('[hidden]')){request?.abort();update(false)}
      return
    }
    if(request)return;
    const controller=request=new AbortController();
    const timeout=setTimeout(()=>controller.abort(),4500);
    try{
      // Статический адрес кэшируется пять минут. Повторяем путь через десять.
      const slot=Math.floor(Date.now()/5000)%120;
      const res=await fetch(url+slot+'.json',{
        signal:controller.signal,cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'
      });
      const state=res.ok?await res.json():null;
      update(!controller.signal.aborted && state?.visible===true)
    }catch{update(false)}
    finally{clearTimeout(timeout);request=null}
  }
  for(const name of ['online','offline','pageshow','hashchange'])window.addEventListener(name,refresh);
  document.addEventListener('visibilitychange',refresh);
  setInterval(refresh,5000);
  refresh();
})();
