#!/usr/bin/env python3
"""Сборка статических порталов без внешних зависимостей."""
from html import escape as e
from hashlib import sha256
from pathlib import Path
import json
import shutil
from content import PROJECTS, TIMELINE, COMMON_PREP, STUDENT_CHECKS

ROOT = Path(__file__).resolve().parent
NAV = [('overview','Обзор'),('lessons','Занятия'),('project','О проекте'),('architecture','Данные и API'),('team','Команда и Git'),('research','Исследование'),('teacher','Руководителю')]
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

def table(headers, rows, timing=False):
    head=''.join('<th scope="col">'+e(x)+'</th>' for x in headers)
    body=''.join('<tr>'+''.join(f'<td class="{"time" if timing and i==0 else ""}">{e(x)}</td>' for i,x in enumerate(row))+'</tr>' for row in rows)
    return f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def code(text, ident):
    return f'<div class="actions no-print"><button class="btn" data-copy="{ident}">Скопировать пример</button></div><pre><code id="{ident}">{e(text)}</code></pre>'

def checks(items, group):
    return '<div class="checks">'+''.join(f'<label class="check"><input type="checkbox" data-group="{group}" data-check="{group}-{i}"><span>{e(t)}</span></label>' for i,t in enumerate(items))+'</div>'

def lesson_md(p):
    rows='\n'.join('| '+' | '.join(row)+' |' for row in TIMELINE)
    tasks='\n\n'.join(f"### {t['issue']} {t['title']}\n\nФайл: `{t['file']}`. Сигнатура: `{t['signature']}`.\n\n{t['instruction']}\n\nВ `{t['doc']}`: {t['doc_task']}\n\nПриёмка:\n\n"+'\n'.join('- '+x for x in t['accept']) for t in p['tasks'])
    return f'''# Первое занятие проекта {p['name']}

Онлайн, 90 минут с перерывом. Три ученика 7 класса в команде; обе команды работают одновременно с одним руководителем. Предварительная установка инструментов завершается до занятия. Знакомы с Git, SQL, Supabase и основами HTTP; {p['language']} объясняется на небольшом примере прямо на уроке.

{p['lesson_result']}

## Подготовка руководителя

'''+ '\n'.join('- '+x for x in COMMON_PREP) + f'''

{p['setup']}

Учебный репозиторий приложения: {p["repository"]}. Перед занятием проверьте доступ и задачи в его разделе Issues. Стартовый коммит содержит пустое окно. Предметные элементы появляются в PR учеников, объединение — в отдельном PR руководителя. Точное расположение трёх новых файлов указывается в issues после подготовки заготовки.

## Обсуждение проекта

{p['problem']}

Предложение решения: {p['idea']}

Вопросы команде:

''' + '\n'.join('- '+x for x in p['questions']) + f'''

Сценарий для обсуждения: {p['scenario']}

## План на 90 минут

| Время | Работа | Действия | Результат |
|---|---|---|---|
{rows}

Это один общий тайминг для двух команд, а не два последовательных урока. В командной практике руководитель проверяет обе группы. К 70-й минуте важнее небольшой понятный PR, чем объём кода. Незавершённое или непроверенное изменение остаётся в Review.

## Практика трёх участников

{tasks}

## Короткое объяснение языка

```{p['language'].lower()}
{p['example']}
```

{p['example_note']}

Объединение выполняет руководитель после принятия компонентов, с нужными импортами в выбранном пакете:

```{p['language'].lower()}
{p['integration']}
```

## Работа с Git

Каждый получает свою issue и ветку. Review по кругу: участник 1 проверяет 2, 2 проверяет 3, 3 проверяет 1. В PR указаны issue, результат и способ проверки. Reviewer смотрит код, проверяет критерии и оставляет конкретный комментарий. Руководитель завершает review и принимает только проверенные изменения. Для проверки чужой ветки сначала сохранить собственную работу и убедиться, что рабочее дерево чистое. Секреты и локальные окружения в PR не входят.

## Приёмка

{p['done']}

Минимум для каждого: свой код, открытый PR с проверкой, review товарища и объяснение функции. Наличие открытого PR не означает готовность main. Если объединение не завершилось, честно фиксируем эту задачу перед следующим занятием.

Выходное задание:

''' + '\n'.join('- '+x for x in p['exit']) + f'''

## Самостоятельная работа

''' + '\n'.join('- '+x for x in p['homework']) + f'''

Всего около 50 минут. Подготовка окружения тоже входит в недельные 1–2 часа самостоятельной работы; если установка потребовала больше времени, сократить домашнюю часть.

## Если что-то пошло не по плану

Проблему установки решаем не дольше пяти минут общего времени. Ученик продолжает в паре на исправном компьютере, пишет и объясняет свою часть; индивидуальный запуск остаётся отдельной задачей. При недоступном GitHub сохраняем локальные коммиты и проводим устное review, затем открываем PR после восстановления доступа. Не обозначаем это как выполненный полный цикл PR. Быстрой команде предлагаем проверить узкое окно и улучшить формулировки; подключение облака и модели в урок не добавляем.

## Следующее очное занятие

{p['next']}
'''

def issue_text(t):
    return f"{t['issue']} · {t['title']}\n\nЦель: {t['instruction']}\nФайл: {t['file']}\nСигнатура: {t['signature']}\n\nДокументация: {t['doc']}\n{t['doc_task']}\n\nКритерии готовности:\n"+'\n'.join('- [ ] '+x for x in t['accept'])+'\n\nPR: связать issue, описать проверку, запросить review товарища.\n'

def build(key,p,destination=None):
    project_dir=Path(destination).resolve() if destination else ROOT/key
    out=project_dir/'docs'; (out/'files').mkdir(parents=True,exist_ok=True)
    (out/'.nojekyll').write_text('')
    for f in ('style.css','app.js'): shutil.copyfile(ROOT/'shared'/f,out/f)
    style_version=sha256((out/'style.css').read_bytes()).hexdigest()[:12]
    app_version=sha256((out/'app.js').read_bytes()).hexdigest()[:12]
    (out/'files'/'lesson01-plan.md').write_text(lesson_md(p))
    issue_bundle='\n\n---\n\n'.join(issue_text(t) for t in p['tasks'])
    (out/'files'/'lesson01-issues.md').write_text('# Задачи первого занятия\n\nЭто шаблоны для создания issues в учебном репозитории.\n\n'+issue_bundle)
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
    task_cards=''.join(f'<article class="card task-card"><span class="number">{e(t["role"])} · {e(t["issue"])}</span><h3>{e(t["title"])}</h3><p>{e(t["instruction"])}</p><a href="#lessons/task-{i}">Открыть задание</a></article>' for i,t in enumerate(p['tasks']))
    task_detail=''.join(f'''<article class="card section" id="task-{i}"><span class="number">{e(t['role'])} · {e(t['issue'])}</span><h2>{e(t['title'])}</h2><p>{e(t['instruction'])}</p><p><strong>Новый файл:</strong> <code>{e(t['file'])}</code>. Папку и импорты руководитель укажет в issue.</p><pre><code>{e(t['signature'])}</code></pre><p>В <code>{e(t['doc'])}</code>: {e(t['doc_task'])}</p><h3>Как проверить</h3>{ul(t['accept'])}<details><summary>Текст для issue<small>Скопируйте при подготовке репозитория</small></summary><div>{code(issue_text(t),'issue-'+str(i))}</div></details></article>''' for i,t in enumerate(p['tasks']))
    milestone=''.join(f'<article class="milestone"><span class="number">{e(month)}</span><div><h3>{e(title)}</h3><p>{e(desc)}</p></div></article>' for month,title,desc in p['roadmap'])
    later=''.join(f'<details><summary>{e(n)} · {e(title)}<small>Следующий этап · краткий план</small></summary><div><p>{e(desc)}</p><p class="muted">Подробная практика будет уточнена после первого занятия с учётом темпа команды.</p></div></details>' for n,title,desc in p['later_lessons'])
    screen=(f'<div class="camera-window">Нет кадра</div>' if key=='printwatch' else f'<strong>{e(p["screen_title"])}</strong><div class="wire">{e(p["screen_empty"])}</div>')
    overview=f'''<section class="page" id="overview" data-title="Обзор проекта"><div class="hero"><div class="hero-grid"><div><div class="eyebrow">Проектная мастерская · 7 класс</div><h1>{e(p['hero'])}</h1><p class="lead">{e(p['intro'])}</p><div class="tags"><span class="tag">3 участника</span><span class="tag">2 × 90 минут в неделю</span><span class="tag">Декабрь — март</span></div><a class="btn primary" href="#lessons">Открыть первое занятие</a></div><div><div class="mini-app"><div class="mini-top"><span>{e(p['screen_title'])}</span><span class="mono">01</span></div><div class="mini-main">{screen}<p class="mini-caption">{e(p['screen_hint'])}</p></div></div><p class="mini-caption">Учебный макет первого экрана</p></div></div></div>
<div class="grid two section"><article class="card"><span class="eyebrow">Ближайшая встреча</span><h2>Первый шаг команды</h2><p>{e(p['lesson_result'])}</p><div class="tags"><span class="tag">Онлайн · 90 минут</span><span class="tag">Сначала пустое окно</span></div><a href="#lessons">План, практика и проверка</a></article><article class="card accent"><h2>Моя готовность к следующему шагу</h2><p class="small">Отметьте выполненное на странице занятия.</p><progress data-progress aria-label="Личные шаги первого занятия"></progress><p data-progress-text class="small"></p><p class="small muted">Личные отметки сохраняются в этом браузере. Статус разработки ведём в GitHub.</p><a href="#lessons/checklist">Открыть чек-лист</a></article></div>
<div class="section-title section"><h2>Три вклада в общий результат</h2><a href="#team">Как работаем вместе</a></div><div class="grid three">{task_cards}</div><div class="section-title section"><h2>Маршрут до защиты</h2><span class="small muted">Ориентир, не отчёт о готовности</span></div><div class="timeline">{milestone}</div><div class="card section"><h2>Рабочее пространство команды</h2><div class="resources" data-repo-links></div></div></section>'''
    lesson=f'''<section class="page" id="lessons" data-title="Занятия" hidden><div class="lesson-head"><div><div class="eyebrow">Занятие 01 · онлайн · 90 минут</div><h1>{e(p['lesson_title'])}</h1></div><div class="actions no-print"><button class="btn" data-print>Печать</button><a class="btn" href="files/lesson01-plan.md" download>Скачать план</a></div></div><p class="lead">{e(p['lesson_result'])}</p><nav class="contents" aria-label="Разделы первого занятия"><a href="#lessons/discussion">Обсуждение</a><a href="#lessons/schedule">Ход занятия</a><a href="#lessons/practice">Практика</a><a href="#lessons/checklist">Что сдаём</a><a href="#lessons/homework">Домашняя работа</a></nav>
<div class="callout"><strong>До встречи:</strong> инструменты уже установлены, доступ к учебному репозиторию проверен. На занятии запускаем пустое окно и создаём первые небольшие элементы. <a href="#teacher">Подготовка руководителя</a>.</div>
<article class="card" id="discussion"><h2>Начинаем с проблемы</h2><p>{e(p['problem'])}</p>{ul(p['questions'])}<h3>Один сценарий для обсуждения</h3><p>{e(p['scenario'])}</p><p class="muted small">Это рабочая гипотеза. На очной встрече проверим её наблюдениями и уточним вместе.</p></article>
<article class="card section" id="schedule"><h2>Ход занятия</h2><p class="muted">Один руководитель и две команды одновременно. Общие объяснения чередуются с работой в командах.</p>{table(['Минуты','Шаг','Что делаем','Результат'],TIMELINE,True)}</article>
<article class="card section" id="practice"><h2>Перед самостоятельной работой</h2><p>{e(p['example_note'])}</p>{code(p['example'],'language-example')}<p class="small muted">Пример объясняет конструкцию языка. Собственный компонент напишите по своей задаче ниже.</p></article>{task_detail}
<article class="card section" id="checklist"><h2>Что должно получиться</h2><p>{e(p['done'])}</p>{checks(STUDENT_CHECKS,'student')}<div class="actions no-print"><button class="btn" data-export>Скачать мои отметки</button><a class="btn" href="files/lesson01-issues.md" download>Скачать задания</a></div><p class="small muted">Эти галочки — личная самопроверка в текущем браузере. PR принимается после review и проверки запуска.</p></article>
<div class="grid equal section"><article class="card" id="homework"><h2>Самостоятельно · около 50 минут</h2>{ul(p['homework'])}<p class="small muted">Установка инструментов тоже входит в недельные 1–2 часа. Если она заняла много времени, согласуйте сокращённую домашнюю работу.</p></article><article class="card"><h2>Следующая встреча · очно</h2><p>{e(p['next'])}</p><a href="files/observation-template.md" download>Скачать лист наблюдения</a></article></div><div class="section"><h2>Следующие занятия</h2>{later}</div></section>'''
    project=f'''<section class="page" id="project" data-title="О проекте" hidden><div class="eyebrow">Паспорт проекта</div><h1>{e(p['name'])}</h1><p class="lead">От потребности пользователя к проверяемому результату.</p><div class="grid equal"><article class="card"><h2>Проблема</h2><p>{e(p['problem'])}</p></article><article class="card"><h2>Идея</h2><p>{e(p['idea'])}</p></article></div><article class="card section"><h2>Для кого создаём</h2>{ul(p['users'])}<h3>Сценарий</h3><p>{e(p['scenario'])}</p></article><article class="card section"><h2>Стек и его назначение</h2>{''.join(f'<div class="stack-row"><strong>{e(name)}</strong><p>{e(desc)}</p></div>' for name,desc in p['stack'])}</article><div class="grid equal section"><article class="card"><h2>Код учеников</h2><p>{e(p['student_scope'])}</p></article><article class="card"><h2>Работа руководителя</h2><p>{e(p['mentor_scope'])}</p></article></div><div class="callout"><strong>Честная история разработки.</strong> Первый коммит руководителя — пустое приложение и настройки. Ученики создают функции в своих PR. Перенос готовой инфраструктуры оформляется с её происхождением и фактическим авторством.</div></section>'''
    architecture=f'''<section class="page" id="architecture" data-title="Данные и API" hidden><div class="eyebrow">Как связаны части</div><h1>Экран, код, данные и обмен</h1><p class="lead">Каждую возможность строим целиком: действие пользователя, обработка, сохранение и видимый результат.</p><article class="card"><h2>Основной путь данных</h2><div class="flow">{''.join(f'<span><b>{i+1}</b>{e(s)}</span>' for i,s in enumerate(p['flow']))}</div><p>{e(p['api_note'])}</p></article><article class="card section"><h2>Какие данные понадобятся</h2><p>{e(p['db_note'])}</p>{table(['Сущность','Смысл','Кто работает'],p['entities'])}</article><article class="card section"><h2>Обмен между компонентами</h2>{code(p['api_example'],'api-example')}<p>{e(p['api_caption'])}</p></article><article class="card section"><h2>Порядок реализации</h2><ol><li>Определяем действие пользователя и ожидаемый результат.</li><li>Договариваемся о данных и ошибках на маленьком примере.</li><li>Пишем элементы интерфейса и логику в связанных issues.</li><li>Подключаем сохранение и API, когда локальный сценарий понятен.</li><li>Проверяем весь путь вместе и фиксируем ограничения.</li></ol></article><div class="callout"><strong>Совместная задача двух команд:</strong> Видеоконтроль передаёт тревогу, Мейкерспейс показывает доказательство и решение руководителя. У каждой команды свой репозиторий; общая задача связывает issues обеих команд.</div></section>'''
    git_example='git status\ngit switch main\ngit pull --ff-only\ngit switch -c feature/lesson01-my-task\n# Напишите и проверьте свою часть\ngit add путь/к/своему/файлу\ngit diff --cached\ngit commit -m "Добавить элемент первого экрана"\ngit push -u origin feature/lesson01-my-task'
    team=f'''<section class="page" id="team" data-title="Команда и Git" hidden><div class="eyebrow">Работаем вместе</div><h1>Одна команда, три автора</h1><p class="lead">Каждый пишет код, проверяет работу товарища и объясняет свою часть. Руководитель отвечает за направление и принимает результат.</p><div class="flow">{''.join(f'<span><b>{i+1}</b>{s}</span>' for i,s in enumerate(['Issue','Ветка','Код и проверка','PR','Review','Объединение']))}</div><div class="grid equal section"><article class="card"><h2>Первое распределение</h2><p>Три задачи занятия назначаются трём участникам.</p><ul><li>Участник 1 проверяет участника 2.</li><li>Участник 2 проверяет участника 3.</li><li>Участник 3 проверяет участника 1.</li></ul><p>На следующем занятии задачи меняются. Роль «только документация» на весь проект не закрепляем.</p></article><article class="card"><h2>Готово означает проверено</h2><ul><li>Связана issue и выполнены её критерии.</li><li>Изменение можно запустить.</li><li>В PR описан способ проверки.</li><li>Замечания review разобраны.</li><li>Автор объясняет свой код.</li></ul></article></div><article class="card section"><h2>Шпаргалка для своей ветки</h2><p>Перед переключением ветки сохраните собственную работу. Подставьте имя своей ветки и путь к своему файлу. Команды выполняются в новом учебном репозитории.</p>{code(git_example,'git-example')}<a href="https://www.irtuganov.pro/git-2107/" target="_blank" rel="noopener">Вернуться к Git-тренажёру</a></article><article class="card section"><h2>Содержательный review</h2><p>«Всё хорошо» недостаточно. Пример: «Проверил отмену действия: прежняя подпись осталась на месте. На узком окне текст обрезается — предлагаю перенос строки».</p><p>Не переключайте ветку поверх незакоммиченных изменений. Для чужого PR используйте чистую рабочую копию или отдельную папку проверки.</p></article><article class="card section"><h2>Репозиторий и доска</h2><div class="resources" data-repo-links></div><p class="small muted">Задачи, review и фактический статус разработки ведём в GitHub. Личные галочки портала не заменяют доску.</p></article></section>'''
    research=f'''<section class="page" id="research" data-title="Исследование и защита" hidden><div class="eyebrow">Проверяем, а не предполагаем</div><h1>Как доказать полезность проекта</h1><p class="lead">{e(p['question'])}</p><article class="card"><h2>План исследования</h2>{ul(p['research'])}</article><article class="card section"><h2>Что записываем в каждом опыте</h2>{table(['Поле','Зачем'],[('Условия','Принтер, материал, источник, время, версия программы.'),('Гипотеза','Что проверяем и что будем сравнивать.'),('Наблюдения','Исходные данные и ссылки на файлы.'),('Результат','Измерения, ошибки и неудачные случаи.'),('Вывод','Что подтверждено и где проверка ещё нужна.')])}<div class="resources"><a class="btn" href="files/observation-template.md" download>Лист наблюдения</a></div></article><div class="callout">{e(p['limits'])}</div><div class="grid equal section"><article class="card"><h2>Материалы для защиты</h2><ul><li>Проблема и обоснование идеи.</li><li>Схема решения и собственный код.</li><li>История задач и PR.</li><li>Методика и результаты испытаний.</li><li>Ограничения и следующие шаги.</li></ul></article><article class="card"><h2>Вопросы каждому участнику</h2><ul><li>Что именно ты реализовал?</li><li>Почему выбрал такое поведение?</li><li>Как проверил свой код?</li><li>Какую ошибку обнаружил?</li><li>Что пока не удалось доказать?</li></ul></article></div></section>'''
    teacher=f'''<section class="page" id="teacher" data-title="Материалы руководителя" hidden><div class="eyebrow">Руководитель и тимлид</div><h1>Подготовить первую встречу</h1><p class="lead">Две команды работают в одном 90-минутном занятии. Инструменты и доступы проверяем заранее, чтобы на встрече осталось время на обсуждение и первый код.</p><div class="resources"><a class="btn primary" href="files/lesson01-plan.md" download>План руководителя</a><a class="btn" href="files/lesson01-issues.md" download>Три шаблона issues</a><button class="btn" data-print>Печать раздела</button></div><p class="small muted">Это методический раздел, доступный всем посетителям портала. Индивидуальные оценки и приватные данные здесь не размещаем.</p><article class="card section"><h2>До занятия</h2>{checks(COMMON_PREP,'teacher')}<div class="callout">{e(p['setup'])}</div><p>Проверьте правила PR на используемом GitHub-тарифе. Если серверное ограничение недоступно, договорённость команды должна быть явно обозначена, а не представлена как включённая защита.</p></article><article class="card section"><h2>Тайминг для двух команд</h2>{table(['Минуты','Этап','Работа руководителя','Ожидаемый результат'],TIMELINE,True)}</article><article class="card section"><h2>Объединение первого экрана</h2><p>Каждый ученик создаёт отдельный файл. После review руководитель своим небольшим PR импортирует и вызывает три компонента в основном окне.</p>{code(p['integration'],'integration-example')}<p>Пакет, импорты и контейнер задаются выбранной заготовкой. Этот фрагмент показывает соединение компонентов, а не готовый файл приложения.</p></article><div class="grid equal section"><article class="card"><h2>Вопросы перед завершением</h2>{ul(p['exit'])}</article><article class="card"><h2>Если команда не успевает</h2><p>Проблему установки решаем не дольше пяти минут общего времени, затем работаем в паре. Сохраняем авторство и отдельную задачу на индивидуальный запуск.</p><p>Непроверенный PR остаётся в Review. При отсутствии GitHub сохраняем локальные коммиты и открываем PR после восстановления доступа.</p></article></div><article class="card section"><h2>Ссылки команды</h2><p class="small muted">Ссылки ниже сохраняются только в вашем браузере. Для одинаковых ссылок у всех участников их нужно включить в следующую публикацию портала.</p><form id="link-form"><div class="field"><label for="repo">Учебный репозиторий GitHub</label><input id="repo" type="url" placeholder="https://github.com/команда/проект"></div><div class="field"><label for="board">Доска GitHub Projects</label><input id="board" type="url" placeholder="https://github.com/orgs/команда/projects/1"></div><button class="btn" type="submit">Сохранить ссылки</button></form></article><article class="card section"><h2>Мои заметки к занятию</h2><div class="field"><label for="notes">Что уточнить и подготовить</label><textarea id="notes" placeholder="Например: проверить запуск у третьего участника до встречи"></textarea></div><p class="small muted">Заметки остаются в текущем браузере. На общем компьютере их может прочитать следующий пользователь.</p><button class="btn" id="export-notes">Скачать заметку</button></article></section>'''
    other=PROJECTS[p['other']]
    html=f'''<!doctype html>
<html lang="ru" data-project="{key}" data-repository="{e(p['repository'])}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(p['intro'])}"><title>{e(p['name'])} · проектная мастерская 2107</title><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css?v={style_version}"><script src="app.js?v={app_version}" defer></script></head><body><a class="skip" href="#overview">К содержанию</a><aside class="sidebar"><a class="brand" href="#overview"><span class="mark">{p['letter']}</span><span>{e(p['short'])}<small>Проектная мастерская 2107</small></span></a><p class="nav-label">ПРОЕКТ И ЗАНЯТИЯ</p><nav class="nav" aria-label="Основная навигация">{nav}</nav><div class="side-bottom"><a href="{other['url']}">Команда «{e(other['short'])}»</a><a href="https://www.irtuganov.pro/git-2107/" target="_blank" rel="noopener">Git-тренажёр</a><div class="side-note">Учимся создавать продукт<br>Декабрь 2026 — март 2027</div></div></aside><div class="shell"><header class="topbar"><span>Мастерская / <b id="breadcrumb">Обзор проекта</b></span><div class="actions"><span class="tag">7 класс</span><button class="btn" id="theme" aria-label="Переключить светлую и тёмную тему">Тема</button></div></header><main id="main">{overview}{lesson}{project}{architecture}{team}{research}{teacher}<footer class="footer">{e(p['name'])} · учебный портал команды. Первый урок подготовлен; следующие занятия уточняются по результатам работы.</footer></main></div><div class="toast" id="status" role="status" aria-live="polite"></div><noscript><p>Для переключения разделов включите JavaScript. <a href="files/lesson01-plan.md">Скачать план первого урока</a>.</p></noscript></body></html>'''
    (out/'index.html').write_text(html)
    color='#086e65' if key=='printwatch' else '#bd521c'
    (out/'favicon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="12" fill="{color}"/><text x="24" y="33" text-anchor="middle" fill="white" font-family="sans-serif" font-size="29">{p["letter"]}</text></svg>')
    (project_dir/'README.md').write_text(f'# {p["name"]} учебный портал\n\nСайт: {p["url"]}\n\nРепозиторий портала: https://github.com/Vonagu3/{key}-2107\n\nGitHub Pages публикует папку `docs` ветки `main`. Домен наследуется от основного сайта `Vonagu3.github.io`; отдельный CNAME не нужен. Это репозиторий учебного портала, а не ученического приложения.\n\nИсходное содержимое: `source/content.py`. Шаблон: `source/build.py`. Общие стили и поведение: `source/shared/`.\n\nСборка из корня репозитория: `python3 source/build.py --project {key} --output .`. Для автономного просмотра открыть `docs/index.html`. План первого урока: `docs/files/lesson01-plan.md`.\n\nПубликация: `./publish.sh "Описание изменения"`. Скрипт пересобирает сайт, проверяет JavaScript, сохраняет коммит и отправляет его в main. Завершение развёртывания проверяется в Actions репозитория.\n\nВ этом репозитории сохраняются исходники и готовая статическая версия. Персональные данные и ключи Supabase не используются. Заметки, отметки и настраиваемые ссылки локальны для браузера. Раздел руководителя содержит общедоступные методические материалы.\n')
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
        for name in ('build.py','content.py'): shutil.copyfile(ROOT/name,source/name)
        for name in ('style.css','app.js'): shutil.copyfile(ROOT/'shared'/name,source/'shared'/name)
    print(key+': '+str(out/'index.html'))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',choices=list(PROJECTS))
    parser.add_argument('--output')
    args=parser.parse_args()
    if args.output and not args.project: parser.error('--output requires --project')
    for key,p in PROJECTS.items():
        if not args.project or args.project==key: build(key,p,args.output)
