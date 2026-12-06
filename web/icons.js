// Decorative outline icons; the adjacent text supplies the accessible label.
const shapes = {
  streak: '<path d="M8 3v3m8-3v3M4 10h16"/><rect x="4" y="5" width="16" height="16" rx="2"/><path d="m9 15 2 2 4-4"/>',
  code: '<path d="m8 7-5 5 5 5m8-10 5 5-5 5m-3-13-2 16"/>',
  bug: '<rect x="8" y="7" width="8" height="13" rx="4"/><path d="M9 7V5a3 3 0 0 1 6 0v2M12 11v9M4 9l4 2m8 0 4-2M3 15h5m8 0h5M5 21l4-3m6 0 4 3"/>',
  lock: '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 5v2"/>',
  check: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
  play: '<path d="m8 4 12 8-12 8Z"/>',
  progress: '<path d="M4 20h16M6 16v-4m6 4V8m6 8V4"/>',
};

export function icon(name) {
  if (!Object.hasOwn(shapes, name)) throw new Error('Unknown icon: ' + name);
  return `<svg class="ui-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${shapes[name]}</svg>`;
}
