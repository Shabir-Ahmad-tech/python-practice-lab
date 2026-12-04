import { sheets } from './sheet-data.js';
import { demos } from './sheet-demos.js';

const entries = Object.entries(sheets);
const match = (text, query) => query.trim().toLowerCase().split(/\s+/)
  .every(word => text.toLowerCase().includes(word));
const syntax = /("[^"\n]*"|'[^'\n]*')|(\b\d+(?:\.\d+)?\b)|(\b[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?=\s*[(\[]))/g;

export function showSheets({ main, show, escape, execute }, topic) {
  const sheet = Object.hasOwn(sheets, topic) ? sheets[topic] : null;
  const tabs = entries.map(([id, item]) => '<a href="#sheets/' + id + '"'
    + (topic === id ? ' aria-current="page"' : '') + '>' + escape(item.name) + '</a>').join('');

  function colorCode(code) {
    let html = '';
    let end = 0;
    for (const token of code.matchAll(syntax)) {
      html += escape(code.slice(end, token.index));
      const type = token[1] ? 'string' : token[2] ? 'number' : 'function';
      html += '<span class="sheet-' + type + '">' + escape(token[0]) + '</span>';
      end = token.index + token[0].length;
    }
    return html + escape(code.slice(end));
  }

  function searchField(label, placeholder) {
    return '<label class="sheet-search" for="sheet-search"><strong>' + label + '</strong>'
      + '<input type="search" id="sheet-search" placeholder="' + placeholder + '" maxlength="120"></label>'
      + '<p class="sheet-search-status" id="sheet-search-status" role="status"></p>';
  }

  function header(title, description) {
    return '<header class="sheet-header"><div class="eyebrow">PYTHON REFERENCE</div>'
      + '<h1>' + escape(title) + '</h1><p>' + escape(description) + '</p></header>';
  }

  if (!sheet) {
    show('<div class="sheets">' + header('Cheat sheets', 'Look up a command, try it on a small example, and see what changes.')
      + '<div class="sheet-index-tools">' + searchField('Search all sheets', 'Try reshape, CSV, or dates') + '</div>'
      + '<div class="sheet-index">' + entries.map(([id, item]) =>
        '<a class="sheet-index-card" href="#sheets/' + id + '" data-topic="' + id + '">'
        + '<h2>' + escape(item.name) + ' <span aria-hidden="true">↗</span></h2><p>' + escape(item.description)
        + '</p><code>' + colorCode(item.import) + '</code></a>').join('')
      + '</div><p class="sheet-source">References adapted from the downloaded Python and Pandas sheets and Quandl’s 2013 reference.</p></div>');
    const cards = [...main.querySelectorAll('[data-topic]')];
    const input = main.querySelector('#sheet-search');
    const status = main.querySelector('#sheet-search-status');
    input.addEventListener('input', () => {
      let count = 0;
      for (const card of cards) {
        const item = sheets[card.dataset.topic];
        card.hidden = !match([item.name, item.description, item.import, item.groups.flat(Infinity).join(' ')].join(' '), input.value);
        if (!card.hidden) count++;
      }
      status.textContent = count ? count + (count === 1 ? ' sheet found.' : ' sheets found.') : 'No sheets match. Try a shorter search.';
    });
    return;
  }

  const lab = demos[topic];
  const sections = sheet.groups.map(([title, rows]) =>
    '<section class="sheet-group"><h3>' + escape(title) + '</h3><ul>'
    + rows.map(([code, description]) => '<li class="sheet-command"><code>' + colorCode(code)
      + '</code><span>' + escape(description) + '</span><button type="button" class="sheet-copy" aria-label="Copy '
      + escape(code) + '">Copy</button></li>').join('') + '</ul></section>').join('');

  show('<div class="sheets"><a class="sheet-back" href="#sheets">← All cheat sheets</a>'
    + header(sheet.name, sheet.description)
    + '<nav class="sheet-nav" aria-label="Cheat sheets">' + tabs + '</nav>'
    + '<section class="sheet-lab" aria-labelledby="sheet-lab-title"><div class="sheet-lab-head">'
    + '<div><div class="eyebrow">TRY IT</div><h2 id="sheet-lab-title">' + escape(lab.title) + '</h2></div>'
    + '<label for="sheet-choice">' + escape(lab.label) + '<select id="sheet-choice">'
    + lab.choices.map(([value, label]) => '<option value="' + escape(value) + '">' + escape(label) + '</option>').join('')
    + '</select></label></div><div class="sheet-lab-columns">'
    + '<div class="sheet-preview"><h3>Preview</h3><div id="sheet-preview" aria-live="polite"></div></div>'
    + '<div class="sheet-editor-panel"><label for="sheet-editor">Python example</label>'
    + '<textarea class="editor" id="sheet-editor" spellcheck="false" maxlength="22000"></textarea>'
    + '<div class="sheet-actions"><button id="sheet-run" type="button" class="button primary">Run Python</button>'
    + '<button id="sheet-reset" type="button" class="button">Reset code</button></div>'
    + '<pre class="output" id="sheet-output" role="status">Edit the example or run it as is.</pre></div></div></section>'
    + '<section class="sheet-reference" aria-labelledby="sheet-reference-title"><div class="sheet-reference-head">'
    + '<div><h2 id="sheet-reference-title">Command reference</h2><code>' + colorCode(sheet.import) + '</code></div>'
    + searchField('Find a command', 'Search this sheet') + '</div>'
    + sections + '<p class="sheet-copy-status" role="status"></p></section>'
    + '<p class="sheet-source">' + escape(sheet.source || 'Based on Quandl’s 2013 cheat sheet.') + ' <a href="' + escape(sheet.docs)
    + '" target="_blank" rel="noopener noreferrer">Official documentation ↗</a></p></div>');

  const preview = main.querySelector('#sheet-preview');
  const choice = main.querySelector('#sheet-choice');
  const editor = main.querySelector('#sheet-editor');
  const output = main.querySelector('#sheet-output');
  const run = main.querySelector('#sheet-run');
  const reset = main.querySelector('#sheet-reset');

  function applyChoice() {
    const view = lab.demo(choice.value);
    editor.value = view.code;
    const chart = view.preview.chart ? drawChart(view.preview, escape) : drawTable(view.preview, escape);
    preview.innerHTML = chart + '<p>' + escape(view.insight) + '</p>';
    output.textContent = 'Edit the example or run it as is.';
  }

  choice.addEventListener('change', applyChoice);
  reset.addEventListener('click', applyChoice);
  run.addEventListener('click', async () => {
    if (!editor.value.trim()) {
      output.textContent = 'Add some Python code or reset the example.';
      editor.focus();
      return;
    }
    run.disabled = reset.disabled = choice.disabled = true;
    editor.readOnly = true;
    output.textContent = lab.package ? 'Starting Python. The first run downloads the library.' : 'Starting Python…';
    try {
      const result = await execute({ code: editor.value, packages: lab.package ? [lab.package] : [] });
      if (result.startup) {
        output.textContent = 'Python or its library could not load. Check your connection and try again. The preview still works.';
      } else {
        output.textContent = result.success ? result.output || 'Finished. Use print() to display a value.'
          : [result.output, result.error || 'Python could not run this example.'].filter(Boolean).join('\n');
      }
    } catch (error) {
      output.textContent = error.message;
    } finally {
      run.disabled = reset.disabled = choice.disabled = false;
      editor.readOnly = false;
    }
  });
  applyChoice();

  const input = main.querySelector('#sheet-search');
  const status = main.querySelector('#sheet-search-status');
  const groups = [...main.querySelectorAll('.sheet-group')];
  input.addEventListener('input', () => {
    let count = 0;
    for (const group of groups) {
      group.hidden = true;
      const heading = group.querySelector('h3').textContent;
      for (const row of group.querySelectorAll('.sheet-command')) {
        row.hidden = !match(heading + ' ' + row.querySelector('code').textContent + ' ' + row.querySelector(':scope > span').textContent, input.value);
        if (row.hidden) continue;
        count++;
        group.hidden = false;
      }
    }
    status.textContent = input.value.trim() ? (count ? count + (count === 1 ? ' command found.' : ' commands found.')
      : 'No commands match. Try a different search.') : '';
  });

  const copyStatus = main.querySelector('.sheet-copy-status');
  for (const button of main.querySelectorAll('.sheet-copy')) {
    button.addEventListener('click', async () => {
      const code = button.closest('.sheet-command').querySelector('code');
      for (const copied of main.querySelectorAll('.sheet-copy[data-copied]')) {
        copied.textContent = 'Copy';
        delete copied.dataset.copied;
      }
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = 'Copied';
        button.dataset.copied = '';
        copyStatus.textContent = 'Copied ' + code.textContent;
      } catch {
        const selected = document.createRange();
        selected.selectNodeContents(code);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(selected);
        copyStatus.textContent = 'Text selected. Press Ctrl+C or use your device’s copy menu.';
      }
    });
  }
}

function drawTable({ headers, rows }, escape) {
  return '<div class="sheet-table-wrap"><table class="sheet-table" aria-label="Example result"><thead><tr>'
    + headers.map(label => '<th scope="col">' + escape(label) + '</th>').join('')
    + '</tr></thead><tbody>'
    + rows.map(row => '<tr>' + row.map(value => '<td>' + escape(value) + '</td>').join('') + '</tr>').join('')
    + '</tbody></table></div>';
}

function drawChart({ chart, labels, values }, escape) {
  const info = (chart === 'bar' ? 'Bar chart' : 'Line chart') + ' of cups sold. '
    + labels.map((label, index) => label + ' ' + values[index]).join(', ');
  const maximum = Math.ceil(Math.max(...values) / 10) * 10;
  const points = values.map((value, index) => [((index + 0.5) / values.length) * 100, value / maximum * 100]);
  return '<div class="sheet-chart" data-chart="' + chart + '" role="img" aria-label="' + escape(info) + '">'
    + '<div class="sheet-chart-plot" aria-hidden="true">' + (chart === 'plot' ? lineSegments(points) : '')
    + points.map(([x, y], index) => '<span class="sheet-chart-point" style="--x:' + x + '%;--y:' + y + '%"><span>'
      + values[index] + '</span></span>').join('')
    + '</div><div class="sheet-chart-labels" aria-hidden="true">'
    + labels.map(label => '<span>' + escape(label) + '</span>').join('') + '</div></div>';
}

function lineSegments(points) {
  return '<div class="sheet-chart-lines">' + points.slice(1).map(([x, y], index) => {
    const [startX, startY] = points[index];
    const dx = x - startX;
    const dy = y - startY;
    return '<span style="left:' + startX + '%;bottom:' + startY + '%;width:' + dx
      + '%;height:' + Math.abs(dy) + '%;translate:0 ' + (dy < 0 ? '100%' : '0')
      + ';--diagonal:' + (dy < 0 ? 'to top right' : 'to bottom right') + '"></span>';
  }).join('') + '</div>';
}
