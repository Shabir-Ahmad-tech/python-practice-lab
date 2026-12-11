// The privacy page. It describes what the site really does, so change it in the same commit as any
// change to what is stored, who can see it, or which other services the pages use.

import { user } from './session.js';
import { show } from './ui.js';

const updated = '11 December 2026';
const outside = (url, text) => `<a href="${url}" target="_blank" rel="noopener noreferrer">${text}<span class="sr-only"> (opens in a new tab)</span> ↗</a>`;

const sections = [
  ['If you don’t have an account', `
    <p>You can use the first two chapters without one. Your progress and code stay in your own browser, and we don’t receive them.</p>`],
  ['What we keep if you make an account', `<ul>
    <li><strong>Your username and password.</strong> The password is stored only in a scrambled form that can’t be turned back, so nobody can read it. Your recovery code is stored the same way.</li>
    <li><strong>Your learning.</strong> The exercises you pass and your code for them, quiz scores, study days, wrong tries, and your certificate.</li>
    <li><strong>When you use the site.</strong> The dates you joined, signed in, and finished activities.</li>
    <li><strong>What you choose to add.</strong> A display name, a picture, and a date of birth. All three are optional. The date of birth isn’t used for anything except showing it to you.</li>
    <li><strong>Notes you send with “I’m stuck”,</strong> together with the code you had written.</li></ul>
    <p>We don’t ask learners for an email address, a phone number, or a real name.</p>`],
  ['Who can see it', `
    <p>Other learners can’t see anything about you. The person who runs this course can see your username, display name, picture, progress, sign-in dates, certificate, and the notes you send. Your date of birth isn’t shown to them on the site, but it is in the database they look after.</p>
    <p>We don’t sell your information or show adverts.</p>`],
  ['What stays in your browser', `<ul>
    <li><strong>One cookie,</strong> which keeps you signed in for up to 30 days. Signing out removes it.</li>
    <li><strong>Unfinished code and guest progress,</strong> so you don’t lose them. On a shared computer, the next person could see unfinished code, so clear the browser’s site data when you leave.</li></ul>`],
  ['Other services we use', `<ul>
    <li><strong>Vercel</strong> runs the website. It also counts visits and measures how fast pages load, using details such as the page, country or city, browser, and type of device. Vercel says this isn’t tied to you or your internet address. Read about its ${outside('https://vercel.com/docs/analytics/privacy-policy', 'visit counts')} and ${outside('https://vercel.com/docs/speed-insights/privacy-policy', 'speed measurements')}.</li>
    <li><strong>Turso</strong> stores the database with the account information above.</li>
    <li><strong>Google Fonts</strong> supplies the lettering, and <strong>jsDelivr</strong> supplies Python itself. Your browser fetches these directly, so those companies receive your internet address, as any website you visit does. They don’t receive your account or your code.</li></ul>
    <p>The website and its database are in South Korea and Japan, so your information may be kept outside your country. Your Python code runs inside your own browser.</p>`],
  ['Keeping accounts safe', `
    <p>To stop people guessing passwords, we count sign-in attempts. For that we keep a scrambled form of your internet address for a short time. It is deleted the next time anyone signs in after the ten-minute count has ended.</p>
    <p>If a page breaks, the site records the error, the page, and the type of browser, so it can be fixed. It doesn’t record who you are. These reports are limited with the same short count.</p>`],
  ['How long we keep it, and how to delete it', `
    <p>We keep your account until you delete it. To do that, open <a href="#account">My account</a> and choose <strong>Delete my account</strong> at the bottom. Everything listed above is erased straight away. Copies in database backups can remain for a while until those backups expire.</p>
    <p>You can see and change your name, picture, and date of birth in <a href="#account">My account</a> at any time.</p>`],
  ['Children', `
    <p>If you are a child, ask a parent or guardian before you make an account. Choose a username that isn’t your real name, and don’t add a photo of yourself or your date of birth.</p>`],
  ['Questions', () => `
    <p>${user && !user.admin ? 'Send a note with “I’m stuck” on any exercise, or ask' : 'Ask'} on the project’s ${outside('https://github.com/Shabir-Ahmad-tech/python-practice-lab/issues', 'GitHub page')}. Anyone can read what is written there, so please don’t include private information.</p>
    <p>If this page changes, the date at the top changes too.</p>`],
];

export function showPrivacy() {
  show(`<article class="privacy panel"><p class="eyebrow">Last updated ${updated}</p><h1>Your privacy</h1>
    <p class="privacy-short"><strong>In short:</strong> we keep what’s needed to save your progress. You don’t need to give your email or real name, nothing is sold, and you can delete everything yourself.</p>
    ${sections.map(([title, text]) => `<section><h2>${title}</h2>${typeof text === 'function' ? text() : text}</section>`).join('')}</article>`);
}
