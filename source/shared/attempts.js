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

// Вид карточки и копируемый фрагмент зависят от одной и той же пары настроек.
(() => {
  const lab = document.getElementById('l3-lab');
  if (!lab) return;
  const cases = JSON.parse(lab.querySelector('#ms-examples').textContent);
  const preview = lab.querySelector('.ms-output');
  const code = lab.querySelector('#ms3-example');
  function updateExample() {
    const example = cases[lab.querySelector('[name="ms-pair"]:checked').value];
    const column = lab.querySelector('#ms-column').checked;
    const padded = lab.querySelector('#ms-pad').checked;
    const edge = column ? 'top' : 'start';
    const pad = padded ? ', Modifier.padding(' + edge + ' = 8.dp)' : '';
    code.textContent = [
      (column ? 'Column' : 'Row') + ' {',
      '    Text(' + example.fields[0] + ')',
      '    Text(' + example.fields[1] + pad + ')',
      '}'
    ].join('\n');
    lab.querySelector('#ms-param').textContent = 'Параметр · ' + example.param;
    lab.querySelector('#ms-note').textContent = example.note;
    preview.dataset.flow = column ? 'column' : 'row';
    preview.dataset.pad = String(padded);
    example.values.forEach((value,i)=>{preview.children[i].textContent=value;});
  }
  lab.addEventListener('change', updateExample);
  updateExample();
})();
