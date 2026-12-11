// The parts of CodeMirror that web/code-editor.js uses. `npm run build:editor` packs them into
// web/codemirror.js, so the site never loads its editor from anyone else's server.
export {
  acceptCompletion, autocompletion, closeBrackets, closeBracketsKeymap, completionStatus, selectedCompletion, setSelectedCompletion, snippetCompletion,
} from '@codemirror/autocomplete';
export { defaultKeymap, history, historyKeymap, indentLess, indentMore } from '@codemirror/commands';
export { localCompletionSource, python } from '@codemirror/lang-python';
export { bracketMatching, HighlightStyle, indentOnInput, indentUnit, syntaxHighlighting, syntaxTree } from '@codemirror/language';
export { Annotation, EditorSelection, EditorState, StateEffect, StateField } from '@codemirror/state';
export {
  Decoration, drawSelection, EditorView, highlightActiveLine, highlightActiveLineGutter, hoverTooltip, keymap, lineNumbers, showTooltip, tooltips,
} from '@codemirror/view';
export { tags } from '@lezer/highlight';
