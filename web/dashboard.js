// Pieces shared by the account pages and the owner dashboard.

import { escape } from './ui.js';

export function metric(label, value, detail = '') {
  return `<div class="account-metric"><dt>${escape(label)}</dt><dd>${escape(value)}</dd>${detail ? `<dd class="account-metric-detail">${escape(detail)}</dd>` : ''}</div>`;
}

export function dashboardHeading(kicker, title, description, action = '', picture = '') {
  return `<header class="dashboard-heading">
    <div class="dashboard-identity">${picture}<div><p class="eyebrow">${escape(kicker)}</p><h1>${escape(title)}</h1><p>${escape(description)}</p></div></div>${action}
  </header>`;
}

export function profilePicture(account, source = account.avatar, lazy = false) {
  if (source) return `<img class="account-avatar" src="${escape(source)}" alt=""${lazy ? ' loading="lazy"' : ''}>`;
  const initial = [...(account.displayName || account.username)][0].toUpperCase();
  return `<span class="account-avatar account-initial" aria-hidden="true">${escape(initial)}</span>`;
}
