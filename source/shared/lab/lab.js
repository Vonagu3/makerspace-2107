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
      script.src = 'sqlite.js?v=BUILD_HASH';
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
