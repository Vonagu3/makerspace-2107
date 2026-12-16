// Каждый запрос работает со снимком вкладки. Только успешный UPDATE возвращает правку.
const edit = /^UPDATE\s+requests\s+SET\s+(quantity|status|part_name|material_id)\s*=\s*(\d+|'(?:[^']|''){1,100}')\s+WHERE\s+id\s*=\s*(\d+)\s*;?$/i;
const skipNotes = text => text.replace(/^(?:\s+|--[^\n]*(?:\n|$)|\/\*[\s\S]*?\*\/)*/, '').trim();

function change(db, match) {
  const field = match[1].toLowerCase(), literal = match[2], id = Number(match[3]);
  if (!Number.isSafeInteger(id)) throw Error('Проверь номер заявки после WHERE id = …');
  if (field === 'quantity' || field === 'material_id') {
    if (!/^\d+$/.test(literal) || +literal < 1 || +literal > 2147483647)
      throw Error('Укажи положительное целое число без кавычек.');
  } else if (!literal.startsWith("'") || !literal.slice(1, -1).trim()) {
    throw Error('Введи непустой текст в одинарных кавычках.');
  }
  db.run(match[0]);
  if (db.getRowsModified() !== 1) throw Error('Заявка не найдена. Выбери номер от 27 до 41.');
  const [table] = db.exec('SELECT * FROM requests WHERE id = ' + id);
  return {headers:table.columns, rows:table.values, changed:table.values[0]};
}

function read(db, query) {
  db.run('PRAGMA query_only=ON');
  const statements = db.iterateStatements(query);
  try {
    const statement = statements.next().value;
    if (skipNotes(statements.getRemainingSQL())) throw Error('Запускай по одному запросу за раз.');
    const headers = statement.getColumnNames().map(s => s.slice(0, 100));
    if (headers.length > 40) throw Error('Оставь в SELECT не больше 40 столбцов.');
    const rows = [];
    while (statement.step()) {
      if (rows.length === 100) return {headers, rows, more:true};
      rows.push(statement.get().map(value => {
        if (value instanceof Uint8Array) return 'BLOB · ' + value.length + ' байт';
        if (typeof value === 'string' && value.length > 300) return value.slice(0, 300) + '…';
        return value;
      }));
    }
    return {headers, rows};
  } finally { statements.return(); }
}

function explain(message) {
  if (/no such column/i.test(message)) return 'Проверь имя столбца. Текстовые значения пиши в одинарных кавычках. ' + message;
  if (/no such table/i.test(message)) return 'Такой таблицы нет. Посмотри список под редактором. ' + message;
  if (/foreign key/i.test(message)) return 'У материала должен быть существующий номер от 1 до 5.';
  if (/check constraint/i.test(message)) return 'Допустимые статусы — queued, printing, completed, cancelled и review.';
  if (/readonly/i.test(message)) return 'WITH доступен только для чтения. Для правки используй UPDATE по номеру заявки.';
  if (/syntax error|incomplete input|unrecognized token/i.test(message)) return 'Проверь запятые, кавычки и порядок слов. SQLite · ' + message;
  return message.slice(0, 300);
}

self.onmessage = async ({data}) => {
  let db;
  try {
    const query = skipNotes(data.query);
    const match = query.match(edit);
    if (!match && !/^(SELECT|WITH)\b/i.test(query))
      throw Error('Введи SELECT или измени одно поле одной заявки. Пример — UPDATE requests SET quantity = 5 WHERE id = 27;');
    const SQL = await initSqlJs();
    db = new SQL.Database();
    db.run('PRAGMA foreign_keys=ON');
    db.run(schema);
    for (const row of data.records) db.run('INSERT INTO requests VALUES (?,?,?,?,?)', row);
    db.run(attempts);
    self.postMessage(match ? change(db, match) : read(db, query));
  } catch (error) {
    self.postMessage({error:explain(String(error.message))});
  } finally { if (db) db.close(); }
};
