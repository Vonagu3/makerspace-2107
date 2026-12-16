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

def checks(items, group):
    # Старая отметка личного ответа не подтверждает сдачу командной схемы.
    def check_id(i):
        if group=="lesson2": return f"lesson2-code-{i}"
        return "lesson1-team-schema" if group=="lesson1" and i==3 else f"{group}-{i}"
    return '<div class="checks">'+''.join(f'<label class="check"><input type="checkbox" data-group="{group}" data-check="{check_id(i)}"><span>{e(t)}</span></label>' for i,t in enumerate(items))+'</div>'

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
        samples=[('A01',175),('B10',475),('C10',640)]
        options=''.join(f'<option>{name}</option>' for name,_ in samples)
        examples=''.join(f'<figure data-record="{name}" hidden><img src="files/{name}.png" width="252" height="448" alt="Архивный кадр {name}" loading="lazy"><figcaption>Сеанс {name[0]} · кадр {int(name[1:])} из 10 · ≈ {sec} с</figcaption></figure>' for name,sec in samples)
        lab=f'''<p>Сравни три кадра одной архивной печати. Выбери метку и запиши в черновик, на чём основан вывод. На первом и последнем кадрах проверь, куда должна вести стрелка.</p>
        <label>Кадр <select id="lab-choice">{options}</select></label>{examples}'''
        detail='<p>Выбери B10 через список. Три учебных сеанса A, B и C взяты из одной записи FullHeat. Попробуй «Не видно» и открой кадр снова. Путь к файлу SQLite есть в окне. Пять сигналов заданы для упражнения вручную.</p>'+query
    return f'''<article class="card section" id="l2-launch"><h2>Клонирование и запуск</h2>
    <p>Открой терминал в папке для проектов. Если репозиторий уже есть, сначала проверь git status. При чистой рабочей копии выполни git switch main и git pull --ff-only.</p>
    {code(item['clone'],'clone-2')}
    <div class="grid equal"><div><h3>Windows · PowerShell</h3>{code(WIN,'win-2')}</div>
    <div><h3>macOS или Linux</h3>{code(UNIX,'unix-2')}</div></div>
    <a href="{repo}#readme" target="_blank" rel="noopener">Инструкция в репозитории ↗</a>
    </article>
    <article class="card section"><h2>Где в базе лежат данные</h2>{detail}
    <a href="{repo}/blob/main/lesson/queries.sql">Все запросы SQL ↗</a></article>
    <article class="card section" id="l2-lab"><h2>Практика в браузере</h2>{lab}</article>
    <article class="card section"><h2>Первая функция · {e(p['language'])}</h2>
    <p>{e(p['example_note'])}</p>{code(p['example'],'example-2')}
    <p>Выбери одну задачу ниже. Начни с чистой ветки main. Для задачи № 11 используй <code>git switch -c feature/11-first</code>. Для другой задачи подставь её номер. В конце проверь <code>git diff</code> и сделай коммит со своим файлом.</p></article>'''

WIN='.\\run.bat --check\n.\\run.bat'
UNIX='./run.sh --check\n./run.sh'

def exercise(key, p, item, last):
    n=item['number']
    extras=''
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
        extras=coding_lab(key,p,item)+f'''<article class="card section" id="l2-draft">
        <h2>{e(item['draft_title'])}</h2><p>{e(item['draft_hint'])}</p>
        <div class="field"><label for="draft-2">Черновик для чата</label>
        <textarea id="draft-2" rows="8" data-draft="lesson2-code">{e(item['draft'])}</textarea></div>
        <div class="actions no-print"><button class="btn primary" data-copy="draft-2">Скопировать ответ</button></div>
        <p class="small muted" id="draft-status" role="status">Черновик остаётся в этом браузере. Вставь ответ в чат и отправь его сам.</p>
        <a href="{p['repository']}#readme" target="_blank" rel="noopener">Как запустить приложение ↗</a></article>'''
    links=''.join(f'<a class="btn" href="files/{file}" download>{e(label)}</a>' for file,label in downloads)
    if n==1:
        links+='<a class="btn" href="#lessons/1/schema">Командное ДЗ ↓</a>'
        links+=f'<a class="btn" href="{PRINT_VIDEO}" target="_blank" rel="noopener noreferrer">Видео печати ↗</a>'
        links+='<a class="btn" href="#lessons/1/comparison">Сравнение печатей ↓</a>'
    elif n==2:
        lab_link='Практика в браузере' if key=='makerspace' else 'Пример в браузере'
        links+=f'<a class="btn primary" href="#lessons/2/launch">Запуск ↓</a><a class="btn" href="#lessons/2/lab">{lab_link} ↓</a><a class="btn" href="#lessons/2/draft">Черновик ↓</a><a class="btn" href="{p["repository"]}/issues/{item["team_issue"]}" target="_blank" rel="noopener">Схема БД № 10 ↗</a>'
    files=f'<div class="resources">{links}<a class="btn" href="files/lesson{n:02}-plan.md" download>Задание • MD</a><button class="btn" data-print>Печать</button></div>'
    cards=''
    for i,(label,desc) in enumerate(item['roles'],1):
        task=p['tasks'][i-1]
        gh=ref=''
        if n==2:
            gh=f'<a href="{p["repository"]}/issues/{task["number"]}" target="_blank" rel="noopener">{task["issue"]} · Открыть задачу ↗</a>'
            ref=f'<p><code>{e(task["file"])}</code></p><p><code>{e(task["signature"])}</code></p><p>{e(task["doc_task"])}</p>'
        cards+=f'<article class="card task-card" id="l{n}-task-{i}"><span class="number">Участник {i}</span><h3>{e(label)}</h3><p>{e(desc)}</p>{ref}{gh}</article>'
    if cards:
        cards=f'<h2 class="section">Вклад каждого</h2><div class="grid three">{cards}</div>'
    back=f'<a href="#lessons/{n-1}">← Занятие {n-1:02}</a>' if n>1 else ''
    ahead=f'<a class="btn primary" href="#lessons/{n+1}">Занятие {n+1:02} →</a>' if n<last else ''
    steps=''.join('<li>'+e(x)+'</li>' for x in item['steps'])
    return f"""<div data-lesson="{n}" hidden>
    <div class="eyebrow">Занятие {n:02} · {item['mode']} · 90 минут</div>
    <h1>{e(item['title'])}</h1><p class="lead">{e(item['goal'])}</p>{files}
    <div class="callout">{e(item['theory'])}</div>
    <article class="card"><h2>Порядок работы</h2><ol>{steps}</ol></article>
{extras}
{cards}
    <div class="grid equal section">
    <article class="card" id="l{n}-checklist"><h2>Моя проверка</h2>{checks(item['checks'], f'lesson{n}')}<button class="btn" data-export="{n}">Скачать мои отметки</button></article>
    <article class="card"><h2>До следующей встречи</h2><p>{e(item['homework'])}</p><p class="small muted">Личные отметки остаются в этом браузере. Работу над приложением отслеживаем в GitHub.</p></article></div>
    <div class="section-title section">{back}{ahead}</div></div>"""

def lesson_md(key, p, item):
    n=item['number']
    lines=[f"# {p['short']} · {n:02} · {item['title']}",f"{item['mode']} · 90 минут",item['goal'],item['theory'],'## Практика']
    lines.extend(f'{i}. {s}' for i,s in enumerate(item['steps'],1))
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
        lines.extend(['## Запуск',item['clone'],'Windows · PowerShell',WIN,'macOS / Linux',UNIX,'## SQL',item['sample_sql']])
        if key=='makerspace':
            lines.extend([f"[Практика в браузере]({p['url']}#lessons/2/lab)",
                'Выполни запрос, измени количество у № 27 с 2 на 5 и верни 2. Сравни JSON с карточкой. Составь подписи для № 27 и № 29, выбери статусы и нажми «Проверить». Дополнительно посчитай заявки со статусом queued. У тренажёра отдельная база до перезагрузки страницы.'])
        lines.extend([f"[Схема БД № 10]({p['repository']}/issues/{item['team_issue']})",
                      '## '+item['draft_title'],item['draft_hint'],'```\n'+item['draft']+'\n```',
                      f"[Запуск приложения]({p['repository']}#readme)"])
    if n==2: lines.extend([p['repository']+'#readme','```\n'+p['example']+'\n```'])
    for i,(title,desc) in enumerate(item['roles'],1):
        lines.extend([f'### Участник {i} · {title}',desc])
        if n==2: lines.append(p['repository']+'/issues/'+str(p['tasks'][i-1]['number']))
    lines.extend(['## Проверь себя','\n'.join('- [ ] '+x for x in item['checks']),'## До следующей встречи',item['homework']])
    return '\n\n'.join(lines)+'\n'

def issue_text(t):
    return f"{t['issue']} · {t['title']}\n\nЦель: {t['instruction']}\nФайл: {t['file']}\nСигнатура: {t['signature']}\n\nДокументация: {t['doc']}\n{t['doc_task']}\n\nКритерии готовности:\n"+'\n'.join('- [ ] '+x for x in t['accept'])+'\n\nPR: связать issue, описать проверку, запросить review товарища.\n'

def public_source(source,key,items):
    """В публичный репозиторий попадает только выпущенная часть программы."""
    info = dict(PROJECTS[key])
    if len(items)<2:
        info.pop('example',None)
        info.pop('example_note',None)
        info['tasks']=[{name:task[name] for name in ('role','issue','doc')} for task in info['tasks']]
    other=info['other']
    meta={key:info,other:{k:PROJECTS[other][k] for k in ('short','url')}}
    def fmt(data):
        return pformat(data, width=120, sort_dicts=False)
    (source/'content.py').write_text('PROJECTS = '+fmt(meta)+'\n')
    (source/'curriculum.py').write_text(
        'from content import PROJECTS\n\nCASES = '+fmt(CASES)+'\n\n'
        'LESSONS = '+fmt(items)+'\n\n'
        'def released():\n    return len(LESSONS)\n\n'
        f'def program(key):\n    if key != {key!r}: raise ValueError(key)\n    return LESSONS\n')


def build(key,p,destination=None,*,preview=False):
    if preview and not destination:
        raise ValueError('Для предпросмотра нужна локальная папка')
    project_dir=Path(destination).resolve() if destination else ROOT/key
    out=project_dir/'docs'; (out/'files').mkdir(parents=True,exist_ok=True)
    (out/'.nojekyll').write_text('')
    for f in ('style.css','app.js'): shutil.copyfile(ROOT/'shared'/f,out/f)
    items=program(key) if preview else program(key)[:released()]
    last=len(items)
    with_lab=key=='makerspace' and last>=2
    if with_lab:
        engine=out/'sqlite.js'
        engine.write_text(engine_script())
        version=sha256(engine.read_bytes()).hexdigest()[:12]
        with (out/'app.js').open('a') as app:
            app.write('\n'+(LAB/'lab.js').read_text().replace('sqlite.js?v=BUILD_HASH','sqlite.js?v='+version))
        with (out/'style.css').open('a') as css:
            css.write('\n'+(LAB/'lab.css').read_text())
    else:
        (out/'sqlite.js').unlink(missing_ok=True)
    style_version=sha256((out/'style.css').read_bytes()).hexdigest()[:12]
    app_version=sha256((out/'app.js').read_bytes()).hexdigest()[:12]
    current=items[-1]
    worksheet='orders.pdf' if key=='makerspace' else 'visibility.pdf'
    files=['start.pdf','FullHeat.postman_collection.json','fullheat-comparison.png']
    if last>=2:
        files.append(worksheet)
        if key=='printwatch': files.extend(['A01.png','B10.png','C10.png'])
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
        issue_bundle='\n\n---\n\n'.join(issue_text(t) for t in p['tasks'])
        (out/'files'/'lesson02-issues.md').write_text('# Задачи занятия 02\n\n'+issue_bundle)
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
    issue_labels=[' · '+task['issue'] if last==2 else '' for task in p['tasks']]
    task_cards=''.join(f'<article class="card task-card"><span class="number">Участник {i}{issue_labels[i-1]}</span><h3>{e(title)}</h3><p>{e(desc)}</p><a href="#lessons/{last}/task-{i}">Открыть задание</a></article>' for i,(title,desc) in enumerate(current["roles"],1))
    if task_cards:
        task_cards=f'<div class="section-title section"><h2>Три вклада в общий результат</h2><a href="#team">Как работаем вместе</a></div><div class="grid three">{task_cards}</div>'
    milestone=''.join(f'<article class="milestone"><span class="number">{e(month)}</span><div><h3>{e(title)}</h3><p>{e(desc)}</p></div></article>' for month,title,desc in p['roadmap'])
    screen=(f'<div class="camera-window">Архив · 30 кадров</div>' if key=='printwatch' else f'<strong>{e(p["screen_title"])}</strong><div class="wire">{e(p["screen_empty"])}</div>')
    overview=f'''<section class="page" id="overview" data-title="Обзор проекта"><div class="hero"><div class="hero-grid"><div><div class="eyebrow">Проектная мастерская · 7 класс</div><h1>{e(p['hero'])}</h1><p class="lead">{e(p['intro'])}</p><div class="tags"><span class="tag">3 участника</span><span class="tag">2 × 90 минут в неделю</span><span class="tag">Декабрь — март</span></div><a class="btn primary" href="#lessons">Открыть занятие {last:02}</a></div><div><div class="mini-app"><div class="mini-top"><span>{e(p['screen_title'])}</span><span class="mono">01</span></div><div class="mini-main">{screen}<p class="mini-caption">{e(p['screen_hint'])}</p></div></div><p class="mini-caption">Учебный макет первого экрана</p></div></div></div>
<div class="grid two section"><article class="card"><span class="eyebrow">Занятие {last:02}</span><h2>{e(current["title"])}</h2><p>{e(current['goal'])}</p><div class="tags"><span class="tag">{current["mode"]} · 90 минут</span></div><a href="#lessons">План, практика и проверка</a></article><article class="card accent"><h2>Мой прогресс</h2><p class="small">Отметьте выполненное на странице занятия.</p><progress data-progress aria-label="Личные шаги курса"></progress><p data-progress-text class="small"></p><p class="small muted">Личные отметки сохраняются в этом браузере. Статус разработки ведём в GitHub.</p><a href="#lessons/{last}/checklist">Открыть чек-лист</a></article></div>
{task_cards}<div class="section-title section"><h2>Маршрут до защиты</h2><span class="small muted">Ориентир, не отчёт о готовности</span></div><div class="timeline">{milestone}</div><div class="card section"><h2>Рабочее пространство команды</h2><div class="resources" data-repo-links></div></div></section>'''
    tabs=''.join(f'<a href="#lessons/{n}" data-tab="{n}"><span>{n:02} · {t["mode"]}</span>{e(t["title"])}</a>' for n,t in enumerate(items,1))
    menu=f'<nav class="sessions no-print" aria-label="Программа встреч">{tabs}</nav>' if last>1 else ''
    lesson='<section class="page" id="lessons" data-title="Занятия" hidden>'+menu+''.join(exercise(key,p,t,last) for t in items)+'</section>'
    project=f'''<section class="page" id="project" data-title="О проекте" hidden><div class="eyebrow">Паспорт проекта</div><h1>{e(p['name'])}</h1><p class="lead">От потребности пользователя к проверяемому результату.</p><div class="grid equal"><article class="card"><h2>Проблема</h2><p>{e(p['problem'])}</p></article><article class="card"><h2>Идея</h2><p>{e(p['idea'])}</p></article></div><article class="card section"><h2>Для кого создаём</h2>{ul(p['users'])}<h3>Сценарий</h3><p>{e(p['scenario'])}</p></article><article class="card section"><h2>Стек и его назначение</h2>{''.join(f'<div class="stack-row"><strong>{e(name)}</strong><p>{e(desc)}</p></div>' for name,desc in p['stack'])}</article><div class="section"><article class="card"><h2>Код учеников</h2><p>{e(p['student_scope'])}</p></article></div><div class="callout"><strong>Честная история разработки.</strong> Первый коммит руководителя — пустое приложение и настройки. Ученики создают функции в своих PR. Перенос готовой инфраструктуры оформляется с её происхождением и фактическим авторством.</div></section>'''
    architecture=f'''<section class="page" id="architecture" data-title="Данные и API" hidden><div class="eyebrow">Как связаны части</div><h1>Экран, код, данные и обмен</h1><p class="lead">Каждую возможность строим целиком: действие пользователя, обработка, сохранение и видимый результат.</p><article class="card"><h2>Основной путь данных</h2><div class="flow">{''.join(f'<span><b>{i+1}</b>{e(s)}</span>' for i,s in enumerate(p['flow']))}</div><p>{e(p['api_note'])}</p></article><article class="card section"><h2>Какие данные понадобятся</h2><p>{e(p['db_note'])}</p>{table(['Сущность','Смысл','Кто работает'],p['entities'])}</article><article class="card section"><h2>Обмен между компонентами</h2><a href="files/FullHeat.postman_collection.json" download>Сохранённые ответы FullHeat для Postman</a>{code(p['api_example'],'api-example')}<p>{e(p['api_caption'])}</p></article><article class="card section"><h2>Порядок реализации</h2><ol><li>Определяем действие пользователя и ожидаемый результат.</li><li>Договариваемся о данных и ошибках на маленьком примере.</li><li>Пишем элементы интерфейса и логику в связанных issues.</li><li>Подключаем сохранение и API, когда локальный сценарий понятен.</li><li>Проверяем весь путь вместе и фиксируем ограничения.</li></ol></article><div class="callout"><strong>Совместная задача двух команд:</strong> Видеоконтроль передаёт тревогу, Мейкерспейс показывает доказательство и решение руководителя. У каждой команды свой репозиторий; общая задача связывает issues обеих команд.</div></section>'''
    git_example='git status\ngit switch main\ngit pull --ff-only\ngit switch -c feature/my-task\n# Напишите и проверьте свою часть\ngit add путь/к/своему/файлу\ngit diff --cached\ngit commit -m "Добавить функцию и её проверку"\ngit push -u origin feature/my-task'
    team=f'''<section class="page" id="team" data-title="Команда и Git" hidden><div class="eyebrow">Работаем вместе</div><h1>Одна команда, три автора</h1><p class="lead">Каждый пишет код, проверяет работу товарища и объясняет свою часть. Руководитель отвечает за направление и принимает результат.</p><div class="flow">{''.join(f'<span><b>{i+1}</b>{s}</span>' for i,s in enumerate(['Issue','Ветка','Код и проверка','PR','Review','Объединение']))}</div><div class="grid equal section"><article class="card"><h2>Первое командное задание</h2><p>Откройте <a href="#lessons/1/schema">общую задачу #10</a> и распределите работу. Подготовьте одну схему базы данных и прикрепите её одним комментарием от команды. Закройте задачу после очного разбора. Коммиты и PR для этого задания не нужны.</p></article><article class="card"><h2>Как проверяем задачи с кодом</h2><ul><li>Связана issue и выполнены её критерии.</li><li>Изменение можно запустить.</li><li>В PR описан способ проверки.</li><li>Замечания review разобраны.</li><li>Автор объясняет свой код.</li></ul></article></div><article class="card section"><h2>Шпаргалка для своей ветки</h2><p>Перед переключением ветки сохраните собственную работу. Подставьте имя своей ветки и путь к своему файлу. Команды выполняются в новом учебном репозитории.</p>{code(git_example,'git-example')}<a href="https://www.irtuganov.pro/git-2107/" target="_blank" rel="noopener">Вернуться к Git-тренажёру</a></article><article class="card section"><h2>Содержательный review</h2><p>«Всё хорошо» недостаточно. Пример: «Проверил отмену действия: прежняя подпись осталась на месте. На узком окне текст обрезается — предлагаю перенос строки».</p><p>Не переключайте ветку поверх незакоммиченных изменений. Для чужого PR используйте чистую рабочую копию или отдельную папку проверки.</p></article><article class="card section"><h2>Репозиторий и доска</h2><div class="resources" data-repo-links></div><p class="small muted">Задачи, review и фактический статус разработки ведём в GitHub. Личные галочки портала не заменяют доску.</p><details><summary>Настроить ссылки в этом браузере</summary><div><form id="link-form"><div class="field"><label for="repo">Репозиторий GitHub</label><input id="repo" type="url"></div><div class="field"><label for="board">Доска GitHub Projects</label><input id="board" type="url"></div><button class="btn">Сохранить</button></form></div></details></article></section>'''
    research=f'''<section class="page" id="research" data-title="Исследование и защита" hidden><div class="eyebrow">Проверяем, а не предполагаем</div><h1>Как доказать полезность проекта</h1><p class="lead">{e(p['question'])}</p><article class="card"><h2>План исследования</h2>{ul(p['research'])}</article><article class="card section"><h2>Что записываем в каждом опыте</h2>{table(['Поле','Зачем'],[('Условия','Принтер, материал, источник, время, версия программы.'),('Гипотеза','Что проверяем и что будем сравнивать.'),('Наблюдения','Исходные данные и ссылки на файлы.'),('Результат','Измерения, ошибки и неудачные случаи.'),('Вывод','Что подтверждено и где проверка ещё нужна.')])}<div class="resources"><a class="btn" href="files/observation-template.md" download>Лист наблюдения</a></div></article><div class="callout">{e(p['limits'])}</div><div class="grid equal section"><article class="card"><h2>Материалы для защиты</h2><ul><li>Проблема и обоснование идеи.</li><li>Схема решения и собственный код.</li><li>История задач и PR.</li><li>Методика и результаты испытаний.</li><li>Ограничения и следующие шаги.</li></ul></article><article class="card"><h2>Вопросы каждому участнику</h2><ul><li>Что именно ты реализовал?</li><li>Почему выбрал такое поведение?</li><li>Как проверил свой код?</li><li>Какую ошибку обнаружил?</li><li>Что пока не удалось доказать?</li></ul></article></div></section>'''
    other=PROJECTS[p['other']]
    html=f'''<!doctype html>
<html lang="ru" data-project="{key}" data-repository="{e(p['repository'])}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(p['intro'])}"><title>{e(p['name'])} · проектная мастерская 2107</title><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css?v={style_version}"><script src="app.js?v={app_version}" defer></script></head><body><a class="skip" href="#overview">К содержанию</a><aside class="sidebar"><a class="brand" href="#overview"><span class="mark">{p['letter']}</span><span>{e(p['short'])}<small>Проектная мастерская 2107</small></span></a><p class="nav-label">ПРОЕКТ И ЗАНЯТИЯ</p><nav class="nav" aria-label="Основная навигация">{nav}</nav><div class="side-bottom"><a href="{other['url']}">Команда «{e(other['short'])}»</a><a href="https://www.irtuganov.pro/git-2107/" target="_blank" rel="noopener">Git-тренажёр</a><div class="side-note">Учимся создавать продукт<br>Декабрь 2026 — март 2027</div></div></aside><div class="shell"><header class="topbar"><span>Мастерская / <b id="breadcrumb">Обзор проекта</b></span><div class="actions"><span class="tag">7 класс</span><button class="btn" id="theme" aria-label="Переключить светлую и тёмную тему">Тема</button></div></header><main id="main">{overview}{lesson}{project}{architecture}{team}{research}<footer class="footer">{e(p['name'])} · учебный портал команды. Декабрь 2026 — март 2027.</footer></main></div><div class="toast" id="status" role="status" aria-live="polite"></div><noscript><p>Для переключения разделов включите JavaScript. <a href="files/lesson01-plan.md">Скачать план первого урока</a>.</p></noscript></body></html>'''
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
        if last<2:
            for name in [worksheet,'A01.png','B10.png','C10.png']:
                (source/'materials'/name).unlink(missing_ok=True)
        for name in ('style.css','app.js'): shutil.copyfile(ROOT/'shared'/name,source/'shared'/name)
        if with_lab:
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
