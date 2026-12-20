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
