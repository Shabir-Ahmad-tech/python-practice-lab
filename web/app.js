// Starts the site and draws the page for each address.

import { showAccount, showCertificate } from './account.js';
import { countPage } from './analytics.js';
import { loadCatalog } from './catalog.js';
import { profilePicture } from './dashboard.js';
import { showHome, showPath } from './home.js';
import { showLesson } from './lesson.js';
import { showPrivacy } from './privacy.js';
import { cancel } from './python.js';
import { showCheatsheet, showQuiz } from './quiz.js';
import { showPlacement, showReview } from './review.js';
import { guest, lastVisitor, refreshAccount, setAccount, user } from './session.js';
import { showRecover, showSignIn } from './sign-in.js';
import { main, showError, startPage } from './ui.js';

const ownerPages = () => import('./owner.js');

// #lesson/12/3 opens pages.lesson('12', '3'). Any other address opens the home page.
const pages = {
  lesson: showLesson, path: showPath, quiz: showQuiz, cheatsheet: showCheatsheet, review: showReview, placement: showPlacement,
  account: showAccount, certificate: showCertificate, recover: showRecover, privacy: showPrivacy,
  async owner() {
    // Nothing here tells other visitors that an owner area exists.
    if (!user) showSignIn('#owner');
    else if (!user.admin) showHome();
    else (await ownerPages()).showOwner();
  },
};

function render() {
  startPage();
  cancel('Run stopped when you left the page.');
  countPage();
  const [page, ...details] = location.hash.slice(1).split('/');
  markLink(page);
  const draw = Object.hasOwn(pages, page) ? pages[page] : showHome;
  Promise.resolve(draw(...details)).catch(showError);
  window.scrollTo(0, 0);
}

// Shows which part of the site is open.
const sections = { review: '#review', account: '#account', certificate: '#account', recover: '#account', owner: '#owner', privacy: '' };
function markLink(page) {
  const current = sections[page] ?? '#home';
  for (const link of document.querySelectorAll('.top nav a')) link.toggleAttribute('aria-current', link.getAttribute('href') === current);
}

function drawAccountLinks() {
  const link = document.querySelector('#account-link');
  link.innerHTML = user ? `${profilePicture(user)}<span>My account</span>` : 'Sign in';
  document.querySelector('#owner-link')?.remove();
  if (user?.admin) link.insertAdjacentHTML('afterend', '<a href="#owner" id="owner-link">Owner dashboard</a>');
  markLink(location.hash.slice(1).split('/')[0]);
}

addEventListener('account-changed', drawAccountLinks);
// The session expired or was ended from another device. After signing in, the learner comes back here.
addEventListener('session-ended', () => {
  startPage();
  showSignIn(location.hash, null, 'Your session has ended. Sign in again to continue.');
});
document.querySelector('.skip').addEventListener('click', event => {
  event.preventDefault();
  main.focus();
  main.scrollIntoView();
});

async function start() {
  const visitor = lastVisitor();
  if (visitor === 'owner') ownerPages().then(owner => owner.prepareReport(), () => {});
  const account = refreshAccount().catch(() => setAccount(null, guest));
  await loadCatalog();
  addEventListener('hashchange', () => {
    render();
    main.focus({ preventScroll: true });
  });
  // Someone who was not signed in sees the home page at once, without waiting for the account check.
  const early = !visitor && ['', '#home'].includes(location.hash);
  if (early) render();
  await account;
  if (!early || user) render();
}

start().catch(showError);
