#!/usr/bin/env python3
"""Сборка статических порталов без внешних зависимостей."""
from html import escape as e
from hashlib import sha256
from pathlib import Path
import shutil
import json
from pprint import pformat
from curriculum import CASES, PROJECTS, program, released

ROOT = Path(__file__).resolve().parent
PRINT_VIDEO='https://disk.yandex.ru/i/zz37a-uuW8sNZA'
VIDEO_TIMES='Запись без звука. Сравни три снимка из таблицы с видео. Примерные отметки времени — 05:38, 07:39 и 11:40.'
NAV = [('overview','Обзор'),('lessons','Занятия'),('project','О проекте'),('architecture','Данные и API'),('team','Команда и Git'),('research','Исследование')]
ICONS = [
 '<path d="M3 10 12 3l9 7v11h-7v-7h-4v7H3z"/>',
 '<rect x="4" y="4" width="16" height="17" rx="2"/><path d="M8 2v4m8-4v4M4 10h16m-12 5h3m2 0h3"/>',
 '<path d="m12 3 9 5-9 5-9-5zm-9 5v9l9 5 9-5V8M12 13v9"/>',
 '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
 '<circle cx="7" cy="5" r="3"/><circle cx="17" cy="7" r="3"/><circle cx="7" cy="19" r="3"/><path d="M7 8v8m10-6v2c0 4-10 0-10 4"/>',
 '<path d="M9 3h6m-5 0v7L4 20h16l-6-10V3M7 15h10"/>',
 '<circle cx="12" cy="8" r="4"/><path d="M4 22v-3a8 8 0 0 1 16 0v3M4 19h16"/>',
]

def ul(items):
    return '<ul>' + ''.join('<li>'+e(x)+'</li>' for x in items) + '</ul>'

def table(headers, rows):
    head=''.join('<th scope="col">'+e(x)+'</th>' for x in headers)
    body=''.join('<tr>'+''.join(f'<td data-label="{e(label)}">{e(x)}</td>' for label,x in zip(headers,row))+'</tr>' for row in rows)
    return f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def code(text, ident):
    return f'<div class="actions no-print"><button class="btn" data-copy="{ident}">Скопировать пример</button></div><pre><code id="{ident}">{e(text)}</code></pre>'

def checks(items, group, scope=None, later=()):
    # Старая отметка личного ответа не подтверждает сдачу командной схемы.
    def check_id(i):
        if scope: return f"{scope}-{i}"
        if group=="lesson2": return f"lesson2-pr-{i}"
        if group=="lesson3" and i<3: return f"lesson2-code-{i}"
        return "lesson1-team-schema" if group=="lesson1" and i==3 else f"{group}-{i}"
    def visibility(i):
        return ' data-stage-two hidden' if i in later else ''
    return '<div class="checks">'+''.join(f'<label class="check"{visibility(i)}><input type="checkbox" data-group="{group}" data-check="{check_id(i)}"><span>{e(t)}</span></label>' for i,t in enumerate(items))+'</div>'

LAB = ROOT/'shared'/'lab'
LAB_FILES = ('lab.css', 'lab.js', 'view.html', 'worker.js', 'seed.sql',
             'sql-wasm-inline.js', 'LICENSE-sql.js.txt')

def engine_script():
    # sql.js 1.17.0, сборка SQLite со встроенным WASM для GitHub Pages и предпросмотра с диска.
    schema, attempts = (LAB/'seed.sql').read_text().split('-- Строки requests передаёт тренажёр.')
    script = (LAB/'sql-wasm-inline.js').read_text()
    script += '\n;const schema = '+json.dumps(schema)+', attempts = '+json.dumps(attempts)+';\n'
    script += (LAB/'worker.js').read_text()
    return ('/* sql.js 1.17.0\n'+(LAB/'LICENSE-sql.js.txt').read_text()+'\n*/\n'
            'window.lessonWorkerSource = '+json.dumps(script,ensure_ascii=False)+';\n')

SIGNALS = ROOT/'shared'/'signals'
SIGNAL_FILES = ('view.html','after.html','signals.js','signals.css','seed.sql','worker.js')

def signal_samples():
    import sqlite3
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    try:
        db.executescript((SIGNALS/'seed.sql').read_text())
        result={}
        for row in db.execute("""SELECT a.id AS n, f.id, f.session_id, f.seconds, f.position
                              FROM alerts a JOIN frames f ON a.frame_id=f.id ORDER BY a.id"""):
            photos=[x[0] for x in db.execute('SELECT image_ref FROM frames WHERE session_id=? ORDER BY position',(row['session_id'],))]
            pos=row['position']
            result[str(row['n'])]={**dict(row),'photos':photos[pos-2:pos+1],'total':len(photos)}
        return result
    finally:
        db.close()

def signal_assets():
    return ['signals.pdf',*sorted({name for r in signal_samples().values() for name in r['photos']})]

def signal_blocks(p,item):
    samples=signal_samples()
    buttons=''.join(f'<button class="btn" type="button" aria-pressed="{str(n=="4").lower()}" data-signal="{n}">№ {n}</button>' for n in samples)
    photos=''.join(f'<figure><a target="_blank" rel="noopener" href="files/{name}"><img width="252" height="448" loading="lazy" src="files/{name}" alt="{alt}"></a><figcaption>{txt}</figcaption></figure>'
        for name,alt,txt in zip(samples['4']['photos'],('Кадр перед сигналом','Кадр сигнала','Кадр после сигнала'),('За 5 с','Сигнал','Через 5 с')))
    subs={'REPO':p['repository'],'SRC':p['repository']+'/blob/main/src/printwatch','BUTTONS':buttons,'PHOTOS':photos,
          'SQL':e(item['sample_sql']),'TITLE':e(item['draft_title']),'DRAFT':e(item['draft']),'HINT':e(item['draft_hint']),
          'LOOP':code(item['loop_example'],'sig-loop-example'),'SAVE':e(item['save_note']),
          'NOTE':e(item['search_note']),'TESTS':code(item['search_tests'],'search-tests'),'VERIFY':code(item['verify_sql'],'verify-label')}
    def fill(filename):
        text=(SIGNALS/filename).read_text()
        for k,v in subs.items(): text=text.replace('@'+k+'@',v)
        return text
    data=json.dumps(samples,ensure_ascii=False).replace('<','\\u003c')
    return f'<script type="application/json" id="sig-samples">{data}</script>'+fill('view.html'),fill('after.html')

def signal_engine():
    lib=(LAB/'sql-wasm-inline.js').read_text()
    script=lib+'\n;const seed='+json.dumps((SIGNALS/'seed.sql').read_text())+';\n'+(SIGNALS/'worker.js').read_text()
    return ('/* sql.js 1.17.0\n'+(LAB/'LICENSE-sql.js.txt').read_text()+'\n*/\n'
            'window.lessonWorkerSource = '+json.dumps(script,ensure_ascii=False)+';\n')


def frame_practice():
    cards=[]
    for name,sec in [('A01',175),('B10',475),('C10',640)]:
        cards.append(f'''<fieldset class="frame-card" data-frame="{name}">
          <legend>{name} <span>· ≈ {sec} с</span></legend>
          <div class="frame-inner"><a class="frame-photo" href="files/{name}.png" target="_blank" rel="noopener" aria-label="Открыть кадр {name} в новой вкладке">
            <img src="files/{name}.png" width="252" height="448" alt="Архивный кадр {name}" loading="lazy">
          </a>
          <div><label for="mark-{name}">Твоя метка</label>
          <select id="mark-{name}" required><option value="">Выбери метку</option>
            <option>Норма</option><option>Проблема</option><option>Не видно</option>
          </select>
          <label for="why-{name}">Что видно на фото?</label>
          <textarea id="why-{name}" rows="3" maxlength="240" required placeholder="Объясни свой выбор одним предложением"></textarea></div></div>
        </fieldset>''')
    return f'''<div id="frame-practice">
      <p class="frame-task"><strong>Твоя задача — оценить три кадра печати и предсказать два перехода.</strong>
      Всё заполни на этой странице и отправь один ответ в чат занятия. Python здесь не нужен.</p>
      <h3>1. Плотно ли деталь прилегает к столу?</h3>
      <p>Посмотри, где деталь касается стола. Под каждым фото выбери метку и напиши, что заметил. Нажми на фото, чтобы открыть его крупнее.</p>
      <ul class="frame-key">
        <li><b>Норма</b> — основание видно, края прилегают к столу.</li>
        <li><b>Проблема</b> — виден зазор или приподнятый край.</li>
        <li><b>Не видно</b> — основание закрыто или размыто, оценить его нельзя.</li>
      </ul>
      <p class="small muted">Пример объяснения для метки «Не видно» — «Печатающая головка закрывает нижний край детали».</p>
      <div class="frame-photos">{''.join(cards)}</div>
      <h3>2. Какой кадр покажет приложение?</h3>
      <p>В коде A01 буква A обозначает сеанс, а 01 — номер кадра. В каждом сеансе 10 кадров. Стрелки двигают на один кадр и останавливаются на границе сеанса. Что увидишь после одного нажатия?</p>
      <div class="frame-edges">
        <label for="frame-back">На первом кадре A01 нажали «Назад»
          <select id="frame-back" required><option value="">Какой кадр?</option><option>A00</option><option>A01</option><option>A02</option></select>
        </label>
        <label for="frame-next">На последнем кадре B10 нажали «Вперёд»
          <select id="frame-next" required><option value="">Какой кадр?</option><option>B09</option><option>B10</option><option>B11</option></select>
        </label>
      </div>
      <h3>3. Отправь ответ руководителю</h3>
      <p id="frame-progress" role="status"></p>
      <div id="frame-ready" hidden>
        <label for="frame-answer">Твоё сообщение для чата</label>
        <textarea id="frame-answer" rows="6" readonly></textarea>
      </div>
      <div class="actions no-print">
        <button class="btn primary" type="button" data-copy="frame-answer" disabled>Скопировать ответ для чата</button>
      </div>
      <p class="small muted" id="frame-save">Скопируй готовое сообщение и вставь его в чат занятия. Сайт сам ничего не отправляет.</p>
      <p><strong>Дальше — работа в Python.</strong> Открой свою задачу в разделе «Вклад каждого». Черновик ниже понадобится после изменения кода.</p>
    </div>'''

def coding_lab(key,p,item):
    repo=p["repository"]
    query=code(item['sample_sql'],'sql-2')
    if key=='makerspace':
        rows=json.dumps(item['sample_rows'],ensure_ascii=False).replace('<','\\u003c')
        lab=f'<script type="application/json" id="lab-data">{rows}</script>'+(LAB/'view.html').read_text()
        detail=f'''<p>Открой в приложении «Очередь» → «Все» и выбери № 27 «Башенка». Это номер заявки на печать. Оставь окно открытым.</p>
        <h3>1. Получи ответ в Postman</h3>
        <p>Импортируй <a href="{repo}/raw/refs/heads/main/lesson/Makerspace.postman_collection.json">коллекцию для Postman ↓</a> из папки <code>lesson</code>. Выбери «Две башенки» и нажми <strong>Send</strong>. Найди в JSON объект с <code>"id": 27</code>.</p>
        <h3>2. Найди ту же строку через SQL</h3>
        <p>В приложении выбери <strong>SQL-песочница → Заявка № 27 → Выполнить</strong>. Запрос уже в редакторе. Можно вставить свой запрос и выполнить его отдельно.</p>
        {query}
        <p>Имена столбцов совпадают с ключами в JSON. В исходной базе в столбце <code>quantity</code> стоит <strong>2</strong>, в Postman видно <code>"quantity": 2</code>, а внизу карточки заявки — «2 шт.». Сверь также <code>part_name</code> и <code>status</code>.</p>
        <h3>3. Проверь, что данные общие</h3>
        <ol>
        <li>В песочнице нажми <strong>Поставить 5 → Выполнить</strong>. Посмотри, какую заявку выбирает <code>WHERE id = 27</code> в запросе <code>UPDATE</code>.</li>
        <li>Снова нажми <strong>Send</strong> в Postman. Проверь <code>"quantity": 5</code>. Вернись в «Очередь» и найди «5 шт.» в карточке № 27. Кнопка «Обновить» загрузит данные ещё раз.</li>
        <li>В песочнице нажми <strong>Вернуть 2 → Выполнить</strong> и повтори Send. Затем открой «Запуски № 27» и нажми «Выполнить». Чем отличаются результаты двух запусков?</li>
        </ol>
        <p>Эти шаги относятся к приложению на компьютере. Можно также <a href="#lessons/2/lab">открыть тренажёр в браузере</a>. У него отдельная учебная база, изменения из неё в Postman не попадают.</p>'''
    else:
        lab=frame_practice()
        detail='<p>В приложении на Python выбери B10 из списка, нажми «Не видно» и открой кадр снова. Проверь, сохранилась ли метка. Путь к файлу SQLite есть в окне. Три сеанса A, B и C взяты из одной записи FullHeat. Пять сигналов заданы вручную.</p><p>Если приложение ещё не запустилось, <a href="#lessons/2/lab">перейди к практике в браузере</a>. Ответы на странице хранятся отдельно от базы приложения.</p>'+query
    return f'''
    <article class="card section" id="l2-data"><h2>Где в базе лежат данные</h2>{detail}
    <a href="{repo}/blob/main/lesson/queries.sql">Все запросы SQL ↗</a></article>
    <article class="card section" id="l2-lab"><h2>Практика в браузере</h2>{lab}</article>
'''

def function_intro(key,p):
    extra=('В задаче MS-01 функция partLabel получает заявку целиком. Какие два поля нужны, чтобы получить «Башенка · 2 шт.»?' if key=='makerspace' else
           'В вызове frame_name("B", 3) два аргумента. Что изменится в строке, если вместо 3 передать 4? В задании VC-01 данные кадра придут в словаре.')
    return f'''<article class="card section" id="l2-function"><h2>Первая функция · {e(p['language'])}</h2>
      <p>{e(p['example_note'])}</p>{code(p['example'],'example-2')}
      <p>{e(extra)}</p></article>'''

def practical_blocks(key,p,item):
    return coding_lab(key,p,item)+f'''<article class="card section" id="l2-draft">
        <h2>{e(item['draft_title'])}</h2><p>{e(item['draft_hint'])}</p>
        <div class="field"><label for="draft-2">Черновик для чата</label>
        <textarea id="draft-2" rows="8" data-draft="lesson2-code">{e(item['draft'])}</textarea></div>
        <div class="actions no-print"><button class="btn primary" data-copy="draft-2">Скопировать ответ</button></div>
        <p class="small muted" id="draft-status" role="status">Черновик остаётся в этом браузере. Вставь ответ в чат и отправь его сам.</p>
        <a href="{p['repository']}#readme" target="_blank" rel="noopener">Как запустить приложение ↗</a></article>'''

def homework_steps(p):
    return ['## ДЗ 02 · Одна задача — одна ветка — один Pull Request',
            f"[Пошаговая памятка для каждой задачи]({p['url']}#lessons/2/pr)",
            '1. Договоритесь, кто отвечает за каждую из трёх задач. Открой папку приложения в VS Code. В терминале по одной команде проверь `git remote get-url origin`, `git status`, `git fetch origin`, `git log --oneline origin/main..main`.',
            '2. Для новой задачи при чистой копии и пустом списке локальных коммитов выполни `git switch main`, затем `git pull --ff-only`. Создай свою ветку командой из карточки ниже.',
            'Если ты уже сделал один коммит в main и получил отказ GitHub, проверь `git show -1 --stat`. При чистой рабочей копии создай ветку прямо на своём коммите. Пропусти pull и повторный коммит. После отправки сохрани копию локальной main по подсказке в шаге 4 на сайте.',
            '3. Измени только свой файл, проверь все критерии в приложении и запиши минимум два результата. Сверь `git diff`, добавь файл командой из карточки, проверь `git diff --cached`, сделай коммит.',
            '4. Проверь `git status` и `git diff --name-only origin/main...HEAD`. Отправь свою ветку. Открой Pull requests → New pull request. Выбери base main и compare со своей веткой. Сверь файл. Заполни Closes, описание, команды и две проверки. Нажми Create pull request и отправь ссылку руководителю.',
            '5. Проверь сборки на Linux, Windows и macOS. Исправь замечания в той же ветке, повтори проверки, добавь файл, сделай новый коммит и выполни `git push`. Ответь в PR. После изменений кода нужно новое одобрение @Vonagu3. Объединение выполняет руководитель. После Merged обнови чистую main и проверь общую версию.',
            '## На занятии 03 · работа с базой, практика в браузере и общий разбор PR',
            'Эта часть не входит в домашнее задание. [Открыть практику]('+p['url']+'#lessons/2/lab).']

def primer_inline(text):
    """Текст учебного примера с короткими вставками кода в обратных кавычках."""
    parts=text.split(chr(96))
    if len(parts)%2==0:
        raise ValueError(text)
    return ''.join(f'<code>{e(t)}</code>' if i%2 else e(t) for i,t in enumerate(parts))

def primer_section(p):
    tabs=[]
    panels=[]
    for index,t in enumerate(p['tasks']):
        n=t['number']
        info=p['primers'][n]
        tabs.append(f'<a class="btn" data-learn-tab="{n}" href="#lessons/2/learn-{n}">№ {n} · {e(info["topic"])}</a>')
        steps=''.join(f'<li>{primer_inline(step)}</li>' for step in info['steps'])
        trace=''
        if info.get('trace'):
            cells=''.join(f'<li><code>{e(expr)}</code><span>{e(label)}</span></li>' for expr,label in info['trace'])
            trace=f'<ol class="learn-trace">{cells}</ol>'
        quiz=''
        for i,(expression,answer,reason,errors) in enumerate(info['questions'],1):
            choices=[(value,hint,False) for value,hint in errors]
            choices.insert((index+i)%3,(answer,reason,True))
            options=''.join(f'<button type="button" class="btn" aria-pressed="false" data-answer="{int(correct)}" data-note="{e(note)}">{e(value)}</button>' for value,note,correct in choices)
            quiz+=f'''<div class="learn-question" role="group" aria-labelledby="predict-{n}-{i}">
            <p id="predict-{n}-{i}"><strong>{i}.</strong> <code>{e(expression)}</code></p>
            <div class="actions">{options}</div>
            <p class="learn-hint" role="status" aria-live="polite"></p></div>'''
        hidden=' hidden' if index else ''
        panels.append(f'''<section data-learn-panel="{n}"{hidden} aria-labelledby="learn-title-{n}">
          <h3 id="learn-title-{n}">{e(info['title'])}</h3>
          <p>{primer_inline(info['lead'])}</p>
          <pre tabindex="0" aria-label="Пример к задаче № {n}"><code>{e(info['example'])}</code></pre>
          <p class="small muted" data-scroll-tip hidden>Проведи по примеру влево, чтобы увидеть конец длинных строк.</p>
          <ol class="learn-steps">{steps}</ol>{trace}
          <details><summary>Частая ошибка</summary><p>{primer_inline(info['pitfall'])}</p></details>
          <div class="learn-quiz no-print">
            <h4>Что вернёт функция?</h4><p>Выбери результат каждого вызова. Если ошибёшься, прочитай подсказку и попробуй ещё раз.</p>
            {quiz}
            <div class="learn-score"><span data-learn-progress>Верно 0 из {len(info['questions'])}</span>
            <button type="button" class="btn" data-learn-reset>Попробовать заново</button></div>
          </div>
          <div class="learn-apply"><h4>Твоя задача · {e(t['issue'])} · {e(t['file'])}</h4>
          <p>{primer_inline(info['bridge'])}</p>
          <div class="actions"><a class="btn" href="{p['repository']}/issues/{n}" target="_blank" rel="noopener">Условия № {n} ↗</a>
          <a class="btn primary" href="#lessons/2/pr-{n}">К ветке и PR для № {n} →</a></div></div>
        </section>''')
    return f'''<article class="card section learn" id="l2-learn">
      <h2>Перед ДЗ · {e(p['language'])} на примере плеера</h2>
      <p>Выбери номер своей задачи. Прочитай пример и предскажи результат. Всё работает здесь в браузере. Код плеера в проект переносить не нужно.</p>
      <nav class="actions learn-tabs" aria-label="Разборы по задачам">{''.join(tabs)}</nav>
      {''.join(panels)}</article>'''

def primer_markdown(p,t):
    n=t['number']
    info=p['primers'][n]
    lang='kotlin' if p['language']=='Kotlin' else 'python'
    lines=[f"#### [{info['topic']} · разбор и самопроверка]({p['url']}#lessons/2/learn-{n})",
           info['lead'],f"```{lang}\n{info['example']}\n```",
           '\n'.join(f'{i}. {step}' for i,step in enumerate(info['steps'],1))]
    if info.get('trace'):
        lines.append(' → '.join(f'`{expression}` ({result})' for expression,result in info['trace']))
    lines.extend(['**Частая ошибка.** '+info['pitfall'],
                  'Что вернёт функция?\n\n'+'\n'.join(f'- `{q[0]}`' for q in info['questions']),
                  '**Как применить в своей задаче.** '+info['bridge']])
    return lines


def pr_guide(key,p):
    repo=p['repository']
    tasks=p['tasks']
    def cmd(ident, command):
        assert '\n' not in command
        return (f'<div class="launch-command"><code id="pr-{ident}">{e(command)}</code>'
                f'<button type="button" class="btn no-print" data-copy="pr-{ident}" aria-label="Скопировать команду {e(command)}">Скопировать</button></div>')
    tabs=''
    overview=''
    paths={'branch':'','add':'','commit':'','push':'','description':'','redo':''}
    for t in tasks:
        num=t['number']
        branch=f'feature/{num}-first'
        file=t['path']
        title=t['issue']+' · '+t['title']
        hide='' if num==11 else ' hidden'
        tabs+=f'<button type="button" class="btn" data-pick-task="{num}" aria-pressed="{str(num==11).lower()}">№ {num} · {t["file"]}</button>'
        def part(text):
            return f'<div data-pr-for="{num}"{hide}>{text}</div>'
        overview+=part(f'''<p><b>{e(title)}</b> · <a href="{repo}/issues/{num}" target="_blank" rel="noopener">Условия № {num} ↗</a></p>
          <p>Ветка <code>{branch}</code> · Файл <a href="{repo}/blob/main/{file}" target="_blank" rel="noopener"><code>{file}</code></a></p>
          <p><a href="#lessons/2/learn-{num}">Перед кодом · {e(p['primers'][num]['topic'])} и самопроверка →</a></p>
          <details><summary>Что проверить в приложении</summary><div>{ul(t['accept'])}</div></details>''')
        for label,line in [('branch',f'git switch -c {branch}'),('add','git add -- '+file),
                           ('commit',f'git commit -m "{title}"'),('push',f'git push -u origin {branch}'),
                           ('redo','git add -- '+file)]:
            paths[label]+=part(cmd(f'{label}-{num}',line))
        paths['description']+=part(f'''<div class="launch-note">
          <p>Заголовок <b>{e(title)}</b></p>
          <p>В описании под «Связанная задача» замени строку <code>Closes #</code> на <code>Closes #{num}</code>. Номер PR GitHub назначит сам.</p>
          <a class="btn primary" href="{repo}/compare/main...{branch}?expand=1" target="_blank" rel="noopener">Сравнить {branch} с main ↗</a></div>''')
    note=('Решение MS-01 из занятия тоже сдаёт ученик. Если коммит остался только у руководителя, выбери «Новая задача» и напиши функцию у себя. Если он есть у тебя в main, выбери второй путь.' if key=='makerspace' else
          'На уроке отказ показали на файле Kotlin из другой команды. Для своей функции Python начни с «Новой задачи», если у тебя нет собственного коммита.')
    return f'''<article class="card section launch pr-guide" id="l2-pr">
      <h2>Как сдать ДЗ через Pull Request</h2>
      <p><b>Почему GitHub отклонил push?</b> Команда <code>git commit</code> сохранила версию на компьютере. Команда <code>git push</code> попыталась обновить общую <code>main</code>. Она защищена. Твой локальный коммит остался на месте.</p>
      <p>Отправь свою ветку. <b>Pull Request (PR)</b> — просьба проверить изменения в ней и добавить их в <code>main</code>. Объединение называется <b>merge</b>.</p>
      <div class="launch-pickers"><div role="group" aria-label="Номер задачи"><strong>Выбери свою задачу в GitHub</strong><div class="actions">{tabs}</div></div></div>
      <div aria-live="polite">{overview}</div>
      <section><h3>1. Проверь папку и состояние Git</h3>
      <p>В Visual Studio Code выбери «Файл → Открыть папку» и открой <code>{repo.rsplit('/',1)[1]}</code>. В меню «Терминал» открой новый терминал. Вводи по одной команде. Если что-то пошло не так, остановись на этом шаге.</p>
      <p>Если проекта ещё нет, начни с <a href="#lessons/2/launch">клонирования и запуска</a>. Для отправки нужен клон Git и принятый доступ к проекту. Из распакованного ZIP отправить ветку нельзя.</p>
      {cmd('remote','git remote get-url origin')}
      <p>Сверь адрес с <a href="{repo}" target="_blank" rel="noopener">репозиторием приложения</a>. В нём должно быть <code>{repo.split('github.com/')[1]}</code>.</p>
      {cmd('status','git status')}{cmd('fetch','git fetch origin')}
      <p><code>git fetch</code> обновляет сведения о GitHub. <code>working tree clean</code> означает, что в файлах нет незаписанных в коммит правок. При этом у тебя могут быть локальные коммиты.</p>
      {cmd('ahead','git log --oneline origin/main..main')}
      <p>Пустой вывод — в локальной <code>main</code> нет дополнительных коммитов. Видишь строку со своим коммитом из урока? Сначала сохрани его в ветке по второму пути. Если коммитов несколько или они чужие, покажи вывод руководителю.</p>
      <p class="launch-note">{note}</p>
      <details><summary>Файл уже изменён или своя ветка уже создана</summary><div>
      <p>Если в <code>main</code> только твоя незакоммиченная правка и нет лишних коммитов, сразу создай ветку командой из шага 2. Пропусти переключение на main и pull. В шаге 3 проверь файл и сделай коммит.</p>
      <p>Если ты уже в своей ветке, повторно создавать её не нужно. Убедись, что работаешь над той же задачей. Продолжи с шага 3 или, если коммит готов, с шага 4. При другом имени ветки подставь его в push и выбери его в compare вручную.</p></div></details>
      </section>
      <section><h3>2. Создай ветку для задачи</h3>
      <div class="launch-pickers"><div role="group" aria-label="Состояние работы"><div class="actions"><button type="button" class="btn" data-pick-start="new" aria-pressed="true">Новая задача</button><button type="button" class="btn" data-pick-start="saved" aria-pressed="false">Коммит уже в main</button></div></div></div>
      <div data-pr-start="new">
      <p>Продолжай при чистой рабочей копии и пустом выводе последней команды. Если берёшь вторую задачу, для неё тоже начни от обновлённой <code>main</code>.</p>
      {cmd('fetch-main','git fetch origin')}{cmd('log-main','git log --oneline origin/main..main')}
      <p>Если список коммитов не пуст, не переключай ветку и не делай pull. Открой <a href="#lessons/2/pr">памятку</a>. При пустом списке и чистой рабочей копии продолжай.</p>
      {cmd('main','git switch main')}{cmd('pull','git pull --ff-only')}
      <p>После успешного обновления создай свою ветку.</p></div>
      <div data-pr-start="saved" hidden>
      <p><b>Не делай pull или повторный commit.</b> Проверь, что <code>git status</code> показывает <code>On branch main</code> и <code>working tree clean</code>. Сверь автора, сообщение и файл единственного локального коммита.</p>
      {cmd('show','git show -1 --stat')}
      <p>Если это твой коммит по выбранной задаче, создай ветку прямо здесь. Она будет указывать на этот же коммит.</p></div>
      {paths['branch']}{cmd('current','git branch --show-current')}
      <p>Должно появиться имя выбранной ветки <code>feature/…</code>. Если Git сообщает <code>already exists</code>, проверь, чья это ветка. Не удаляй её и не продолжай в main.</p>
      </section>
      <section><h3>3. Проверь решение<span data-pr-start="new"> и сделай коммит</span></h3>
      <p data-pr-start="new">Открой свой файл в VS Code через Ctrl+P или ⌘P по имени из задания. Измени функцию, сохрани файл. Устанавливать другую среду разработки для редактирования не нужно.</p>
      <p>Закрой окно приложения. Выполни <a href="#lessons/2/launch">проверку и запуск</a> в папке проекта без переключения ветки. Проверь все критерии из задачи. Запиши хотя бы два примера в формате «вход → ожидал → получил». Одна команда <code>--check</code> не проверяет поведение функции на экране.</p>
      <div data-pr-start="new">{cmd('diff','git diff')}
      <p>Убедись, что меняется только твой файл. Если Git открыл просмотр, нажми <code>q</code> для выхода. Добавь файл и проверь, что войдёт в коммит.</p>
      {paths['add']}{cmd('staged','git diff --cached')}
      <p>Если в списке только нужная правка, сохрани версию.</p>{paths['commit']}
      <details><summary>Git пишет Author identity unknown</summary><div>
      <p>Остановись до отправки. В <a href="https://github.com/settings/emails" target="_blank" rel="noopener">GitHub → Settings → Emails</a> найди свой адрес с окончанием <code>@users.noreply.github.com</code>. Для публичного проекта используй его и свой логин.</p>
      <p>Замени слова в кавычках на свои данные. Выполни по очереди <code>git config --local user.name "ЛОГИН"</code> и <code>git config --local user.email "АДРЕС NOREPLY"</code>. Затем повтори только неудавшуюся команду commit. Пароль не нужен.</p></div></details></div>
      <p data-pr-start="saved" hidden>Если решение уже в коммите и проверки прошли, переходи к отправке. Если понадобились исправления, сохрани их в этой же ветке по инструкции в шаге 6.</p></section>
      <section><h3>4. Отправь свою ветку</h3>
      {cmd('verify','git status')}{cmd('files','git diff --name-only origin/main...HEAD')}
      <p>Проверь имя ветки <code>feature/…</code>, чистую рабочую копию и один нужный файл. Если имя отличается от команды ниже, остановись и сверь выбранную задачу.</p>
      {paths['push']}
      <p>Дождись успешной отправки. Если Git открыл браузер для входа, войди под своим аккаунтом GitHub. Проверь ветку на GitHub перед созданием PR.</p>
      <details><summary>Ошибка 403, permission denied или rejected</summary><div>
      <p>Проверь аккаунт, приглашение, адрес origin и название ветки. Если в GitHub уже есть чужая ветка с этим именем, договорись с командой. Сохрани текст ошибки для руководителя. Не используй принудительную отправку, не удаляй папку проекта.</p></div></details>
      <details data-pr-start="saved" hidden><summary>Как вернуть локальную main к общей версии после отправки</summary><div>
      <p>Создание ветки сохранило коммит также в локальной main. Выполни этот шаг вместе с руководителем сразу после первой отправки, до следующих правок. Сначала убедись, что на GitHub в твоей ветке виден нужный коммит, рабочая копия чистая и ты в <code>feature/…</code>. Обнови сведения и сравни номера коммитов.</p>
      {cmd('refresh','git fetch origin')}{cmd('ids','git rev-parse main HEAD')}
      <p>Только если видишь две одинаковые строки, переименуй локальную main в резервную ветку. Если имя занято, остановись. После успешного переименования создай локальную main от общей версии.</p>
      {cmd('backup','git branch -m main backup/lesson02-main')}{cmd('recreate','git branch --track main origin/main')}
      <p>Ты остаёшься в своей ветке. Обе копии коммита сохранены. Если команда завершилась ошибкой, дальше не иди.</p></div></details>
      </section>
      <section><h3>5. Открой Pull Request на GitHub</h3>
      <p>Сначала проверь <a href="{repo}/pulls" target="_blank" rel="noopener">открытые PR</a>. Если PR твоей ветки уже есть, перейди к шагу 6. Иначе нажми кнопку ниже или выбери <b>Pull requests → New pull request</b>.</p>
      {paths['description']}
      <ol><li><b>base</b> — <code>main</code>, <b>compare</b> — твоя ветка. Внизу сравнения должен быть один твой файл. Нажми <b>Create pull request</b>.</li>
      <li>Заполни шаблон. В «Что изменилось» объясни правку своими словами. В «Как проверено» укажи команды, два примера и реальные результаты. Для интерфейса приложи снимок без личных данных. Отметь выполненные пункты.</li>
      <li>Нажми <b>Create pull request</b> для отправки на проверку. У черновика нажми <b>Ready for review</b>. В <b>Files changed</b> проверь файл ещё раз. Пришли руководителю ссылку вида <code>…/pull/…</code>.</li></ol>
      <p>Строка <code>Closes #…</code> связывает PR с задачей. Она закроется после объединения с main. Не закрывай её при отправке.</p></section>
      <section><h3>6. Ответь на замечания и получи Approve</h3>
      <p>Открой <b>Checks</b>. Нужны успешные проверки Linux, Windows и macOS, актуальная ветка, завершённые обсуждения и <strong>Approve руководителя @Vonagu3</strong>. Отзыв одноклассника полезен, но обязательное одобрение даёт руководитель.</p>
      <details><summary>Попросили исправить код или упала проверка</summary><div>
      <p>Прочитай сообщение об ошибке или комментарий. В своей ветке исправь файл, сохрани и повтори проверки. Убедись, что ветка и файл верные.</p>
      {cmd('again','git status')}{paths['redo']}{cmd('review','git diff --cached')}{cmd('fix','git commit -m "Исправить замечания по проверке функции"')}
      <p>Если уже выполнил отправку с <code>-u</code>, используй команду ниже. При первой отправке вернись к шагу 4.</p>
      {cmd('resend','git push')}
      <p>PR обновится автоматически. Ответь под замечанием, что изменил, и запроси повторную проверку в <b>Reviewers</b>. После изменений кода прежнее одобрение сбрасывается.</p></div></details>
      <p>Если GitHub показывает <b>Update branch</b>, согласуй обновление с руководителем, затем дождись проверок. При конфликте покажи его руководителю. Объединение выполняет руководитель. До его ответа достаточно прислать ссылку на готовый PR.</p>
      <details><summary>После статуса Merged</summary><div><p>Проверь, что рабочая копия чистая. Если коммит был в main, сначала восстанови её по подсказке в шаге 4. Перейди в main, проверь отсутствие лишних локальных коммитов и получи общую версию.</p>
      {cmd('finish-status','git status')}{cmd('finish-fetch','git fetch origin')}{cmd('finish-log','git log --oneline origin/main..main')}
      <p>Только при пустом списке коммитов и чистой рабочей копии продолжай.</p>
      {cmd('finish-main','git switch main')}{cmd('finish-pull','git pull --ff-only')}
      <p>Открой приложение, проверь свою функцию и убедись, что связанная задача закрыта.</p></div></details>
      <p class="small"><a href="https://docs.github.com/ru/pull-requests/how-tos/create-pull-requests/creating-a-pull-request" target="_blank" rel="noopener">Справка GitHub ↗</a> · <a href="#lessons/2/tasks">Вернуться к заданиям</a></p></section>
    </article>'''


def launch_config(key,p):
    ms=key=='makerspace'
    name=p['repository'].rsplit('/',1)[1]
    marker='gradlew.bat' if ms else 'run.py'
    unix_marker='gradlew' if ms else 'run.py'
    return dict(name=name, marker=marker, unix_marker=unix_marker,
                package='Microsoft.OpenJDK.17' if ms else 'Python.Python.3.12',
                runtime='JDK 17' if ms else 'Python 3.12 с Tkinter',
                success='BUILD SUCCESSFUL' if ms else 'OK · Python 3.12 · Tk · SQLite · 30 PNG',
                win_check=fr'Test-Path -LiteralPath .\run.bat, .\{marker} -PathType Leaf',
                unix_check='ls ./run.sh ./'+unix_marker)

def launch_guide(key,p,item):
    cfg=launch_config(key,p)
    name=cfg['name']
    def cmd(ident,text):
        if '\n' in text: raise ValueError('Копируем команды по одной')
        return (f'<div class="launch-command"><code id="cmd-{ident}">{e(text)}</code>'
                f'<button type="button" class="btn no-print" data-copy="cmd-{ident}" aria-label="Скопировать команду {e(text)}">Скопировать</button></div>')
    def os_block(win,unix):
        return f'<div data-launch-os="win">{win}</div><div data-launch-os="unix" hidden>{unix}</div>'
    def help_box(title,body):
        return f'<details><summary>{title}</summary><div>{body}</div></details>'
    def picker(group,label,choices):
        options=''.join(f'<button type="button" class="btn" data-pick-{group}="{v}" aria-pressed="{str(i==0).lower()}">{title}</button>' for i,(v,title) in enumerate(choices))
        return f'<div role="group" aria-label="{label}"><strong>{label}</strong><div class="actions">{options}</div></div>'

    win=r'.\run.bat'
    unix='./run.sh'
    git_win=help_box('Git не найден в PowerShell',f'''
      <p>Установи <a href="https://git-scm.com/install/windows" target="_blank" rel="noopener">Git для Windows</a> или выполни команду ниже. Перезапусти PowerShell и повтори проверку.</p>
      {cmd('git-install','winget install --id Git.Git --exact --source winget')}''')
    git_unix=help_box('Git не найден в терминале','<p>Установи Git для <a href="https://git-scm.com/install/mac">macOS</a> или <a href="https://git-scm.com/install/linux">Linux</a>. Открой новый терминал и повтори проверку.</p>')
    install=cmd('runtime-install','winget install --id '+cfg['package']+' --exact --source winget')
    if key=='makerspace':
        jdk='https://learn.microsoft.com/java/openjdk/download#openjdk-17'
        java_check=cmd('java','java -version')+cmd('javac','javac -version')
        java_home=cmd('home-jdk',r'$env:JAVA_HOME = Read-Host "Вставь путь к папке JDK 17"')
        java_version=cmd('home-java-check',r'& "$env:JAVA_HOME\bin\java.exe" -version')
        javac_version=cmd('home-javac-check',r'& "$env:JAVA_HOME\bin\javac.exe" -version')
        win_help=help_box('Install JDK 17 или выбрана другая Java',fr'''
          <p>Если JDK 17 ещё нет, установи его командой ниже или скачай <a href="{jdk}" target="_blank" rel="noopener">OpenJDK 17 для Windows</a>. Выбери версию 17. Открой новое окно PowerShell.</p>
          {install}
          <p>Если JDK 17 уже есть, проверь путь, который скрипт использует в первую очередь.</p>
          {cmd('java-home','$env:JAVA_HOME')}
          <p>Пустая строка допустима, когда обе проверки выше показывают 17. Если путь неверен или у тебя несколько версий Java, найди папку JDK 17. Внутри должны быть <code>bin\java.exe</code> и <code>bin\javac.exe</code>. У Microsoft ищи её в <code>C:\Program Files\Microsoft</code>.</p>
          <p>Выполни команду, затем вставь в ответ путь к папке JDK без кавычек и без <code>\bin</code> в конце. Настройка действует только в этом окне.</p>
          {java_home}{java_version}{javac_version}
          <p>Если обе последние команды показывают 17, продолжай в этом же окне.</p>''')
        unix_help=help_box('Java или javac не показывают 17',f'''
          <p>Установи <a href="{jdk}">JDK 17</a> для своей системы. Если на Mac есть несколько версий, выбери 17 в текущем терминале.</p>
          {cmd('mac-java','export JAVA_HOME="$(/usr/libexec/java_home -v 17)"')}
          <p>В Linux задай JAVA_HOME для установленного JDK 17. При запуске Gradle впервые понадобится интернет.</p>''')
        runtime=f'<p>Проверь Java и компилятор. Обе версии должны начинаться с <strong>17</strong>.</p>{java_check}'+os_block(win_help,unix_help)
        extra='<p>При первом запуске Gradle загружает библиотеки из интернета. Дождись завершения сборки.</p>'
    else:
        py='https://www.python.org/downloads/release/python-31210/'
        win_help=help_box('No suitable Python runtime found, нет py или Tkinter',f'''
          <p>Посмотри, какие версии видит Windows. Для этого проекта нужна именно 3.12.</p>
          {cmd('py-list','py --list')}
          <p>Если команда <code>py</code> не работает, проверь <code>python</code>.</p>
          {cmd('python-version','python --version')}
          <p>Если видишь 3.12, проверь окно следующей командой. Закрой тестовое окно и в шаге 4 используй только «Запуск без py».</p>
          {cmd('python-tk','python -m tkinter')}
          <p>Если 3.12 нет, установи её через WinGet или скачай <a href="{py}" target="_blank" rel="noopener">установщик Python 3.12 для Windows</a>. Другие версии можно оставить.</p>
          {install}
          <p>Если не открывается тестовое окно, в установщике Python 3.12 выбери <b>Modify</b> и включи <b>tcl/tk and IDLE</b>. После установки заново открой PowerShell и повтори проверку.</p>''')
        unix_help=help_box('Нет python3.12 или не открывается окно',f'''
          <p>На Mac установи <a href="{py}">Python 3.12 для macOS</a>. В Linux установи Python 3.12 и пакет поддержки Tk для этой версии через менеджер пакетов своего дистрибутива. Затем повтори обе проверки.</p>''')
        runtime='<p>Нужен <strong>Python 3.12.x</strong>. Вторая команда откроет тестовое окно Tkinter. Закрой его, чтобы продолжить.</p>'+os_block(
            cmd('py','py -3.12 --version')+cmd('py-tk','py -3.12 -m tkinter')+win_help,
            cmd('py-unix','python3.12 --version')+cmd('py-tk-unix','python3.12 -m tkinter')+unix_help)
        extra=os_block(help_box('Запуск без py, если python показывает 3.12',f'''
          <p>Выполни проверку через Python напрямую.</p>{cmd('py-fallback-check','python run.py --check')}
          <p>Только после сообщения <code>OK</code> открой приложение.</p>{cmd('py-fallback-run','python run.py')}'''),'')
    existing_win=f'<p>В Проводнике открой папку <code>{name}</code> с файлами <code>run.bat</code> и <code>{cfg["marker"]}</code>. В адресной строке Проводника набери <code>powershell</code> и нажми Enter. Вводи следующие команды в открывшемся окне.</p>'
    if key=='makerspace':
        existing_win+='<p>Если ты вручную указал JAVA_HOME на шаге 1, останься в том же окне PowerShell. Набери <code>Set-Location</code>, пробел, перетащи папку проекта в окно и нажми Enter.</p>'
    existing_unix=f'<p>Открой терминал в папке <code>{name}</code>, где лежат <code>run.sh</code> и <code>{cfg["unix_marker"]}</code>. Можно набрать <code>cd</code>, пробел, перетащить папку в терминал и нажать Enter.</p>'
    folder_win=help_box('False или «Имя .\\run.bat не распознано»',existing_win+'<p>Если ты скачал ZIP, распакуй его и открой внутреннюю папку с файлами. У неё может быть окончание <code>-main</code>. Повтори проверку папки. Для обновлений через Git нужна копия, полученная через git clone.</p>')
    folder_unix=help_box('No such file or directory или Permission denied',existing_unix+'<p>Проверь, что ты клонировал репозиторий приложения. Если файл есть, но у него нет права на запуск, выполни в папке проекта следующую команду.</p>'+cmd('executable','chmod +x ./run.sh'+(' ./gradlew' if key=='makerspace' else '')))
    update=help_box('Как обновить уже клонированный проект',f'''
      <p>Для ZIP и при проверке своего решения в рабочей ветке пропусти обновление. Если сохранил коммит в main, сначала открой <a href="#lessons/2/pr">памятку по PR</a>. Для обновления проверь адрес и состояние проекта.</p>
      {cmd('remote','git remote get-url origin')}
      <p>В адресе должно быть <code>Vonagu3/{name}</code>.</p>
      {cmd('status','git status')}
      <p>Продолжай только при чистой рабочей копии (<code>working tree clean</code>). Если есть правки или конфликт, остановись и сохрани работу в своей ветке с руководителем. Для обновления основной версии перейди на main.</p>
      {cmd('fetch-main','git fetch origin')}{cmd('log-main','git log --oneline origin/main..main')}
      <p>Если список коммитов не пуст, не переключай ветку и не делай pull. Открой <a href="#lessons/2/pr">памятку</a>. При пустом списке и чистой рабочей копии продолжай.</p>
      {cmd('main','git switch main')}
      <p>После успешного перехода на main загрузи обновления. Если Git сообщает об ошибке, сохрани её текст для руководителя.</p>
      {cmd('pull','git pull --ff-only')}''')
    clone_help=help_box('Ошибка git clone · already exists или fatal',f'''<p><code>already exists</code> означает, что такая папка уже есть. Сохрани её и выбери «Проект уже есть» вверху.</p>
      <p>При <code>Repository not found</code> открой <a href="{p['repository']}" target="_blank" rel="noopener">репозиторий приложения</a> и сверь адрес. При <code>Could not resolve host</code> проверь интернет и доступ к GitHub. Если ошибка осталась, покажи её руководителю.</p>''')
    start_win=cmd('enter-win',fr'Set-Location -LiteralPath .\{name}')
    return fr'''<article class="card section launch" id="l2-launch"><h2>Клонирование и запуск</h2>
      <p>Выбери систему и укажи, есть ли уже папка проекта. Копируй <strong>по одной команде</strong>, нажимай Enter и жди результата. При ошибке сначала открой подсказку под командой.</p>
      <div class="launch-pickers">
        {picker('os','Где запускаешь?', [('win','Windows · PowerShell'),('unix','macOS или Linux')])}
        {picker('mode','Есть папка проекта?', [('new','Скачиваю впервые'),('existing','Проект уже есть')])}
      </div>
      <p class="launch-note">Если за пять минут запустить не получилось, сохрани текст ошибки и <a href="#lessons/2/lab">перейди к практике в браузере</a>.</p>
      <section><h3>1. Проверь Git и {cfg['runtime']}</h3>
      {os_block('<p>Открой <b>Windows PowerShell</b> через меню «Пуск». Вставляй команды в это окно.</p>','<p>Открой приложение «Терминал».</p>')}
      {cmd('git','git --version')}
      <p>Ожидается <code>git version …</code>.</p>{os_block(git_win,git_unix)}
      {runtime}</section>
      <section data-launch-mode="new"><h3>2. Скачай приложение один раз</h3>
      <p>Перейди в домашнюю папку. Там появится папка <code>{name}</code>. Если она уже есть, выбери «Проект уже есть» вверху.</p>
      {os_block(cmd('home-win','Set-Location -LiteralPath $HOME'),cmd('home-unix','cd ~'))}
      <p>Для клонирования нужен интернет. Приглашение для скачивания открытого проекта не требуется.</p>
      {cmd('clone',item['clone'])}
      <p><strong>Дождись завершения загрузки.</strong> При ошибке пропусти команду перехода и открой подсказку.</p>
      {clone_help}
      <p>После успешного клонирования войди в скачанную папку.</p>
      {os_block(start_win,cmd('enter-unix','cd '+name))}
      </section>
      <section data-launch-mode="existing" hidden><h3>2. Открой свой проект</h3>
      <p>Повторно скачивать проект не нужно.</p>{os_block(existing_win,existing_unix)}</section>
      <section><h3>3. Проверь, что ты в нужной папке</h3>
      {os_block(cmd('files-win',cfg['win_check'])+'<p>Должно появиться <strong>True</strong> два раза. Если хотя бы одна строка показывает <code>False</code>, проверь папку до запуска.</p>'+folder_win,
                cmd('files-unix',cfg['unix_check'])+'<p>Терминал должен показать оба файла без ошибок.</p>'+folder_unix)}
      <div data-launch-mode="existing" hidden>{update}</div></section>
      <section><h3>4. Проверь проект и открой окно</h3>
      {extra}<p>Сначала запусти проверку.</p>
      {os_block(cmd('check-win',win+' --check'),cmd('check-unix',unix+' --check'))}
      <p>Дождись сообщения <code>{cfg['success']}</code>. Только после этого запускай приложение.</p>
      {os_block(cmd('run-win',win),cmd('run-unix',unix))}
      <p>Вернись к <a href="#lessons/2/pr">памятке по PR</a> для работы в своей ветке. <a href="{p['repository']}#readme" target="_blank" rel="noopener">Инструкция в репозитории ↗</a></p></section>
    </article>'''

def launch_markdown(key,p,item):
    cfg=launch_config(key,p)
    name=cfg['name']
    ms=key=='makerspace'
    runtime=('Проверь ' + ('`java -version` и `javac -version`. Обе версии должны начинаться с 17. Если задан JAVA_HOME, он должен указывать на папку JDK 17.' if ms else
             '`py -3.12 --version` и `py -3.12 -m tkinter` в Windows. В macOS и Linux используй `python3.12 --version` и `python3.12 -m tkinter`. Закрой тестовое окно.'))
    return ['## Запуск',f"[Пошаговая инструкция и разбор ошибок]({p['url']}#lessons/2/launch)",
        f'Понадобятся Git и {cfg["runtime"]}. Выполняй команды по одной. При ошибке остановись и открой подсказку на сайте.',
        'Проверь Git командой `git --version`. '+runtime,
        f'В Windows при отсутствии Git установи его командой `winget install --id Git.Git --exact --source winget`. Если нет нужной версии среды, используй `winget install --id {cfg["package"]} --exact --source winget`. После установки открой PowerShell заново.',
        '### Скачиваю впервые', 'Открой терминал в папке для проектов. Выполни только один раз.',
        '```sh\n'+item['clone']+'\n```',
        f'Дождись завершения и выполни `cd {name}`. Если папка уже существует, перейди к следующему варианту.',
        '### Проект уже есть',f'Открой терминал в папке `{name}`. В Windows введи `powershell` в адресной строке Проводника и нажми Enter. Повторно клонировать не нужно.',
        'Для обновления копии Git проверь `git remote get-url origin` и `git status`. Если адрес верный, нет локальных коммитов в main, ты не проверяешь рабочую ветку и нет несохранённых изменений, выполни `git switch main`, затем `git pull --ff-only`. При ошибке или наличии правок сохрани свою работу в отдельной ветке с руководителем.',
        '### Проверка папки и запуск',f'Работай в одном окне. Дождись `{cfg["success"]}` после проверки, только затем вводи команду запуска.',
        '| Система | Папка | Проверка | Запуск |\n|---|---|---|---|\n'
        +f'| Windows · PowerShell | `{cfg["win_check"]}` → два True | `.\\run.bat --check` | `.\\run.bat` |\n'
        +f'| macOS / Linux | `{cfg["unix_check"]}` → оба файла | `./run.sh --check` | `./run.sh` |']

COMPOSE_STYLE='''
/* Карточка выбранной заявки. Учебный пример работает и без сети. */
#l3-lab .grid>*{min-width:0}
#l3-lab pre,#l3-lab pre code,[data-lesson="3"] .task-card pre code{white-space:pre-wrap;overflow-wrap:anywhere}
#l3-lab{scroll-margin-top:24px}
#l3-lab fieldset{margin:0;padding:0;border:0;min-width:0}
#l3-lab label{cursor:pointer}
#l3-lab input{accent-color:var(--accent);margin:0}
#l3-lab legend{padding:0 0 7px;font-size:.92rem;font-weight:600}
#l3-lab .ms-choices{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:18px 0}
.ms-choices label{display:flex;align-items:center;gap:12px;padding:12px 15px;border:1px solid var(--line);border-radius:10px}
.ms-choices label:has(input:checked){border-color:var(--accent);background:var(--soft)}
.ms-choices small,.ms-layout small{display:block;color:var(--muted);font-size:.875rem}
#l3-lab .ms-workspace{gap:16px;margin-bottom:20px}
#l3-lab .ms-workspace h3{margin:0 0 10px}
#l3-lab .ms-workspace>div{padding:17px;border-radius:14px;background:var(--bg);border:1px solid var(--line)}
#l3-lab .ms-workspace pre{margin:8px 0 12px;padding-inline:12px;font-size:.8125rem}
.ms-layout label{display:inline-flex;align-items:center;gap:6px;padding:5px 12px 5px 0}
.ms-output{display:flex;flex-direction:row;background:#172e36;color:#fff;padding:18px 14px;border-radius:8px;margin:12px 0;align-items:flex-start;font-size:1rem}
.ms-output[data-flow=column]{flex-direction:column}
.ms-output[data-pad=true]{gap:8px}
#l3-lab .ms-layout fieldset+fieldset{margin-top:11px;padding-top:5px}
#l3-lab .ms-layout legend{padding:0 0 2px}
.ms-fonts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(158px,100%),1fr));gap:0 6px}
.ms-layout .ms-fonts label{padding-right:0}
.ms-compare label{font-size:.9rem}
.ms-compare label:has(input:checked){color:var(--accent);font-weight:600}
.ms-output span{min-width:0;overflow-wrap:anywhere}
.ms-output span:last-child{font-variant-numeric:tabular-nums}
.ms-output[data-large=true] span:last-child{font-size:18px}
.ms-output[data-bold=true] span:last-child{font-weight:700}
.ms-output[data-mono=true] span:last-child{font-family:var(--mono)}
.ms-output[data-tint=true] span:last-child{color:var(--ms-tint)}
#l3-lab #ms-mono-tip{display:block;color:var(--muted);overflow-wrap:anywhere;margin-top:12px}
#l3-lab #ms-mono-tip[hidden]{display:none}
#l3-lab details code{overflow-wrap:anywhere}
#l3-lab .ms-workspace code{tab-size:4}
@media(max-width:840px){#l3-lab .ms-choices{grid-template-columns:1fr;gap:6px}.ms-choices label{padding:9px 12px}.ms-choices label span{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center}}
@media(max-width:420px){#l3-lab .ms-workspace>div{padding:12px}.ms-output{font-size:.88rem;padding:13px 8px}}
@media print{.ms-output,.ms-output span:last-child{background:white;color:#172e36!important}.ms-output{border:1px solid #172e36}}
.six-pairs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(224px,100%),1fr));gap:12px;margin:18px 0}
.six-pairs>div{display:grid;gap:7px;align-content:start;border:1px solid var(--line);border-radius:14px;padding:15px}
.six-pairs a{display:flex;align-items:baseline;gap:8px;line-height:1.35;text-decoration:none}
.six-pairs a:hover{text-decoration:underline}
.six-pairs strong,.six-preview span{white-space:nowrap;font-size:.8rem}
.six-pairs h3{margin:0 0 4px}
.six-pairs small{color:var(--muted);margin-top:5px}
#l3-start,#l3-example,#l3-tasks,[id^=l3-task-]{scroll-margin-top:24px;overflow-wrap:anywhere}
#l3-tasks+p{overflow-wrap:anywhere}
.ms-issue{display:flex;gap:6px 10px;align-items:center;flex-wrap:wrap;margin:8px 0 12px}
.ms-issue .btn{font-size:.875rem;padding:8px 10px}
.ms-issue code{white-space:nowrap}
#ms3-role{font:inherit;border:1px solid var(--line);border-radius:8px;color:var(--ink);background:var(--bg);padding:10px;width:min(100%,440px);min-width:0}
#ms3-pr{min-width:0;scroll-margin-top:16px}
#ms3-current{margin:8px 0}
#ms3-pr [hidden]{display:none}
#ms3-copy-pr:disabled{opacity:.6;cursor:default}
.six-duo{margin:18px 0}
.six-duo .task-card{display:flex;flex-direction:column;min-width:0}
.six-duo .task-card>p:last-child{margin:auto 0 0;padding-top:10px}
.six-duo .task-card details{margin:5px 0;padding:0 12px}
.six-duo .task-card details summary{padding:10px 0}
.six-duo .task-card details[open]{padding-bottom:12px}
.ms-sketch>p,#l3-lab>details>p{margin:10px 16px 16px}
.ms-sketch>fieldset{margin-inline:clamp(6px,1vw,16px)}
#l3-lab>details .actions,#l3-lab>details pre{margin:12px 16px}
.six-duo .task-card pre{min-width:0;max-width:100%}
.six-duo .task-card>p{margin:5px 0 9px}
.six-views{border:none;min-width:0;padding:0;margin:14px 0 0}
.six-views legend{padding:0 0 10px;color:var(--muted)}
.six-views label{cursor:pointer;margin:0 14px 0 4px}
.six-views input{accent-color:var(--accent)}
.six-preview{margin:15px 0;padding:14px 20px;border-radius:15px;background:#172e36;display:none}
#ms-view-28:checked~[data-order="28"],#ms-view-29:checked~[data-order="29"],#ms-view-30:checked~[data-order="30"]{display:block}
.six-preview>div{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.six-preview>div:first-child{border-bottom:1px solid #577078;padding-bottom:7px;margin-bottom:5px;font-weight:650}
.six-preview>div:last-child{border-top:1px solid #577078;padding-top:7px;margin-top:5px}
.six-preview a{display:flex;align-items:baseline;gap:10px;text-decoration:none;border-radius:6px;color:#fff;padding:6px}
.six-preview a:last-child{flex-direction:row-reverse;text-align:right;color:#b7e9dd}
.six-preview a:hover,.six-preview a:focus-visible{background:#34565f;text-decoration:underline}
.six-preview span{color:#ffd4b8;font-weight:600}
@media(max-width:740px){.six-preview{padding:10px}.six-preview a,.six-preview a:last-child{flex-direction:column;gap:1px}.six-preview a:last-child{align-items:flex-end}.six-views label{margin-right:6px}}
@media print{.six-preview,.six-preview a,.six-preview a:last-child,.six-preview span{color:#172e36;background:white}.six-preview{border:1px solid #172e36}}
'''

def attempt_rows(item):
    """Те же заявки и запуски, что в локальном тренажёре. Базу ученика не открываем."""
    import sqlite3
    db=sqlite3.connect(':memory:')
    try:
        db.executescript((LAB/'seed.sql').read_text())
        db.executemany('INSERT INTO requests VALUES(?,?,?,?,?)',program('makerspace')[1]['sample_rows'])
        rows=db.execute("""SELECT r.id, r.part_name, r.quantity, count(a.id),
             count(CASE WHEN a.status = 'completed' THEN 1 END),
             count(CASE WHEN a.status = 'cancelled' THEN 1 END)
             FROM requests r LEFT JOIN print_attempts a ON r.id=a.request_id
             GROUP BY r.id ORDER BY r.id""")
        lookup={row[0]:row for row in rows}
        return [lookup[n] for n in item['worksheet_ids']]
    finally:
        db.close()


def attempt_exercise(item):
    sample,*practice=attempt_rows(item)
    labels=item['worksheet_labels']
    header=''.join(f'<th scope="col">{e(v)}</th>' for v in labels)
    reference=''.join(f'<td data-label="{e(label)}">{e(str(x))}</td>' for label,x in zip(labels[1:],sample[1:]))
    rows=[]
    for number,*_ in practice:
        fields=[]
        for i,label in enumerate(labels[1:]):
            attrs='maxlength="80"' if i==0 else 'inputmode="numeric" maxlength="6"'
            fields.append(f'''<td data-label="{e(label)}"><div class="ms-cell">
              <input type="text" {attrs} autocomplete="off" spellcheck="false" id="ms-{number}-{i}"
               aria-label="№ {number} · {e(label)}" aria-describedby="ms-hint-{i}">
              <span aria-hidden="true"></span></div></td>''')
        rows.append(f'<tr data-order="{number}"><th scope="row">№ {number}</th>{"".join(fields)}</tr>')
    data=json.dumps(practice,ensure_ascii=False).replace('<','\\u003c')
    return f'''<form id="l3-table" class="ms-practice" autocomplete="off">
      <script id="ms-practice-data" type="application/json">{data}</script>
      <div class="ms-heading"><h3>Сколько раз запускали печать?</h3>
      <span class="ms-meter" id="ms-progress"></span></div>
      <p>{e(item['worksheet_steps'])}</p><p>{e(item['worksheet_fields'])}</p>
      <table aria-label="Проверка заявок по данным Postman">
        <thead><tr>{header}</tr></thead>
        <tbody><tr class="ms-sample"><th scope="row">№ {sample[0]} <small>Пример</small></th>{reference}</tr>
        {''.join(rows)}</tbody></table>
      <div class="ms-controls no-print">
        <button type="submit" class="btn primary">Проверить</button>
        <button type="button" class="btn" id="ms-clear">Очистить таблицу</button>
        <small>Проверка по исходной учебной базе. <span id="ms-storage">Ответы остаются в этом браузере.</span></small>
      </div>
      <div class="ms-result no-print" id="ms-result" role="status" aria-live="polite" aria-atomic="true"></div>
      <div class="ms-sr">
        <span id="ms-hint-0">Поле part_name в requests</span><span id="ms-hint-1">Поле quantity в requests</span>
        <span id="ms-hint-2">Длина массива print_attempts</span><span id="ms-hint-3">Строки со статусом completed</span><span id="ms-hint-4">Строки со статусом cancelled</span>
      </div>
    </form>
    <div class="ms-bridge"><h3>От таблицы к коду</h3><p>{e(item['worksheet_question'])}</p>
      <details id="ms-kotlin"><summary>Сравнить с Kotlin · size и count</summary>
      {code(item['worksheet_code'],'ms-count-example')}<p>{e(item['worksheet_bridge'])}</p></details>
    </div>'''


def attempt_markdown(item):
    example=attempt_rows(item)[0]
    rows=[item['worksheet_labels'],['---']*6,example,*[[n,'','','','',''] for n in item['worksheet_ids'][1:]]]
    grid='\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
    return ['## Заполни таблицу',item['worksheet_steps'],item['worksheet_fields'],grid,
        '[Проверить на странице занятия]('+PROJECTS['makerspace']['url']+'#lessons/3/table)',
        '## От таблицы к коду',item['worksheet_question'],'~~~kotlin\n'+item['worksheet_code']+'\n~~~',item['worksheet_bridge']]


def compose_pairs(item):
    def member(i):
        title=item['parts'][i-1]['title']
        return f'<a href="#lessons/3/task-{i}"><strong>MS-{i:02}</strong> {e(title)}</a>'
    rows=''.join(f'<div><h3>{e(label)}</h3>{member(left)}{member(right)}<small>{e(question)}</small></div>'
                 for label,left,right,question in item['pairs'])
    return f'<div class="six-pairs">{rows}</div>'


def compose_sketch(item):
    model=item['model'].splitlines()
    def role(i,value):
        return f'<a href="#lessons/3/task-{i}"><span>MS-{i:02}</span>{e(value)}</a>'
    def line(left,right,i):
        return f'<div>{role(i,left)}{role(i+3,right)}</div>'
    def card(number,heading,state,attempts,summary,counts):
        history=''.join(line(printer+'  ·  '+job,status,2) for printer,job,status in attempts)
        return f'<div class="six-preview" data-order="{number}">{line(heading,state,1)}{history}{line(summary,counts,3)}</div>'
    example=card(28,model[0],model[1],[x.split() for x in model[3:6]],model[-2],model[-1])
    empty=card(29,'№ 29 · Держатель · 3 шт.','Заявка · В очереди',[],'Запусков пока нет','Завершено 0 · отменено 0')
    active=card(30,'№ 30 · Крепление · 1 шт.','Заявка · Печатается',[('FullHeat','T006','Печатается')],'Запусков · 1','Завершено 0 · отменено 0')
    choices=''.join(f'<input type="radio" id="ms-view-{n}" name="ms-view" {"checked" if n==28 else ""}><label for="ms-view-{n}">№ {n}</label>' for n in (28,29,30))
    return f'<fieldset class="six-views"><legend>Выбери заявку, затем нажми на свою часть эскиза</legend>{choices}{example}{empty}{active}</fieldset>'


def compose_start(p,item):
    return f'''<article class="card section" id="l3-start">
      <span class="number">0–10 мин · Одна команда</span><h2>Три пары, шесть авторов</h2>
      <p>Если ты уже работал с Kotlin, помоги напарнику запустить проект. У каждого своя копия. Пишите код одновременно, затем проверьте друг друга.</p>
      {compose_pairs(item)}
      <p>{e(item["setup"])}</p>
      <p><a href="#lessons/2/launch">Первый запуск и JDK 17</a> · <a href="{p['repository']}/pull/{item['starter_pr']}">Заготовки в main · PR № {item['starter_pr']} ↗</a></p>
      <p>{e(item['git_note'])}</p>
      <p>После создания своей ветки закрой старое окно приложения и запусти проект заново. В Windows выполни <code>.\\run.bat</code>, на macOS и Linux — <code>./run.sh</code>.</p>
      <p>Выбери № 27. В тёмной карточке под очередью найди подписи MS-01…06. Открой свой файл рядом с App.kt. В этой ветке у остальных могут остаться пробные подписи.</p>
    </article>'''


def compose_task(p,item,i):
    part=item['parts'][i-1]
    command='git switch -c '+part["branch"]+' origin/'
    return f'''<article class="card task-card" id="l3-task-{i}">
      <span class="number">MS-{i:02} · {e(part['pair'])}</span><h3>{e(part['title'])}</h3>
      <div class="ms-issue"><a class="btn primary" data-issue href="{p['repository']}/issues/{part['issue']}" target="_blank" rel="noopener">Открыть Issue #{part['issue']} ↗</a>
      <code id="ms-closes-{i}" data-closes>Closes #{part['issue']}</code>
      <button type="button" class="btn no-print" data-copy="ms-closes-{i}" aria-label="Скопировать Closes #{part['issue']}">Скопировать</button></div>
      <p><code>{e(part['file'])}</code></p><p><code>{e(part['signature'])}</code></p>
      <p>{e(part['task'])}</p>
      <details><summary>Создать свою ветку</summary>
      <p>{e(item['git_note'])}</p>{code(command+'main',f'ms-main-{i}')}</details>
      <details><summary>С чего начать</summary><p>{e(part['start'])}</p><a href="#lessons/3/lab">Пример на Kotlin</a></details>
      <p><strong>Проверка.</strong> {e(part["test"])}</p>
      <details><summary>Если успел</summary><p>{e(part["more"])}</p></details>
      <details><summary>Как сдать свою часть</summary>
      <p>Проверь результат в приложении и выполни <code>git status</code>. Если видишь только свой файл, сохрани его в своей ветке. Команды вводи по одной из корня проекта.</p>
      <pre><code>git add composeApp/src/commonMain/kotlin/org/makerspace/student/{e(part['file'])}
git diff --cached --stat</code></pre>
      <p>Проверь имя файла. В списке должна быть одна строка с твоим файлом.</p>
      <pre><code>git commit -m "MS-{i:02} · {e(part['title'])}"
git push -u origin {e(part['branch'])}</code></pre>
      <p>{e(item['review'])}</p>
      <p>Под «Связанная задача» в описании PR оставь строку <code>Closes #{part['issue']}</code>. Номер PR GitHub присвоит отдельно.</p></details>
      <p><a href="#lessons/3/draft" data-pr-issue="{part['issue']}">Черновик PR для MS-{i:02} →</a></p>
      <p class="small"><a href="#lessons/3/task-{part['mate']}">Напарник · MS-{part['mate']:02} →</a></p></article>'''


def compose_lab(item):
    cases=item['lab_cases']
    sample=cases[1]
    choices=''.join(f'''<label><input type="radio" name="ms-pair" value="{i}" {"checked" if i==1 else ""}>
        <span><b>{e(c["name"])}</b><small>{e(c["roles"])}</small></span></label>''' for i,c in enumerate(cases))
    data=json.dumps(cases,ensure_ascii=False).replace('<','\\u003c')
    return f'''<article class="card section" id="l3-lab">
      <span class="number">20–30 мин · Вместе</span><h2>{e(item["lab_title"])}</h2>
      <p>{e(item["demo"])}</p>
      <script type="application/json" id="ms-examples">{data}</script>
      <fieldset class="ms-choices"><legend>Для какой пары показать код?</legend>{choices}</fieldset>
      <div class="grid equal ms-workspace">
        <div><h3 id="ms-param">Параметр · {e(sample["param"])}</h3>
        <pre><code id="ms3-example">{e(sample["sample"])}</code></pre>
        <button type="button" class="btn no-print" data-copy="ms3-example">Скопировать код</button>
        <small id="ms-mono-tip" hidden>Полное имя FontFamily в этом фрагменте позволяет вставить его без нового импорта.</small></div>
        <div class="ms-layout"><h3>Как изменится карточка?</h3>
        <fieldset><legend>Расположение</legend>
          <label><input type="radio" name="ms-flow" id="ms-row" checked> Row</label>
          <label><input type="radio" name="ms-flow" id="ms-column"> Column</label>
          <label><input type="checkbox" id="ms-pad"> Отступ 8.dp</label>
        </fieldset>
        <fieldset><legend>Оформление второго Text</legend>
          <div class="ms-fonts">
            <label><input type="checkbox" id="ms-size"> Размер 18.sp</label>
            <label><input type="checkbox" id="ms-bold"> Жирный</label>
            <label><input type="checkbox" id="ms-mono"> Моноширинный</label>
            <label><input type="checkbox" id="ms-color"> Цвет по условию</label>
          </div>
        </fieldset>
        <fieldset class="ms-compare"><legend>Данные для сравнения</legend>
          <label><input type="radio" name="ms-state" value="0" checked><span>{e(sample['states'][0][0])}</span></label>
          <label><input type="radio" name="ms-state" value="1"><span>{e(sample['states'][1][0])}</span></label>
        </fieldset>
        <div class="ms-output" aria-live="polite"><span>{e(sample['states'][0][1])}</span><span>{e(sample['states'][0][2])}</span></div>
        <small id="ms-note">{e(sample["note"])}</small></div>
      </div>
      <h3>От примера к своему файлу</h3><ol>{''.join('<li>'+e(step)+'</li>' for step in item['lab_steps'])}</ol>
      <details><summary>Чем отличаются dp, sp и FontWeight?</summary><p>{e(item["layout"])}</p><p>{e(item["font_hint"])}</p><p>{e(item["mono_hint"])}</p></details>
      <details><summary>Как выбрать цвет по статусу?</summary><p>{e(item['color_hint'])}</p>
        <p>Сравни отменённый и завершённый запуски. Код выделен для тренировки. В итоговой карточке оставь текст исхода и задай ему цвет.</p>
        <pre><code>{e(cases[1]['tint'])}</code></pre></details>
      <details><summary>Откуда берутся данные?</summary><p>{e(item["kotlin_hint"])}</p></details>
      <p class="callout">{e(item["restart"])}</p></article>'''


def compose_blocks(p, item):
    repo=p['repository']
    start=f'''<article class="card section" id="l3-data">
      <span class="number">10–20 мин · Сверка данных</span><h2>Одна заявка, несколько запусков</h2>
      <p>{e(item["postman"])}</p>{table(['В коллекции Postman','Запрос'],item['queries'])}
      {attempt_exercise(item)}
      <h3>От ответа к экрану</h3>{table(['Поле JSON','Свойство в Kotlin','Что покажем'],item['mapping'])}
      <p class="small"><a href="{repo}/blob/main/lesson/Makerspace.postman_collection.json">Коллекция проекта ↗</a> ·
      <a href="{repo}/blob/main/composeApp/src/commonMain/kotlin/org/makerspace/student/Models.kt">Models.kt ↗</a></p></article>
      {compose_lab(item)}
      <article class="card section" id="l3-example">
      <span class="number">30–40 и 45–70 мин · Самостоятельно</span><h2>35 минут на свой компонент</h2>
      <p>{e(item['lab_finish'])}</p><p><a href="#lessons/3/tasks">Открыть задания по ролям ↓</a></p>
      <details class="ms-sketch"><summary>После задания в Postman · сравнить три заявки</summary>
      <p>Сравни свою часть с эскизом. Как изменится история без запусков и во время печати?</p>
      {compose_sketch(item)}
      <p class="small">У № 29 нет запусков. Проверь, что заголовок и итоги остались, а строки из предыдущей заявки исчезли.</p></details></article>'''
    options=''.join(f'<option value="{part["issue"]}" data-role="{i}" data-file="{e(part["file"])}">MS-{i:02} · {e(part["file"])} · #{part["issue"]}</option>'
                    for i,part in enumerate(item['parts'],1))
    end=f'''<article class="card section" id="l3-draft">
      <span class="number">70–90 мин · Проверка, показ и ДЗ</span><h2>{e(item["draft_title"])}</h2><p>{e(item["draft_hint"])}</p>
      <p>С 70-й минуты работайте по шесть минут на каждого. Автор управляет приложением. Напарник проверяет одну строку по JSON. Поменяйтесь ролями. С 82-й минуты у каждого минута на показ группе.</p>
      <ol><li>По своей <a href="#lessons/3/table">таблице</a> предскажи, как изменится карточка при выборе № 27 → 28 → 29 → 27. Проверь, что старые строки исчезли.</li>
      <li>Вернись к № 41. Можно ли по статусам запусков понять, сколько деталей прошло приёмку?</li>
      <li>Выполни <code>git diff</code> в терминале. Проверь, что остался только твой компонент и в нём используются данные заявки или запуска.</li>
      <li>Задача <a href="{repo}/issues/13">№ 13</a> про счётчик очереди сдаётся отдельно. Не привязывай новую карточку к задачам № 11–13.</li></ol>
      <p>{e(item["review"])}</p>
      <div class="field" id="ms3-pr"><label for="ms3-role">Черновик PR · твоя роль</label>
      <select id="ms3-role"><option value="">Выбери свою роль</option>{options}</select>
      <p id="ms3-current" hidden><a target="_blank" rel="noopener"></a> · <code></code></p>
      <textarea rows="16" id="ms3-draft" aria-label="Описание PR" hidden>{e(item['draft'])}</textarea></div>
      <div class="actions no-print"><button type="button" class="btn primary" id="ms3-copy-pr" disabled>Скопировать описание PR</button>
      <a class="btn" href="{repo}/pulls" target="_blank" rel="noopener">Pull requests ↗</a></div>
      <p class="small muted" id="ms3-draft-status" role="status">Черновик сохраняется только в этом браузере.</p></article>'''
    return compose_start(p,item)+start,end


FULLHEAT_ASSETS=('FullHeat-04.postman_collection.json','fullheat-04.html')

FULLHEAT_STARTER='FullHeat-04-start.mmd'

def fullheat_mermaid(lab):
    """Единственный исходник стартовой схемы хранится в автономном практикуме."""
    source=lab.split('<pre id="mmd-start" tabindex="0">',1)[1].split('</pre>',1)[0]
    editor=lab.split('id="open-mermaid" href="',1)[1].split('"',1)[0]
    return source,editor


def fullheat_case(lab, *, markdown=False):
    """Одно условие для практикума, урока, задания и методики."""
    case=lab.split('<div id="design-case" class="hint">',1)[1].split('</div>',1)[0].strip()
    if not markdown:
        return case
    for tag,text in [('<h3>','#### '),('</h3>',''),('<p>',''),('</p>',''),('<b>','**'),('</b>','**'),('<br>','\n\n')]:
        case=case.replace(tag,text)
    return '\n\n'.join(line.strip() for line in case.splitlines() if line.strip())


def lesson_format(item):
    return item['mode'] if item.get('fullheat') else item['mode']+' · 90 минут'


def fullheat_blocks(item):
    first,second=FULLHEAT_ASSETS
    lab=(ROOT/'materials'/second).read_bytes()
    version=sha256(lab).hexdigest()[:12]
    text=lab.decode()
    _,editor=fullheat_mermaid(text)
    scenario=fullheat_case(text)
    def fragment(name):
        return text.split(f'<template id="{name}">',1)[1].split('</template>',1)[0].strip()
    tasks=''.join(f"""<article class="card task-card" id="l4-task-{i}">
      <span class="number">Пара {item['pairs'][i-1]}</span><h3>{e(label)}</h3><p>{e(text)}</p>
      <a class="btn" href="#lessons/4/lab-{step}">Писать SQL · {item['pairs'][i-1]} →</a></article>"""
      for i,((label,text),step) in enumerate(zip(item['roles'],'ABC'),1))
    return f"""<article class="card section" id="l4-api">
      <span class="number">Папка 1</span><h2>Что знает о заказе «Мейкерспейс»?</h2>
      <p><b>Один компьютер на пару.</b> Договоритесь, кто отправляет запрос и кто ищет нужные поля в ответе. Второй запрос отправит напарник. По возможности объединитесь с тем, кто был на прошлом занятии.</p>
      <p>Откройте приложение на том же компьютере, где работает Postman Desktop. Оставьте его запущенным. Скачайте коллекцию занятия 04, нажмите Import и выберите файл. Внутри две папки и пять запросов. Если вы уже импортировали все пять, можно работать с ними.</p>
      <div class="resources"><a class="btn primary" href="files/{first}" download>Postman · все 5 запросов</a>
      <a class="btn" href="#lessons/4/lab">Примеры без подключения ↓</a>
      <a class="btn" href="#lessons/3/start">Как запустить приложение</a></div>
      <p class="section">В папке «Мейкерспейс» отправьте оба запроса по порядку кнопкой <b>Send</b>. Адрес учебного приложения уже задан в переменной <code>base</code>.</p>
      {table(['В коллекции Postman','Запрос'],item['app_gets'])}
      <ol><li>В первом ответе найдите <code>id</code>, <code>part_name</code> и <code>quantity</code>. Во втором найдите у каждой попытки <code>request_id</code>. Почему у попытки есть ещё и собственный <code>id</code>?</li>
      <li>В Params обоих запросов замените <code>eq.27</code> на <code>eq.28</code>. Снова отправьте сначала заявку, затем запуски. Сравните заказанное количество, длину массива и число завершённых попыток.</li>
      <li>Выпишите три <code>job_id</code> заявки № 28. Сохраните начальные нули. Они понадобятся при сравнении с архивом.</li></ol>
      <details><summary>Приложение не отвечает или проверка фильтров не прошла</summary>
      <p>Сверьте <code>base</code> с адресом HTTP в приложении, включая <code>/rest/v1</code>. Если видите только SQLite, откройте примеры в практикуме. Если проверка фильтров красная, укажите одинаковые номера в Params и повторите оба запроса в одной коллекции.</p></details>
      </article>
      <article class="card section" id="l4-printer">
      <span class="number">Папка 2</span><h2>Одна печать глазами трёх пар</h2>
      <p><b>Принтером управляет руководитель.</b> Все пары используют один адрес и отправляют только GET. Договоритесь о сигнале для одновременного чтения.</p>
      <h3>Как задать адрес принтера в Postman</h3>
      {fragment('printer-setup')}
      {table(['В коллекции Postman','Запрос'],item['printer_gets'])}
      <div class="callout" id="l4-gcode">
        <h3>Что такое G-code?</h3>
        {fragment('gcode-info')}
      </div>
      <p>Откройте «Наблюдения» до запуска. На каждом сигнале нажимайте Send в запросе 01. Один участник читает ответ, второй записывает <code>state</code>, <code>progress</code> и <code>filename</code>. На паузе поменяйтесь ролями.</p>
      <div class="resources"><a href="#lessons/4/lab-live" class="btn primary">Записать шесть наблюдений ↓</a></div>
      <p>До запуска → после запуска → во время печати → пауза → возобновление → завершение. Если событие пропустили, отметьте это в таблице. Если паузы не было, поменяйтесь ролями после третьего замера. При отсутствии связи переключитесь на учебные снимки.</p>
      <p>По сигналу руководителя скачайте наблюдения и переходите к запросу 02, даже если печать ещё идёт. Прочитайте историю дважды, сравните <code>job_id</code> и <code>start_time</code> в <code>result.jobs</code>. Если список непустой, выполните 03 и сверьте код и время с первой записью. При пустом списке откройте архив.</p>
      <div class="callout"><strong>Теперь сравните два API.</strong> Верните архив FullHeat в практикуме. Найдите в нём три кода из № 28. Какого кода нет в ответе приложения? Есть ли у принтера поле <code>request_id</code>?</div>
      <details><summary>Как проверить данные и не перепутать источники</summary>
      <p>Для первого SQL используйте только ответ «Последние четыре задания» из папки 2 без личных данных или архив. Ответы приложения — массивы. У принтера список находится внутри result.jobs. Не вставляйте адрес принтера, заголовки и ключи доступа. Для сохранения работы скачайте наблюдения, схему Mermaid и SQL. На следующих шагах все пары используют одну выборку за 19 ноября 2026 года.</p>
      <p>Коды и исходы из архива FullHeat настоящие. Заявки, связи и акты составлены для занятия. Принтер в кабинете сегодня может вернуть другие записи.</p></details></article>
      <article class="card section" id="l4-model"><span class="number">Схема базы</span>
      <h2>Проектирование БД в Mermaid</h2>
      <p>На вкладке «Два API» сгруппируйте строки <code>inbox</code> по исходу печати. В архиве у четырёх заданий совпало имя файла. Можно ли по нему понять, для кого была печать?</p>
      <div class="resources"><a class="btn" href="#lessons/4/lab">Посчитать запуски</a></div>
      <div class="callout">{scenario}</div>
      <h3>Одно задание для всех пар</h3>
      <p>Откройте четыре стартовые таблицы. Каждая пара самостоятельно проектирует все три недостающие таблицы. Придумайте названия, укажите поля и их типы, первичные ключи (<code>PK</code>) и внешние ключи (<code>FK</code>). Покажите связи и их кратность.</p>
      <p>Один участник пишет код, второй проверяет схему. После первой новой таблицы поменяйтесь ролями.</p>
      <div class="resources"><a class="btn primary" href="{e(editor)}" target="_blank" rel="noopener noreferrer">Открыть в Mermaid Live Editor ↗</a>
      <a class="btn" href="#lessons/4/lab-mermaid">Задание и вопросы для проверки ↓</a>
      <a class="btn" href="files/{FULLHEAT_STARTER}" download>Скачать четыре таблицы · .mmd</a></div>
      <p>Сохраните все семь таблиц в одном файле пары, например <code>FullHeat-04-А.mmd</code>. Оставьте диаграмму открытой.</p>
      <h3>После перерыва сравните три решения</h3>
      <p>Покажите по одной связи из каждой схемы. Как сохранить запуск без заявки? Как по номеру попытки найти работу и запуск? Как отличить отсутствие осмотра от результата «приняли ноль»?</p>
      <p>После обсуждения руководитель откроет эталон и SQL. Схемы могут различаться. Объясните, почему вы выбрали своё решение и где удалось избежать повторения данных.</p>
      <details id="l4-er" hidden><summary>После сравнения решений · эталонная ER-диаграмма семи таблиц</summary>
        <div data-er-slot></div>
      </details></article>
      <div class="section" data-stage-two hidden id="l4-tasks"><span class="number">SQL по парам</span><h2>Одно правило и один запрос на пару</h2>
      <p>Сейчас у каждой пары своё задание. Используйте имена из заготовки SQL. Первый участник меняет ограничение в <code>CREATE TABLE</code> и запускает проверку. Затем напарник пишет <code>SELECT</code> по заданию под редактором. Сохраните обе части SQL.</p></div>
      <div class="grid three" data-stage-two hidden>{tasks}</div>
      <section id="l4-lab" class="section no-print">
      <div class="section-title"><h2>Практикум · Postman, Mermaid и Supabase</h2><a id="fh-full" href="files/{second}?v={version}" target="_blank" rel="noopener">На весь экран ↗</a></div>
      <p class="small">В браузере проверяйте запросы на копии SQLite. На вкладке «Итог» соберите SQL для PostgreSQL. Перед обновлением страницы сохраните свою работу.</p>
      <iframe id="fh-frame" title="FullHeat · запросы и редактор SQL" data-src="files/{second}?v={version}" loading="lazy"></iframe></section>
      <article class="card section" data-stage-two hidden id="l4-report"><span class="number">Общая проверка</span>
      <h2>Почему из отчёта исчез заказ?</h2>
      <ol><li>Соберите на одном компьютере три исправленных <code>CREATE TABLE</code>. Выполните каждую проверку. На вкладке «Итог» раскройте «Как собирается база» и проверьте авторство.</li>
      <li>Запустите отчёт. Найдите работы по каждой заявке через её версии. У заявки № 29 есть работа № 104, но печать ещё не начинали. Как показать заявку без попыток и попытку без акта?</li>
      <li>Поставьте отметку о приёмке втулки. Сравните число попыток, актов и принятых деталей. Скачайте общую базу и SQL.</li></ol>
      <div class="resources"><a class="btn primary" href="#lessons/4/lab-end">Собрать отчёт ↑</a>
      <a class="btn" href="#lessons/4/checklist">Что показать</a></div>
      <div class="callout" id="l4-supabase">
        <h3>Перенесите базу в Supabase</h3>
        <p>На вкладке «Итог» выберите «Создать и заполнить базу». Скопируйте SQL в <b>SQL Editor</b> учебного проекта и нажмите <b>Run</b> один раз на проект. В <b>Table Editor</b> выберите схему <code>fullheat_lab</code>.</p>
        <p>Сначала выполните «Мой отчёт», затем «Добавить акт № 3». Повторите только отчёт. Что изменилось у № 28? Почему в отчёте осталась № 29?</p>
        <div class="resources"><a class="btn primary" href="#lessons/4/lab-end">Собрать SQL пар ↑</a>
        <a class="btn" id="fh-pg">Скачать готовую базу · PostgreSQL</a></div>
        <p class="small">Готовый файл содержит эталонные таблицы вместо правок пар. Выберите один способ создания базы.</p>
      </div>
      <h3>Защита решений</h3>
      <p>В каждой паре один участник показывает ошибочную запись и правило, которое её остановило. Второй объясняет результат SELECT. Обсудите, что принтер может сообщить сам и где нужен человек.</p>
      <details><summary>Как это устроено в рабочем «Мейкерспейсе»</summary>
      <p>Программа читает историю до и после запроса состояния. Если за это время началась другая печать, она оставляет связь на проверку. Внешний идентификатор включает код и время старта. Одинаковое имя файла ничего не доказывает.</p>
      <p>Результат печати, приёмку и выдачу хранят отдельно. Для выдачи проверяют готовность заказа, принятое количество и закрытие работ. Учебная база моделирует только часть этих правил. Какой проверки ещё не хватает вашей схеме?</p></details>
      <p>В следующий раз вернёмся к <a href="#lessons/3/lab">строке запуска в Compose</a>. Найдите в результате SQL два значения для неё.</p></article>"""


def exercise(key, p, item, last):
    n=item['number']
    extras=after=''
    signals=n==3 and key=='printwatch'
    compose=n==3 and key=='makerspace'
    mark_scope="lesson3-compose" if compose else None
    heat=item.get('fullheat')
    downloads=[]
    if n==1:
        downloads=[('start.pdf','Практика • PDF'),('FullHeat.postman_collection.json','Примеры Postman')]
        team_issue=item['team_issue']
        extras+=f'''<article class="card section" id="l1-schema">
        <h2>Командное ДЗ · Схема базы данных</h2>
        <p>{e(item['team_task'])}</p>
        <a class="btn primary" href="{p['repository']}/issues/{team_issue}" target="_blank" rel="noopener">Общая задача #{team_issue} ↗</a>
        </article>'''
        for title,cols,rows,query,intro,questions in CASES:
            video=''
            if query=='GET /printer/objects/query?print_stats':
                video=f'''<div class="lesson-video" id="l1-video">
                <div><strong>Печать 0000CB · 12&nbsp;мин&nbsp;19&nbsp;с</strong>
                <p class="small">{e(VIDEO_TIMES)}</p></div>
                <a class="btn primary" href="{PRINT_VIDEO}" target="_blank" rel="noopener noreferrer">Смотреть на Яндекс Диске ↗</a></div>'''
            extras+=f'<article class="card section api-case"><h2>{e(title)}</h2><p><code>{e(query)}</code></p><p>{e(intro)}</p>{table(cols,rows)}{video}{ul(questions)}</article>'
        extras+='''<article class="card section comparison" id="l1-comparison">
        <div class="section-title"><h2>Сравнение печатей на FullHeat2</h2>
        <a class="btn" href="files/fullheat-comparison.png" target="_blank" rel="noopener" download="Сравнение.png">Скачать PNG</a></div>
        <p>На фото два других запуска от 11 декабря 2026 года. Нажми на изображение, чтобы открыть его в полном размере.</p>
        <a class="comparison-photo" href="files/fullheat-comparison.png" target="_blank" rel="noopener">
        <img src="files/fullheat-comparison.png" width="831" height="634" loading="lazy"
             alt="Слева деталь оторвалась от стола, печать отменили на 14-м слое. Справа готовая башенка из 60 слоёв. Вверху показаны увеличенные фрагменты, внизу — полные кадры."></a>
        </article>'''
    elif n==2:
        downloads=[('orders.pdf' if key=='makerspace' else 'visibility.pdf','Рабочий лист • PDF'),('lesson02-issues.md','Три задачи • MD')]
        extras=function_intro(key,p)
    elif signals:
        extras,after=signal_blocks(p,item)
        downloads=[('signals.pdf','Рабочий лист · PDF')]
    elif compose:
        extras,after=compose_blocks(p,item)
    elif heat:
        extras=fullheat_blocks(item)
    links=''.join(f'<a class="btn" href="files/{file}" download>{e(label)}</a>' for file,label in downloads)
    if n==1:
        links+='<a class="btn" href="#lessons/1/schema">Командное ДЗ ↓</a>'
        links+=f'<a class="btn" href="{PRINT_VIDEO}" target="_blank" rel="noopener noreferrer">Видео печати ↗</a>'
        links+='<a class="btn" href="#lessons/1/comparison">Сравнение печатей ↓</a>'
    elif n==2:
        links+=f'''<a class="btn primary" href="#lessons/2/tasks">Домашнее задание ↓</a><a class="btn" href="#lessons/2/learn">Разборы перед ДЗ ↓</a><a class="btn" href="#lessons/2/pr">Как открыть PR ↓</a><a class="btn" href="#lessons/2/launch">Запуск ↓</a><a class="btn" href="{p['repository']}/issues/10" target="_blank" rel="noopener">Схема БД № 10 ↗</a>'''
    elif signals:
        links='<a class="btn primary" href="#lessons/3/tasks">Моя задача ↓</a><a class="btn" href="#lessons/3/data">Сигнал № 4 · SQL</a><a class="btn" href="#lessons/3/python">Словарь</a><a class="btn" href="#lessons/3/loop">Цикл</a><a class="btn" href="#lessons/3/lab">Три снимка</a><a class="btn" href="#lessons/3/draft">Черновик</a><a class="btn" href="#lessons/2/launch">Запуск</a>'+links
    elif compose:
        links='<a class="btn primary" href="#lessons/3/start">Пары и запуск ↓</a><a class="btn" href="#lessons/3/data">Postman и таблица</a><a class="btn" href="#lessons/3/lab">Compose · № 28</a><a class="btn" href="#lessons/3/example">Эскиз</a><a class="btn" href="#lessons/3/tasks">Моя задача</a><a class="btn" href="#lessons/3/draft">Черновик</a><a class="btn" href="#lessons/2/launch">Запуск</a>'
    elif heat:
        links=('<a class="btn primary" href="#lessons/4/lab">Открыть практикум ↓</a>'
               '<a class="btn" href="#lessons/4/api">Два API</a><a class="btn" href="#lessons/4/gcode">Что такое G-code?</a><a class="btn" href="#lessons/4/lab-live">Наблюдения</a><a class="btn" href="#lessons/4/lab-mermaid">Mermaid</a><a class="btn" href="#lessons/4/model">Проектирование БД</a>'
               '<a class="btn" data-stage-two hidden href="#lessons/4/tasks">SQL по парам</a><a class="btn" data-stage-two hidden href="#lessons/4/report">Общий отчёт</a>'
               '<a class="btn" id="fh-download" href="files/fullheat-04.html" download>Скачать практикум · старт</a>')
    files=f'<div class="resources">{links}<a class="btn" href="files/lesson{n:02}-plan.md" download>Задание • MD</a><button class="btn" data-print>Печать</button></div>'
    if heat:
        files=files.replace('href="files/lesson04-plan.md" download>Задание • MD', 'id="fh-plan" href="files/lesson04-plan.md" download>Задание · старт · MD')
    cards=trail=guide=''
    if n==2:
        guide=primer_section(p)+pr_guide(key,p)
        trail=launch_guide(key,p,item)
        if last>=2:
            label='Дополнительная практика · A01, B10 и C10' if last>2 else 'Занятие 03 · данные, практика в браузере и черновик'
            if last>=3 and key=='makerspace': label='Дополнительная практика · SQL и очередь'
            trail+=f'''<details class="section deferred" id="l2-next"><summary>{label}</summary><div>
            <p>Продолжим на общей встрече. Для ДЗ сдаём код через PR. Тренажёр можно открыть заранее.</p>
            <div class="resources"><a class="btn" href="#lessons/2/data">Где в базе лежат данные</a><a class="btn" href="#lessons/2/lab">Практика в браузере</a><a class="btn" href="#lessons/2/draft">Черновик</a></div>
{practical_blocks(key,p,item)}</div></details>'''
    elif signals:
        trail=f'<article class="card section"><h2>К чему идём</h2><p>{e(item["extension"])}</p></article>'
    elif n==3:
        trail=f'<article class="card section"><h2>Если осталось время</h2><p>{e(item["extension"])}</p></article>'
    for i,(label,desc) in enumerate([] if compose or heat else item['roles'],1):
        task=p['tasks'][i-1] if n==2 or signals else None
        gh=ref=''
        if n==2:
            gh=f'<a href="{p["repository"]}/issues/{task["number"]}" target="_blank" rel="noopener">{task["issue"]} · Открыть задачу ↗</a>'
            topic=p["primers"][task["number"]]["topic"]
            gh+=f'<p class="task-actions"><a class="btn primary" href="#lessons/2/learn-{task["number"]}">{e(topic)} →</a><a class="btn" href="#lessons/2/pr-{task["number"]}">Команды для № {task["number"]} →</a></p>'
            ref=f'<p><code>{e(task["file"])}</code></p><p><code>{e(task["signature"])}</code></p><p>{e(task["doc_task"])}</p>'
        if signals:
            part=item['parts'][i-1]
            hints=''.join(f'<li>{e(step)}</li>' for step in part['steps'])
            ref=f'''<p><code>{e(part["file"])}</code></p>
              <details><summary>По шагам</summary><ol>{hints}</ol></details>
              <details><summary>Что проверить</summary><p>{e(part["test"])}</p></details>
              <details><summary>Если успел</summary><p>{e(part["more"])}</p></details>'''
            if i==2:
                gh='<a href="#lessons/3/search">Ветка, проверки и PR ↓</a>'
            else:
                num=task['number']
                gh=f'<a target="_blank" rel="noopener" href="{p["repository"]}/issues/{num}">№ {num} ↗</a> · <a href="#lessons/2/learn-{num}">Пример</a> · <a href="#lessons/2/pr-{num}">Как сдать PR</a>'
        badge=f'VC-0{i}' if signals else f'Участник {i}'
        cards+=f'<article class="card task-card" id="l{n}-task-{i}"><span class="number">{badge}</span><h3>{e(label)}</h3><p>{e(desc)}</p>{ref}{gh}</article>'
    if cards or compose:
        head='<h2 class="section">Вклад каждого</h2>'
        if n==2:
            head=f'''<div class="section" id="l2-tasks"><h2>Домашнее задание · Вклад каждого</h2>
            <p>{e(item['homework'])}</p>
            <p><strong>С чего начать?</strong> Открой разбор в своей карточке. На примере плеера потренируйся читать код, затем переходи к командам Git. Ответы на самопроверку сдавать не нужно.</p></div>'''
        if signals:
            head='<h2 class="section" id="l3-tasks">10–30 мин · Три задачи команды</h2><p>Открой свой файл в <code>src/printwatch/</code>. Для № 11 и № 13 продолжай в начатой ветке. Если ещё не начинал, открой «Как сдать PR». После изменения кода перезапусти приложение.</p>'
        if compose:
            head='<h2 class="section" id="l3-tasks">Шесть компонентов одной карточки</h2><p>Открой Issue своей роли. В ней есть критерии готовности. Строка Closes понадобится при сдаче PR.<br>Открой свой файл в composeApp/src/commonMain/kotlin/org/makerspace/student. Меняй только тело своей функции. Вызовы в App.kt уже есть. <a href="#lessons/3/start">К парам и запуску ↑</a></p>'
            cards=''.join(f'<div class="grid equal six-duo">{compose_task(p,item,left)}{compose_task(p,item,right)}</div>' for _,left,right,_ in item['pairs'])
        else:
            cards=f'<div class="grid three">{cards}</div>'
        cards=head+cards
    if signals:
        # Встреча начинается с работы в своих ветках, затем идёт общая практика.
        extras,cards=cards,extras
    back=f'<a href="#lessons/{n-1}">← Занятие {n-1:02}</a>' if n>1 else ''
    ahead=f'<a class="btn primary" href="#lessons/{n+1}">Занятие {n+1:02} →</a>' if n<last else ''
    heading='Что разобрали 16 декабря' if n==2 else 'Порядок работы'
    reminder=('В чат отправь ссылку на свой PR. В описании должны быть номер задачи и результаты проверок. Если застрял, приложи текст ошибки и укажи шаг. С базой и тренажёром продолжим на занятии 03.' if n==2 else item['homework'])
    if n==2 and last>=3 and key=='makerspace':
        reminder='Оставь ссылку на свой PR и два примера проверки. На занятии 03 применим эти функции в карточке заявки.'
    steps=''.join('<li>'+e(x)+'</li>' for x in item['steps'])
    schedule=f'<article class="card"><h2>{heading}</h2><ol>{steps}</ol></article>'
    later=()
    if heat:
        steps=''.join(('<li data-stage-two hidden>' if i>=4 else '<li>')+e(x)+'</li>' for i,x in enumerate(item['steps']))
        schedule=f'<details class="card"><summary>Порядок работы</summary><ol>{steps}</ol></details>'
        later=(1,2,3,4)
    homework_gate=' data-stage-two hidden' if heat else ''
    return f"""<div data-lesson="{n}" hidden>
    <div class="eyebrow">Занятие {n:02} · {lesson_format(item)}</div>
    <h1>{e(item['title'])}</h1><p class="lead">{e(item['goal'])}</p>{files}
    <div class="callout">{e(item['theory'])}</div>
    {schedule}
{extras}
{cards}
{after}
{guide}
    <div class="grid equal section">
    <article class="card" id="l{n}-checklist"><h2>Моя проверка</h2>{checks(item['checks'], f'lesson{n}', mark_scope, later)}<button class="btn" data-export="{n}">Скачать мои отметки</button></article>
    <article class="card"{homework_gate}><h2>До следующей встречи</h2><p>{e(reminder)}</p><p class="small muted">Личные отметки остаются в этом браузере. Работу над приложением отслеживаем в GitHub.</p></article></div>
{trail}
    <div class="section-title section">{back}{ahead}</div></div>"""

def lesson_md(key, p, item, *, full=False):
    starter=item.get('fullheat') and not full
    n=item['number']
    lines=[f"# {p['short']} · {n:02} · {item['title']}",lesson_format(item),item['goal'],item['theory'],'## Что разобрали' if n==2 else '## Практика']
    lines.extend(f'{i}. {s}' for i,s in enumerate(item['steps'][:4] if starter else item['steps'],1))
    if n==1:
        num=item['team_issue']
        lines.extend(['## Командное ДЗ · Схема базы данных',item['team_task'],
                      f"[Общая задача #{num}]({p['repository']}/issues/{num})", '## Вопросы для устного разбора'])
        for title,cols,rows,query,intro,questions in CASES:
            grid='\n'.join('| '+' | '.join(row)+' |' for row in [cols,['---']*len(cols),*rows])
            lines.extend(['### '+title,query,intro,grid])
            if query=='GET /printer/objects/query?print_stats':
                lines.append(f'[Видео печати 0000CB на Яндекс Диске · 12 мин 19 с]({PRINT_VIDEO})\n\n{VIDEO_TIMES}')
            lines.extend(questions)
    if n==2:
        lines.extend(['## Первая функция · '+p['language'],p['example_note'],'```\n'+p['example']+'\n```',item['homework']])
        lines.extend(homework_steps(p)[:-2])
        for t in p['tasks']:
            num=t['number']
            lines.extend([f"### [{t['issue']} · {t['title']}]({p['repository']}/issues/{num})",t['instruction']])
            lines.extend(primer_markdown(p,t))
            lines.extend(['#### Проверка и отправка',
                          '\n'.join('- [ ] '+x for x in t['accept']),
                          f"Ветка `git switch -c feature/{num}-first`",
                          f"После проверки `git add -- {t['path']}`",
                          f"""После просмотра изменений `git commit -m "{t['issue']} · {t['title']}"`""",
                          f"Отправка `git push -u origin feature/{num}-first` · В описании PR `Closes #{num}`"])
        lines.extend(launch_markdown(key,p,item))
        if key=='makerspace' and released(key)>=3:
            lines.extend(['## Занятие 03 · Карточка на Compose', '[Программа и задания]('+p['url']+'#lessons/3)'])
        else:
            lines.extend(homework_steps(p)[-2:])
    if n==3 and key=='printwatch':
        lines.extend([f"[Тренажёр]({p['url']}#lessons/3/data) · [Схема № 10]({p['repository']}/issues/10) · [Запуск]({p['repository']}#readme)",
            '## Сигнал № 4', '~~~sql\n'+item['sample_sql']+'\n~~~',
            'Проследи путь store.frames() → dict(row) → caption(frame, len(rows)). Временно выведи print(frame, total) перед return в caption.py. Сравни позицию, индекс списка и время от начала видео. Удали отладочный вывод.',
            '## Цикл на трёх кадрах', 'Предскажи результат, запусти пример и убери первый элемент. Что изменится у B08?',
            '~~~python\n'+item['loop_example']+'\n~~~',
            '## Оценка кадра','Сравни соседние снимки. Объясни выбор между «Норма», «Проблема» и «Не видно».', item['save_note'],
            '~~~sql\n'+item['verify_sql']+'\n~~~','## Поиск',item['search_note'],'~~~python\n'+item['search_tests']+'\n~~~',
            'Запуск из корня проекта в Windows — py -3.12 src/printwatch/check_search.py, на Mac — python3.12 src/printwatch/check_search.py.',
            '## '+item['draft_title'],item['draft_hint'],item['draft']])
    elif n==3:
        lines.extend(['## Три пары, шесть авторов',*[f'{label} · MS-{left:02} и MS-{right:02}. {question}' for label,left,right,question in item['pairs']],
            item['setup'], item['git_note'],f"[Заготовки в main]({p['repository']}/pull/{item['starter_pr']})",
            '## Postman и Kotlin',item['postman'],*[f"- {name} · `{query}`" for name,query in item['queries']],
            *attempt_markdown(item),'## От ответа к экрану',*[' → '.join(row) for row in item['mapping']], '## 20–30 мин · '+item['lab_title'],item['demo'],
            *[f"### {c['roles']} · {c['param']}\n\n~~~kotlin\n{c['sample']}\n~~~\n\n{c['note']}\n\n~~~kotlin\n{c['styled']}\n~~~" for c in item['lab_cases']],
            *item['lab_steps'],item['layout'],item['font_hint'],item['color_hint'],item['mono_hint'],item['restart'],
            '## 35 минут на свой компонент',item['lab_finish'],'## Эскиз','~~~\n'+item['model']+'\n~~~',
            '## '+item['draft_title'],item['draft_hint'],f"[Черновик по ролям]({p['url']}#lessons/3/draft)",
            'Для работы без сайта возьми строку Closes и имя файла из своей карточки ниже.',
            '~~~\n'+item['draft'].format(issue='номер',role='MS-…',file='имя файла')+'\n~~~',
            item['review'],'Задачу № 13 про очередь сдаём отдельно. Не связывай компоненты с № 11–13.',
            f"[Запуск приложения]({p['repository']}#readme) · [Коллекция Postman]({p['repository']}/blob/main/lesson/Makerspace.postman_collection.json)"])
    if n==3: lines.extend(['## К чему идём' if key=='printwatch' else '## Если осталось время',item['extension']])
    if item.get('fullheat'):
        lines.extend(['## Практикум', '[Практикум и архив](fullheat-04.html) · [Коллекция для Postman Desktop](FullHeat-04.postman_collection.json)',
            '### Папка 1 · Мейкерспейс',
            'Запустите приложение, оставьте его открытым. В Postman Desktop импортируйте коллекцию 04. Адрес приложения уже в base. Отправьте оба запроса по порядку кнопкой Send.',
            *[f'- {name} — `{path}`' for name,path in item['app_gets']],
            'Сверьте requests.id и print_attempts.request_id. В Params обоих запросов замените eq.27 на eq.28, повторите оба GET по порядку. Сколько деталей заказали, сколько раз запускали печать? Выпишите три job_id.',
            '### Папка 2 · Принтер FullHeat',
            'G-code — язык команд для 3D-принтера. Программа-слайсер делит 3D-модель на слои, рассчитывает движения сопла и сохраняет команды в файл с расширением `.gcode`. Поле `filename` в ответе API содержит имя этого файла.',
            'В архиве FullHeat имя `3_втулка.gcode` встречается четыре раза. Сравните `job_id` и `start_time`. Почему `filename` нельзя сделать первичным ключом таблицы запусков?',
            'Три пары работают с одним принтером. В Postman Desktop выберите Collections → 2107 · 04 · Мейкерспейс и FullHeat → Variables. В строке printer введите локальное значение адреса от руководителя с протоколом, без слеша в конце. Если видна кнопка Save, нажмите её. Оставьте base для приложения. Запросы сами заполнят lastOrder и uid. Environments здесь не требуется.',
            'Принтером управляет руководитель. В запросе 01 нажимайте Send по сигналу. Один читает, второй заполняет [наблюдения](fullheat-04.html#live). На паузе поменяйтесь. В result.status найдите print_stats.state, virtual_sdcard.progress и print_stats.filename. Процент равен progress × 100.',
            '\n'.join(['| Событие | state | progress | filename |','|---|---|---|---|']+['| '+label+' | | | |' for label in ('До запуска','После запуска','Во время печати','Пауза','Возобновление','Завершение')]),
            'Пропущенные события пометьте «нет замера». При отсутствии подключения используйте учебные снимки. По сигналу руководителя скачайте наблюдения, прочитайте историю дважды и сравните job_id и start_time. История заполнит uid для запроса 03. При пустом списке пропустите 03.',
            *[f'- {name} — `{path}`' for name,path in item['printer_gets']],
            'Нет подключения? В практикуме есть ответы обоих API. Сравните коды № 28 с архивом принтера. В inbox загружайте только историю из папки 2.',
            'В архиве FullHeat от 19.11.2026 четыре задания одного файла. Сопоставьте их с тремя подтверждёнными попытками № 28. Номера заказов и акты учебные.',
            '### Проектирование БД в Mermaid',
            '[Одно задание для всех пар](fullheat-04.html#mermaid). Откройте [четыре стартовые таблицы](FullHeat-04-start.mmd) в [Mermaid Live Editor](https://mermaid.live/edit) или воспользуйтесь кнопкой в практикуме.',
            fullheat_case((ROOT/'materials'/FULLHEAT_ASSETS[1]).read_text(),markdown=True),
            '#### Задание',
            'Каждая пара самостоятельно добавляет все три недостающие таблицы. Придумайте названия, укажите поля и их типы, первичные ключи (PK) и внешние ключи (FK). Покажите связи и их кратность.',
            'Один участник пишет код, второй проверяет схему. После первой новой таблицы поменяйтесь ролями. Сохраните все семь таблиц в одном файле пары, например `FullHeat-04-А.mmd`. Оставьте диаграмму открытой.',
            '### После перерыва сравните три решения',
            'Покажите одну связь на примере из истории. Как сохранить запуск без заявки? Как по номеру попытки найти работу и запуск? Как отличить отсутствие осмотра от результата «приняли ноль»? Схемы могут различаться. Объясните свой выбор.'])
        if starter:
            lines.extend(['Руководитель откроет разбор и SQL после обсуждения.', '## Проверь себя',
                          '\n'.join('- [ ] '+item['checks'][i] for i in (0,5,6,7))])
            return '\n\n'.join(lines)+'\n'
        lines.extend([
            'После обсуждения руководитель откроет эталонную ER-диаграмму. Сравните, как в разных схемах удалось избежать повторения данных.',
            '### SQL по парам',
            'Используйте имена из заготовки SQL. Первый участник проверяет ограничение в CREATE TABLE, затем напарник пишет SELECT. Сохраните оба файла SQL.',
            'В отчёте свяжите заявки с работами через версии. Вкладка «Итог» должна показать две заявки, в том числе № 29 без запусков. Проверьте числа до и после акта. На вкладке «Итог» скопируйте создание базы в SQL Editor проекта Supabase один раз. В схеме fullheat_lab выполните отчёт, добавьте акт № 3 и повторите отчёт. Без сети сохраните SQLite.'])
    for i,(title,desc) in enumerate(item['roles'] if n!=2 else [],1):
        lines.extend([f'### Участник {i} · {title}',desc])
        if item.get('fullheat'):
            lines[-2]=f"### SQL · Пара {item['pairs'][i-1]} · {title}"
        if n==3 and key=='printwatch':
            part=item['parts'][i-1]
            lines.extend(['Файл — src/printwatch/'+part['file'],*[f'{j}. {x}' for j,x in enumerate(part['steps'],1)],part['test'],'Если успел. '+part['more']])
            lines.append(p['url']+'#lessons/3/search' if i==2 else p['repository']+'/issues/'+str(p['tasks'][i-1]['number']))
        elif n==3:
            part=item['parts'][i-1]
            lines.extend([f"[MS-{i:02} · Issue #{part['issue']}]({p['repository']}/issues/{part['issue']}) · В описание PR добавь `Closes #{part['issue']}`",f"MS-{i:02} · `{part['file']}` · `{part['signature']}`",f"Напарник · MS-{part['mate']:02}. {part['question']}",part['start'],
                f"Ветка для работы · `git switch -c {part['branch']} origin/main`",part['test'],'Дополнительно. '+part['more']])
    lines.extend(['## Проверь себя','\n'.join('- [ ] '+x for x in item['checks'])])
    if n!=2: lines.extend(['## До следующей встречи',item['homework']])
    return '\n\n'.join(lines)+'\n'

def issue_text(p,t):
    primer=f"[Разбор перед ДЗ · {p['primers'][t['number']]['topic']}]({p['url']}#lessons/2/learn-{t['number']})"
    return f"{t['issue']} · {t['title']}\n\n{primer}\n\nЦель: {t['instruction']}\nФайл: {t['file']}\nСигнатура: {t['signature']}\n\nДокументация: {t['doc']}\n{t['doc_task']}\n\nКритерии готовности:\n"+'\n'.join('- [ ] '+x for x in t['accept'])+'\n\nСдай до занятия 03 отдельным PR в main. Укажи Closes #'+str(t["number"])+', команды и два фактических результата. Пришли ссылку руководителю. Исправляй замечания в той же ветке. Обязательно одобрение @Vonagu3.\n\n[Памятка и команды для задачи]('+p['url']+'#lessons/2/pr-'+str(t['number'])+')\n'

def public_source(source,key,items):
    """В публичный репозиторий попадает только выпущенная часть программы."""
    info = dict(PROJECTS[key])
    if len(items)<2:
        info.pop('example',None)
        info.pop('example_note',None)
        info.pop('primers',None)
        info['tasks']=[{name:task[name] for name in ('role','issue','doc')} for task in info['tasks']]
    other=info['other']
    meta={key:info,other:{k:PROJECTS[other][k] for k in ('short','url')}}
    def fmt(data):
        return pformat(data, width=120, sort_dicts=False)
    (source/'content.py').write_text('PROJECTS = '+fmt(meta)+'\n')
    (source/'curriculum.py').write_text(
        'from content import PROJECTS\n\nCASES = '+fmt(CASES)+'\n\n'
        'LESSONS = '+fmt(items)+'\n\n'
        'def released(key=None):\n    return len(LESSONS)\n\n'
        f'def program(key):\n    if key != {key!r}: raise ValueError(key)\n    return LESSONS\n')


def build(key,p,destination=None,*,preview=False):
    if preview and not destination:
        raise ValueError('Для предпросмотра нужна локальная папка')
    project_dir=Path(destination).resolve() if destination else ROOT/key
    out=project_dir/'docs'; (out/'files').mkdir(parents=True,exist_ok=True)
    (out/'.nojekyll').write_text('')
    for f in ('style.css','app.js'): shutil.copyfile(ROOT/'shared'/f,out/f)
    items=program(key) if preview else program(key)[:released(key)]
    last=len(items)
    with_signals=key=='printwatch' and last>=3
    with_lab=key=='makerspace' and last>=2
    if with_lab:
        engine=out/'sqlite.js'
        engine.write_text(engine_script())
        version=sha256(engine.read_bytes()).hexdigest()[:12]
        with (out/'app.js').open('a') as app:
            app.write('\n'+(LAB/'lab.js').read_text().replace('sqlite.js?v=BUILD_HASH','sqlite.js?v='+version))
        with (out/'style.css').open('a') as css:
            css.write('\n'+(LAB/'lab.css').read_text())
            if last>=3: css.write(COMPOSE_STYLE+(ROOT/'shared'/'attempts.css').read_text())
        if last>=3:
            with (out/'app.js').open('a') as app:
                app.write('\n'+(ROOT/'shared'/'attempts.js').read_text())
    elif with_signals:
        engine=out/'sqlite.js'
        engine.write_text(signal_engine())
        version=sha256(engine.read_bytes()).hexdigest()[:12]
        with (out/'app.js').open('a') as app:
            app.write('\n'+(SIGNALS/'signals.js').read_text().replace('sqlite.js?v=BUILD_HASH','sqlite.js?v='+version))
        with (out/'style.css').open('a') as css:
            css.write('\n'+(SIGNALS/'signals.css').read_text())
    else:
        (out/'sqlite.js').unlink(missing_ok=True)
    if key=='printwatch' and last>=2:
        for target,extra in [('app.js','frames.js'),('style.css','frames.css')]:
            with (out/target).open('a') as dest:
                dest.write('\n'+(ROOT/'shared'/extra).read_text())
    heat=key=='makerspace' and last>=4
    if heat:
        with (out/'style.css').open('a') as css:
            css.write('\n'+(ROOT/'shared'/'fullheat.css').read_text())
        # Ученики видят один и тот же компонент на сайте и в автономном HTML.
        lab=(ROOT/'materials'/FULLHEAT_ASSETS[1]).read_text()
        starter,_=fullheat_mermaid(lab)
        (out/'files'/FULLHEAT_STARTER).write_text(starter)
        er=lab.split('<script id="fullheat-er">',1)[1].split('</script>',1)[0]
        with (out/'app.js').open('a') as app:
            app.write(er)
            app.write(lab.split('<script id="fullheat-access">',1)[1].split('</script>',1)[0])
            app.write((ROOT/'shared'/'fullheat.js').read_text())
    style_version=sha256((out/'style.css').read_bytes()).hexdigest()[:12]
    app_version=sha256((out/'app.js').read_bytes()).hexdigest()[:12]
    current=items[-1]
    worksheet='orders.pdf' if key=='makerspace' else 'visibility.pdf'
    files=['start.pdf','FullHeat.postman_collection.json','fullheat-comparison.png']
    if last>=2:
        files.append(worksheet)
        if key=='printwatch': files.extend(['A01.png','B10.png','C10.png'])
    if heat: files.extend(FULLHEAT_ASSETS)
    else:
        for name in (*FULLHEAT_ASSETS,FULLHEAT_STARTER): (out/'files'/name).unlink(missing_ok=True)
    if with_signals: files.extend(signal_assets())
    for old in (out/'files').glob('lesson[0-9][0-9]-plan.md'):
        if int(old.name[6:8])>last: old.unlink()
    if last<2: (out/'files'/worksheet).unlink(missing_ok=True)
    (out/'files'/'lesson01-issues.md').unlink(missing_ok=True)
    if last<2:
        for name in ['lesson02-issues.md','A01.png','B10.png','C10.png']:
            (out/'files'/name).unlink(missing_ok=True)
    for item in items:
        (out/'files'/f"lesson{item['number']:02}-plan.md").write_text(lesson_md(key,p,item))
    for name in files: shutil.copyfile(ROOT/'materials'/name,out/'files'/name)
    if last>=2:
        issue_bundle='\n\n---\n\n'.join(issue_text(p,t) for t in p['tasks'])
        (out/'files'/'lesson02-issues.md').write_text('# ДЗ 02 · По одному PR на каждую задачу\n\n'+issue_bundle)
    (out/'files'/'observation-template.md').write_text(f'''# Первое наблюдение для проекта {p['name']}

- Дата и участник:
- Принтер или источник записи:
- Что хотели выяснить:
- Что наблюдали:
- Какие данные сохранили и где:
- Что пока не удалось проверить:
- Следующий вопрос:

Для записи укажите её происхождение. Не называйте просмотр записи живым наблюдением.
''')
    nav=''.join(f'<a href="#{slug}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">{icon}</svg>{label}</a>' for (slug,label),icon in zip(NAV,ICONS))
    joint=key=='makerspace' and last>=3
    issue_labels=[' · '+p['tasks'][i]['issue'] if last==2 else f' · MS-{i+1:02} · Issue #{current["parts"][i]["issue"]}' if joint and last==3 else '' for i in range(len(current['roles']))]
    group_size='6 участников' if joint else '3 участника'
    project_title='Одна команда, шесть авторов' if joint else 'Одна команда, три автора'
    contributions='Шесть компонентов одной карточки' if joint and last==3 else 'Вклад участников' if joint else 'Три вклада в общий результат'
    next_project='Сначала все шестеро работаем над заявками и печатью в «Мейкерспейсе». Затем вместе переходим к «Видеоконтролю». У проектов отдельные репозитории. Общий результат — сигнал камеры в карточке запуска и решение руководителя.'
    connection='<strong>Как связаны проекты.</strong> '+next_project if joint else '<strong>Совместная задача двух команд:</strong> Видеоконтроль передаёт тревогу, Мейкерспейс показывает доказательство и решение руководителя. У каждой команды свой репозиторий; общая задача связывает issues обеих команд.'
    team_links=('<article class="card section"><h2>Занятие 03 · Общая карточка</h2><p>'+next_project+'</p>'+compose_pairs(items[2])+'<p>'+e(items[2]['review'])+'</p></article>') if joint else ''
    badges=[f'Участник {i+1}{tag}' for i,tag in enumerate(issue_labels)]
    if current.get('fullheat'):
        contributions='После сравнения схем · SQL по парам'
        badges=['Пара '+letter for letter in current['pairs']]
    task_cards=''.join(f'<article class="card task-card"><span class="number">{badges[i-1]}</span><h3>{e(title)}</h3><p>{e(desc)}</p><a href="#lessons/{last}/task-{i}">Открыть задание</a></article>' for i,(title,desc) in enumerate(current["roles"],1))
    if task_cards:
        task_cards=f'<div class="section-title section"><h2>{contributions}</h2><a href="#team">Как работаем вместе</a></div><div class="grid three">{task_cards}</div>'
    if current.get('fullheat'):
        task_cards=f'<div data-stage-two hidden>{task_cards}</div>'
    milestone=''.join(f'<article class="milestone"><span class="number">{e(month)}</span><div><h3>{e(title)}</h3><p>{e(desc)}</p></div></article>' for month,title,desc in p['roadmap'])
    screen=(f'<div class="camera-window">Архив · 30 кадров</div>' if key=='printwatch' else f'<strong>{e(p["screen_title"])}</strong><div class="wire">{e(p["screen_empty"])}</div>')
    overview=f'''<section class="page" id="overview" data-title="Обзор проекта"><div class="hero"><div class="hero-grid"><div><div class="eyebrow">Проектная мастерская · 7 класс</div><h1>{e(p['hero'])}</h1><p class="lead">{e(p['intro'])}</p><div class="tags"><span class="tag">{group_size}</span><span class="tag">2 × 90 минут в неделю</span><span class="tag">Декабрь — март</span></div><a class="btn primary" href="#lessons">Открыть занятие {last:02}</a></div><div><div class="mini-app"><div class="mini-top"><span>{e(p['screen_title'])}</span><span class="mono">01</span></div><div class="mini-main">{screen}<p class="mini-caption">{e(p['screen_hint'])}</p></div></div><p class="mini-caption">Учебный макет первого экрана</p></div></div></div>
<div class="grid two section"><article class="card"><span class="eyebrow">Занятие {last:02}</span><h2>{e(current["title"])}</h2><p>{e(current['goal'])}</p><div class="tags"><span class="tag">{lesson_format(current)}</span></div><a href="#lessons">План, практика и проверка</a></article><article class="card accent"><h2>Мой прогресс</h2><p class="small">Отметьте выполненное на странице занятия.</p><progress data-progress aria-label="Личные шаги курса"></progress><p data-progress-text class="small"></p><p class="small muted">Личные отметки сохраняются в этом браузере. Статус разработки ведём в GitHub.</p><a href="#lessons/{last}/checklist">Открыть чек-лист</a></article></div>
{task_cards}<div class="section-title section"><h2>Маршрут до защиты</h2><span class="small muted">Ориентир, не отчёт о готовности</span></div><div class="timeline">{milestone}</div><div class="card section"><h2>Рабочее пространство команды</h2><div class="resources" data-repo-links></div></div></section>'''
    tabs=''.join(f'<a href="#lessons/{n}" data-tab="{n}"><span>{n:02} · {t["mode"]}</span>{e(t["title"])}</a>' for n,t in enumerate(items,1))
    menu=f'<nav class="sessions no-print" aria-label="Программа встреч">{tabs}</nav>' if last>1 else ''
    lesson='<section class="page" id="lessons" data-title="Занятия" hidden>'+menu+''.join(exercise(key,p,t,last) for t in items)+'</section>'
    project=f'''<section class="page" id="project" data-title="О проекте" hidden><div class="eyebrow">Паспорт проекта</div><h1>{e(p['name'])}</h1><p class="lead">От потребности пользователя к проверяемому результату.</p><div class="grid equal"><article class="card"><h2>Проблема</h2><p>{e(p['problem'])}</p></article><article class="card"><h2>Идея</h2><p>{e(p['idea'])}</p></article></div><article class="card section"><h2>Для кого создаём</h2>{ul(p['users'])}<h3>Сценарий</h3><p>{e(p['scenario'])}</p></article><article class="card section"><h2>Стек и его назначение</h2>{''.join(f'<div class="stack-row"><strong>{e(name)}</strong><p>{e(desc)}</p></div>' for name,desc in p['stack'])}</article><div class="section"><article class="card"><h2>Код учеников</h2><p>{e(p['student_scope'])}</p></article></div><div class="callout"><strong>Честная история разработки.</strong> Первый коммит руководителя — пустое приложение и настройки. Ученики создают функции в своих PR. Перенос готовой инфраструктуры оформляется с её происхождением и фактическим авторством.</div></section>'''
    architecture=f'''<section class="page" id="architecture" data-title="Данные и API" hidden><div class="eyebrow">Как связаны части</div><h1>Экран, код, данные и обмен</h1><p class="lead">Каждую возможность строим целиком: действие пользователя, обработка, сохранение и видимый результат.</p><article class="card"><h2>Основной путь данных</h2><div class="flow">{''.join(f'<span><b>{i+1}</b>{e(s)}</span>' for i,s in enumerate(p['flow']))}</div><p>{e(p['api_note'])}</p></article><article class="card section"><h2>Какие данные понадобятся</h2><p>{e(p['db_note'])}</p>{table(['Сущность','Смысл','Кто работает'],p['entities'])}</article><article class="card section"><h2>Обмен между компонентами</h2><a href="files/FullHeat.postman_collection.json" download>Сохранённые ответы FullHeat для Postman</a>{code(p['api_example'],'api-example')}<p>{e(p['api_caption'])}</p></article><article class="card section"><h2>Порядок реализации</h2><ol><li>Определяем действие пользователя и ожидаемый результат.</li><li>Договариваемся о данных и ошибках на маленьком примере.</li><li>Пишем элементы интерфейса и логику в связанных issues.</li><li>Подключаем сохранение и API, когда локальный сценарий понятен.</li><li>Проверяем весь путь вместе и фиксируем ограничения.</li></ol></article><div class="callout">{connection}</div></section>'''
    git_example=('<a class="btn primary" href="#lessons/2/pr">Пошаговая отправка PR и разбор отказа в main →</a>' if last>=2 else '')
    team=f'''<section class="page" id="team" data-title="Команда и Git" hidden><div class="eyebrow">Работаем вместе</div><h1>{project_title}</h1><p class="lead">Каждый пишет код, проверяет работу товарища и объясняет свою часть. Руководитель отвечает за направление и принимает результат.</p>{team_links}<div class="flow">{''.join(f'<span><b>{i+1}</b>{s}</span>' for i,s in enumerate(['Issue','Ветка','Код и проверка','PR','Review','Объединение']))}</div><div class="grid equal section"><article class="card"><h2>Первое командное задание</h2><p>Откройте <a href="#lessons/1/schema">общую задачу #10</a> и распределите работу. Подготовьте одну схему базы данных и прикрепите её одним комментарием от команды. Закройте задачу после разбора схемы. Коммиты и PR для этого задания не нужны.</p></article><article class="card"><h2>Как проверяем задачи с кодом</h2><ul><li>{'В PR указана роль и выполнены условия карточки.' if joint else 'Связана issue и выполнены её критерии.'}</li><li>Изменение можно запустить.</li><li>В PR описан способ проверки.</li><li>Замечания review разобраны.</li><li>Автор объясняет свой код.</li></ul></article></div><article class="card section"><h2>Шпаргалка для своей ветки</h2><p>{'Для занятия 03 сверь базовую ветку с инструкцией в своей карточке.' if joint else 'Для каждой задачи создай ветку от обновлённой main.'} Сохрани в ней свой файл, проверь изменения, сделай коммит и отправь ветку на GitHub. {'Открой PR в согласованную ветку.' if joint else 'Открой PR в main.'} Обязательное одобрение даёт руководитель @Vonagu3. После изменений кода нужно новое одобрение.</p><p>{git_example}</p><a href="https://www.irtuganov.pro/git-2107/" target="_blank" rel="noopener">Вернуться к Git-тренажёру</a></article><article class="card section"><h2>Содержательный review</h2><p>«Всё хорошо» недостаточно. Пример: «Проверил отмену действия: прежняя подпись осталась на месте. На узком окне текст обрезается — предлагаю перенос строки».</p><p>Не переключайте ветку поверх незакоммиченных изменений. Для чужого PR используйте чистую рабочую копию или отдельную папку проверки.</p></article><article class="card section"><h2>Репозиторий и доска</h2><div class="resources" data-repo-links></div><p class="small muted">Задачи, review и фактический статус разработки ведём в GitHub. Личные галочки портала не заменяют доску.</p><details><summary>Настроить ссылки в этом браузере</summary><div><form id="link-form"><div class="field"><label for="repo">Репозиторий GitHub</label><input id="repo" type="url"></div><div class="field"><label for="board">Доска GitHub Projects</label><input id="board" type="url"></div><button class="btn">Сохранить</button></form></div></details></article></section>'''
    research=f'''<section class="page" id="research" data-title="Исследование и защита" hidden><div class="eyebrow">Проверяем, а не предполагаем</div><h1>Как доказать полезность проекта</h1><p class="lead">{e(p['question'])}</p><article class="card"><h2>План исследования</h2>{ul(p['research'])}</article><article class="card section"><h2>Что записываем в каждом опыте</h2>{table(['Поле','Зачем'],[('Условия','Принтер, материал, источник, время, версия программы.'),('Гипотеза','Что проверяем и что будем сравнивать.'),('Наблюдения','Исходные данные и ссылки на файлы.'),('Результат','Измерения, ошибки и неудачные случаи.'),('Вывод','Что подтверждено и где проверка ещё нужна.')])}<div class="resources"><a class="btn" href="files/observation-template.md" download>Лист наблюдения</a></div></article><div class="callout">{e(p['limits'])}</div><div class="grid equal section"><article class="card"><h2>Материалы для защиты</h2><ul><li>Проблема и обоснование идеи.</li><li>Схема решения и собственный код.</li><li>История задач и PR.</li><li>Методика и результаты испытаний.</li><li>Ограничения и следующие шаги.</li></ul></article><article class="card"><h2>Вопросы каждому участнику</h2><ul><li>Что именно ты реализовал?</li><li>Почему выбрал такое поведение?</li><li>Как проверил свой код?</li><li>Какую ошибку обнаружил?</li><li>Что пока не удалось доказать?</li></ul></article></div></section>'''
    other=PROJECTS[p['other']]
    html=f'''<!doctype html>
<html lang="ru" data-project="{key}" data-repository="{e(p['repository'])}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(p['intro'])}"><title>{e(p['name'])} · проектная мастерская 2107</title><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css?v={style_version}"><script src="app.js?v={app_version}" defer></script></head><body><a class="skip" href="#overview">К содержанию</a><aside class="sidebar"><a class="brand" href="#overview"><span class="mark">{p['letter']}</span><span>{e(p['short'])}<small>Проектная мастерская 2107</small></span></a><p class="nav-label">ПРОЕКТ И ЗАНЯТИЯ</p><nav class="nav" aria-label="Основная навигация">{nav}</nav><div class="side-bottom"><a href="{other['url']}">{'Проект' if joint else 'Команда'} «{e(other['short'])}»</a><a href="https://www.irtuganov.pro/git-2107/" target="_blank" rel="noopener">Git-тренажёр</a><div class="side-note">Учимся создавать продукт<br>Декабрь 2026 — март 2027</div></div></aside><div class="shell"><header class="topbar"><span>Мастерская / <b id="breadcrumb">Обзор проекта</b></span><div class="actions"><span class="tag">7 класс</span><button class="btn" id="theme" aria-label="Переключить светлую и тёмную тему">Тема</button></div></header><main id="main">{overview}{lesson}{project}{architecture}{team}{research}<footer class="footer">{e(p['name'])} · учебный портал команды. Декабрь 2026 — март 2027.</footer></main></div><div class="toast" id="status" role="status" aria-live="polite"></div><noscript><p>Для переключения разделов включите JavaScript. <a href="files/lesson01-plan.md">Скачать план первого урока</a>.</p></noscript></body></html>'''
    (out/'index.html').write_text(html)
    color='#086e65' if key=='printwatch' else '#bd521c'
    (out/'favicon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="12" fill="{color}"/><text x="24" y="33" text-anchor="middle" fill="white" font-family="sans-serif" font-size="29">{p["letter"]}</text></svg>')
    if preview: return
    (project_dir/'README.md').write_text(f"""# {p['name']} · учебный портал

[Открыть занятия]({p['url']}#lessons) · [Репозиторий приложения]({p['repository']})

Материалы опубликованных встреч находятся в `source/curriculum.py`. Справочник проекта хранится в `source/content.py`, материалы для учащихся — в `source/materials/`. Личные отметки остаются в браузере.

Сборка из корня репозитория выполняется командой `python3 source/build.py --project {key} --output .`. Открыть локально можно через `docs/index.html`. На GitHub Pages используется папка docs в ветке main. Команда `./publish.sh "Описание изменения"` пересобирает сайт, создаёт коммит и отправляет его в main. Вся история репозитория публична. Не добавляйте имена, ответы, ключи или личные заметки.
""")
    publish=project_dir/'publish.sh'
    publish.write_text(f'''#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 source/build.py --project {key} --output .
node --check docs/app.js
git add -- docs source README.md .gitignore publish.sh
if ! git diff --cached --quiet; then
    git commit -m "${{1:-Обновить учебный портал}}"
fi
git push origin main
printf '%s\\n' 'Изменения отправлены. Статус публикации — в Actions репозитория.' '{p["url"]}'
''')
    publish.chmod(0o755)
    (project_dir/'.gitignore').write_text('__pycache__/\n*.pyc\n.DS_Store\n')
    if not destination:
        source=project_dir/'source'; (source/'shared').mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/'build.py',source/'build.py')
        public_source(source,key,items)
        for name in ('fullheat.js','fullheat.css'):
            target=source/'shared'/name
            if heat: shutil.copyfile(ROOT/'shared'/name,target)
            else: target.unlink(missing_ok=True)
        if not heat:
            for name in FULLHEAT_ASSETS: (source/'materials'/name).unlink(missing_ok=True)
        if last<2:
            for name in [worksheet,'A01.png','B10.png','C10.png']:
                (source/'materials'/name).unlink(missing_ok=True)
        for name in ('style.css','app.js'): shutil.copyfile(ROOT/'shared'/name,source/'shared'/name)
        if key=='printwatch':
            for name in ('frames.js','frames.css'):
                target=source/'shared'/name
                if last>=2: shutil.copyfile(ROOT/'shared'/name,target)
                else: target.unlink(missing_ok=True)
        if with_signals:
            (source/'shared'/'signals').mkdir(exist_ok=True)
            for name in SIGNAL_FILES:
                shutil.copyfile(SIGNALS/name,source/'shared'/'signals'/name)
            (source/'shared'/'lab').mkdir(exist_ok=True)
            for name in ['sql-wasm-inline.js','LICENSE-sql.js.txt']:
                shutil.copyfile(LAB/name,source/'shared'/'lab'/name)
        elif with_lab:
            if last>=3:
                for name in ('attempts.js','attempts.css'):
                    shutil.copyfile(ROOT/'shared'/name,source/'shared'/name)
            (source/'shared'/'lab').mkdir(exist_ok=True)
            for name in LAB_FILES:
                shutil.copyfile(LAB/name,source/'shared'/'lab'/name)
        elif (source/'shared'/'lab').exists():
            for name in LAB_FILES:
                (source/'shared'/'lab'/name).unlink(missing_ok=True)
        (source/'materials').mkdir(exist_ok=True)
        for name in files: shutil.copyfile(ROOT/'materials'/name,source/'materials'/name)
    print(key+': '+str(out/'index.html'))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',choices=[k for k,p in PROJECTS.items() if 'tasks' in p])
    parser.add_argument('--output')
    args=parser.parse_args()
    if args.output and not args.project: parser.error('--output requires --project')
    targets=[args.project] if args.project else [k for k,p in PROJECTS.items() if 'tasks' in p]
    for key in targets:
        build(key,PROJECTS[key],args.output)
