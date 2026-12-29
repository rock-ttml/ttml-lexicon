#!/usr/bin/env node
// 从工具仓 index.html 内置词表同步种子数据到 data/（只增不删，人工/贡献词条保留）。
// 用法: node scripts/sync_from_tool.mjs [工具 index.html 路径或 URL]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const SRC = process.argv[2] || 'https://raw.githubusercontent.com/rock-ttml/ttml-editor/main/index.html';

const html = /^https?:/.test(SRC)
  ? await (await fetch(SRC)).text()
  : fs.readFileSync(SRC, 'utf8');

function extract(name) {
  const i = html.indexOf(name + '=');
  if (i < 0) return null;
  let j = html.indexOf('{', i), depth = 0, inStr = false, esc = false;
  for (let k = j; k < html.length; k++) {
    const c = html[k];
    if (inStr) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === '"') inStr = false; }
    else if (c === '"') inStr = true;
    else if (c === '{') depth++;
    else if (c === '}') { depth--; if (!depth) return eval('(' + html.slice(j, k + 1) + ')'); }
  }
  return null;
}

const NAMES = { yue:'粤语', nan:'闽南语', hak:'客家话', wuu:'吴语', manjiang:'蛮讲话（温州泰顺）',
  sichuan:'四川话', hsn:'湘语', gan:'赣语', cjy:'晋语', dongbei:'东北话', hmn:'苗语',
  gumiao:'古苗语', ja:'日语', ko:'韩语', th:'泰语', vi:'越南语', ru:'俄语', el:'希腊语',
  yuebai:'越白（旧表，已并入吴语）', shaoxing:'绍兴话（旧表，已并入吴语）',
  suzhou:'苏州话（旧表，已并入吴语）', shanghai:'上海话（旧表，已并入吴语）' };

let totalAdded = 0;
function mergeWord(lang, entries, source) {
  const file = path.join(ROOT, 'data', lang + '.json');
  const doc = fs.existsSync(file)
    ? JSON.parse(fs.readFileSync(file, 'utf8'))
    : { lang, name: NAMES[lang] || lang, count: 0, entries: [] };
  const have = new Map(doc.entries.map(e => [e.text, e]));
  let added = 0;
  for (const [text, roman] of Object.entries(entries)) {
    if (!have.has(text)) { have.set(text, { text, roman, source }); added++; }
  }
  if (added) {
    doc.entries = [...have.values()].sort((a, b) => a.text < b.text ? -1 : 1);
    doc.count = doc.entries.length;
    fs.writeFileSync(file, JSON.stringify(doc, null, 1) + '\n');
    console.log(lang, '+' + added, '=', doc.count);
    totalAdded += added;
  }
}

const raw = extract('ROMAN_DB_RAW') || {};
for (const [lang, str] of Object.entries(raw)) {
  const entries = {};
  for (const kv of String(str).split('|')) {
    const i = kv.indexOf('=');
    if (i > 0) entries[kv.slice(0, i)] = kv.slice(i + 1);
  }
  mergeWord(lang, entries, 'seed');
}
const words = extract('DIALECT_WORDS') || {};
for (const [lang, table] of Object.entries(words)) mergeWord(lang, table, 'dialect-words');
mergeWord('ja', extract('JA_WORD_ROMAJI') || {}, 'tool-ja-word');
mergeWord('yue', extract('YUE_WORD_JYUTPING') || {}, 'tool-yue-word');

console.log('sync_from_tool 新增', totalAdded, '条');
