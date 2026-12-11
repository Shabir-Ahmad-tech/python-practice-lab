// The coloured code editor. editor.js loads this file when a page has code to edit.

import {
  acceptCompletion, Annotation, autocompletion, bracketMatching, closeBrackets, closeBracketsKeymap, completionStatus, Decoration,
  defaultKeymap, drawSelection, EditorSelection, EditorState, EditorView, highlightActiveLine, highlightActiveLineGutter, HighlightStyle,
  history, historyKeymap, hoverTooltip, indentLess, indentMore, indentOnInput, indentUnit, keymap, lineNumbers, python, selectedCompletion,
  setSelectedCompletion, showTooltip, StateEffect, StateField, syntaxHighlighting, syntaxTree, tags, tooltips,
} from './codemirror.js';
import { currentCall, explain, explanationCard, suggest } from './completions.js';

const colours = HighlightStyle.define([
  { tag: [tags.keyword, tags.operatorKeyword, tags.controlKeyword, tags.definitionKeyword, tags.moduleKeyword], color: '#d5f484' },
  { tag: [tags.string, tags.special(tags.string), tags.docString], color: '#f3c78f' },
  { tag: [tags.number, tags.bool, tags.null], color: '#f2a7a0' },
  { tag: tags.comment, color: '#93aa9d', fontStyle: 'italic' },
  { tag: [tags.function(tags.variableName), tags.function(tags.propertyName), tags.function(tags.definition(tags.variableName))], color: '#8fd3ea' },
  { tag: [tags.className, tags.definition(tags.className)], color: '#9fe0c0' },
  { tag: [tags.self, tags.meta], color: '#c9b8f5' },
]);

const theme = EditorView.theme({
  '&': { color: '#edf6e9', backgroundColor: '#152621', fontSize: '0.88rem' },
  '&.cm-focused': { outline: 'none' },
  '.cm-scroller': { fontFamily: 'var(--mono)', lineHeight: '1.65' },
  '.cm-content': { padding: '14px 0', caretColor: '#d5f484' },
  '.cm-line': { padding: '0 16px 0 8px' },
  '.cm-cursor': { borderLeftColor: '#d5f484', borderLeftWidth: '2px' },
  '.cm-gutters': { backgroundColor: '#152621', color: '#7f978a', border: 'none' },
  '.cm-lineNumbers .cm-gutterElement': { padding: '0 8px 0 12px', minWidth: '34px' },
  '.cm-activeLine': { backgroundColor: '#ffffff0a' },
  '.cm-activeLineGutter': { backgroundColor: 'transparent', color: '#edf6e9' },
  '&.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground, .cm-selectionBackground': { backgroundColor: '#3d6656' },
  '&.cm-focused .cm-matchingBracket': { backgroundColor: '#3f6b59', color: 'inherit' },
  '&.cm-focused .cm-nonmatchingBracket': { backgroundColor: '#7a3527', color: 'inherit' },
  '.cm-error-line, .cm-error-line.cm-activeLine': { backgroundColor: '#e0654640', boxShadow: 'inset 3px 0 #ff8a66' },
  '.cm-tooltip': { border: '1px solid #3b5248', borderRadius: '10px', backgroundColor: '#1d322b', color: '#edf6e9', boxShadow: '0 12px 30px rgb(10 20 16 / 35%)', overflow: 'hidden' },
  '.cm-tooltip.cm-tooltip-autocomplete > ul': { fontFamily: 'var(--mono)', fontSize: '0.84rem', maxHeight: '13.5em', minWidth: '13em' },
  '.cm-tooltip.cm-tooltip-autocomplete > ul > li': { padding: '4px 12px 4px 6px', lineHeight: '1.5' },
  '.cm-tooltip.cm-tooltip-autocomplete > ul > li[aria-selected], .cm-tooltip-autocomplete > ul:not([aria-activedescendant]) > li:first-child': { backgroundColor: '#31584a', color: '#fff' },
  '.cm-tooltip.cm-tooltip-autocomplete': { overflow: 'visible' },
  '.cm-completionMatchedText': { textDecoration: 'none', color: '#d5f484' },
  '.cm-completionDetail': { color: '#9fb5a8', fontStyle: 'normal' },
  '.cm-completionIcon': { color: '#9fb5a8', opacity: 1, width: '1.2em' },
  '.cm-tooltip.cm-completionInfo': { padding: 0, maxWidth: '20rem' },
  '.cm-about': { padding: '9px 12px', maxWidth: '22rem', fontSize: '0.84rem', lineHeight: '1.45' },
  '.cm-about code': { fontFamily: 'var(--mono)', color: '#8fd3ea', overflowWrap: 'anywhere' },
  '.cm-about p': { margin: '3px 0 0' },
  '.cm-about p:first-child': { margin: 0 },
}, { dark: true });

// The line Python stopped at. It stays marked until the code changes or runs again.
const setErrorLine = StateEffect.define();
const errorLine = StateField.define({
  create: () => Decoration.none,
  update(marks, transaction) {
    const effect = transaction.effects.find(item => item.is(setErrorLine));
    if (!effect) return transaction.docChanged ? Decoration.none : marks;
    if (!effect.value || effect.value > transaction.newDoc.lines) return Decoration.none;
    return Decoration.set([Decoration.line({ class: 'cm-error-line' }).range(transaction.newDoc.line(effect.value).from)]);
  },
  provide: field => EditorView.decorations.from(field),
});

// Tab takes the suggestion if there is one. Otherwise it fills up to the next four spaces, or pushes
// the selected lines in. Escape and then Tab leaves the editor.
function tab(view) {
  if (completionStatus(view.state) === 'active') {
    if (!selectedCompletion(view.state)) view.dispatch({ effects: setSelectedCompletion(0) });
    if (acceptCompletion(view)) return true;
  }
  const { state } = view;
  if (state.readOnly) return false;
  if (state.selection.ranges.some(range => !range.empty)) return indentMore(view);
  view.dispatch(state.changeByRange(range => {
    const column = range.from - state.doc.lineAt(range.from).from;
    const spaces = ' '.repeat(4 - column % 4);
    return { changes: { from: range.from, insert: spaces }, range: EditorSelection.cursor(range.from + spaces.length) };
  }), { scrollIntoView: true, userEvent: 'input.indent' });
  return true;
}

// Suggestions. Enter always starts a new line unless the learner has moved to a suggestion with the arrow keys.
const suggestions = autocompletion({ override: [suggest], selectOnOpen: false, interactionDelay: 0, maxRenderedOptions: 60 });

// Rest the pointer on a name to read what it does.
const hoverHelp = hoverTooltip((view, pos, side) => {
  const node = syntaxTree(view.state).resolveInner(pos, side);
  const about = explain(view.state, node);
  const dom = about && explanationCard(about);
  return dom ? { pos: node.from, end: node.to, above: true, create: () => ({ dom }) } : null;
});

// Inside the brackets of a call, a card above the line shows what can go there.
const callTip = state => {
  const call = state.selection.main.empty ? currentCall(state) : null;
  return call && { pos: call.pos, above: true, strictSide: false, create: () => ({ dom: explanationCard(call.about) }) };
};
const callHelp = StateField.define({
  create: () => null,
  update: (tip, { docChanged, state }) => {
    // It appears while typing, stays while moving inside the same call, and goes when the cursor leaves it.
    if (!docChanged && !tip) return null;
    const next = callTip(state);
    return next && tip?.pos === next.pos && !docChanged ? tip : next;
  },
  provide: field => showTooltip.from(field),
});

const setByPage = Annotation.define();
let current;

// Puts the editor in place of a plain text box. `changed` hears every edit the learner makes.
export function mountEditor(area, changed, run) {
  current?.destroy(); // the one from the page before
  const focused = document.activeElement === area;
  const { selectionStart: anchor, selectionEnd: head, maxLength } = area;
  const view = current = new EditorView({
    state: EditorState.create({
      doc: area.value,
      extensions: [
        lineNumbers(), history(), drawSelection(), indentOnInput(), bracketMatching(), closeBrackets(),
        highlightActiveLine(), highlightActiveLineGutter(), errorLine, python(), indentUnit.of('    '), EditorState.tabSize.of(4),
        suggestions, hoverHelp, callHelp, tooltips({ parent: document.body }),
        keymap.of([{ key: 'Mod-Enter', run: () => { run(); return true; } }, { key: 'Tab', run: tab, shift: indentLess }, ...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap]),
        EditorState.changeFilter.of(transaction => !transaction.docChanged || transaction.newDoc.length <= maxLength || transaction.newDoc.length < transaction.startState.doc.length),
        EditorView.contentAttributes.of({ 'aria-label': area.getAttribute('aria-label'), spellcheck: 'false', autocapitalize: 'off', autocorrect: 'off' }),
        EditorView.updateListener.of(update => {
          if (!update.docChanged) return;
          area.value = update.state.doc.toString();
          if (!update.transactions.some(transaction => transaction.annotation(setByPage))) changed(area.value);
        }),
        syntaxHighlighting(colours), theme,
      ],
    }),
  });
  area.hidden = true;
  area.after(view.dom);
  addEventListener('hashchange', () => view.destroy(), { once: true }); // takes its floating cards along
  if (focused) {
    view.dispatch({ selection: { anchor, head } });
    view.focus();
  }
  return {
    set: value => view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: value }, annotations: setByPage.of(true) }),
    markLine: line => view.dispatch({ effects: setErrorLine.of(line) }),
    selectLine(number) {
      if (number > view.state.doc.lines) return;
      const { from, to } = view.state.doc.line(number);
      view.focus();
      view.dispatch({ selection: { anchor: from, head: to }, effects: EditorView.scrollIntoView(from, { y: 'center' }) });
    },
  };
}
