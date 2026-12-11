// The parts of CodeMirror that web/code-editor.js uses. `npm run build:editor` packs them into
// web/codemirror.js, so the site never loads its editor from anyone else's server.
export { closeBrackets, closeBracketsKeymap } from '@codemirror/autocomplete';
export { defaultKeymap, history, historyKeymap, indentLess, indentMore } from '@codemirror/commands';
export { python } from '@codemirror/lang-python';
export { bracketMatching, HighlightStyle, indentOnInput, indentUnit, syntaxHighlighting } from '@codemirror/language';
export { Annotation, EditorSelection, EditorState, StateEffect, StateField } from '@codemirror/state';
export { Decoration, drawSelection, EditorView, highlightActiveLine, highlightActiveLineGutter, keymap, lineNumbers } from '@codemirror/view';
export { tags } from '@lezer/highlight';
