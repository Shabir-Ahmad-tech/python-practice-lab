// What the learner has finished, their XP and daily goal, and when to review.

import { activityOf, catalog, coreLessons, required } from './catalog.js';
import { save, user, work } from './session.js';

export const XP_PER_TASK = 10;
export const GOALS = [20, 50, 100];
const REVIEW_DAYS = [1, 3, 7, 16, 35];

export const passed = (lesson, task) => Boolean(work[activityOf(lesson, task)]?.status);
export const locked = lesson => !user && !lesson.free;
export const complete = lesson => !locked(lesson) && required(lesson).every(task => passed(lesson, task));
export const started = lesson => lesson.tasks.some(task => passed(lesson, task));
export const totalXp = () => Object.values(work).filter(record => record?.status).length * XP_PER_TASK + (state().bonusXp || 0);

// ---------- the saved record ----------
// One JSON record per learner holds the daily goal, XP history, review schedule, and placement.
const stateActivity = '0:state';

export function state() {
  try { return JSON.parse(work[stateActivity]?.draft || '{}'); } catch { return {}; }
}

// Changed here at once, then sent in order, so two quick changes both count.
let saving = Promise.resolve();
export function updateState(change) {
  const next = state();
  change(next);
  const draft = JSON.stringify(next);
  work[stateActivity] = { ...work[stateActivity], draft };
  saving = saving.then(() => save(stateActivity, { draft })).catch(() => {});
}

const dayMs = 86400000;
const daysAgo = days => new Date(Date.now() - days * dayMs).toISOString().slice(0, 10);
const dayIndex = () => Math.floor(Date.now() / dayMs);
export const earnedToday = () => state().xp?.[daysAgo(0)] || 0;

// Bonus XP comes from quizzes and reviews. The rest is counted from finished exercises.
export function addXp(amount, bonus = false) {
  updateState(next => {
    next.xp = Object.fromEntries(Object.entries(next.xp || {}).filter(([date]) => date >= daysAgo(30)));
    next.xp[daysAgo(0)] = (next.xp[daysAgo(0)] || 0) + amount;
    if (bonus) next.bonusXp = (next.bonusXp || 0) + amount;
  });
}

// Saves a finished exercise. Returns whether this was the first time, which is when it earns XP.
export async function pass(lesson, task, fields = {}) {
  const first = !passed(lesson, task);
  await save(activityOf(lesson, task), { ...fields, status: 'passed' });
  if (first) addXp(XP_PER_TASK);
  return first;
}

// ---------- spaced review ----------
// Each right answer waits longer before the next review. A wrong one starts again tomorrow.

export function schedule(activity, correct) {
  updateState(next => {
    next.review ||= {};
    const [box] = next.review[activity] || [0];
    const level = correct ? Math.min(box + 1, REVIEW_DAYS.length) : 1;
    next.review[activity] = [level, dayIndex() + REVIEW_DAYS[level - 1]];
  });
}

export const dueReviews = () => Object.entries(state().review || {}).filter(([, [, due]]) => due <= dayIndex()).map(([activity]) => activity);

// ---------- what to study next ----------
// Chapters skipped by the placement test, saved by quiz ID because chapter numbers can change.
export const placedChapters = () => {
  const saved = new Set(state().placed || []);
  return new Set(catalog.chapters.filter(chapter => saved.has(chapter.quiz)).map(chapter => chapter.number));
};

// The first unfinished lesson, skipping chapters the learner tested out of while others remain.
export function nextIn(lessons) {
  const placed = placedChapters();
  return lessons.find(lesson => !complete(lesson) && !placed.has(lesson.chapter)) ?? lessons.find(lesson => !complete(lesson));
}
export const nextLesson = () => nextIn(coreLessons()) ?? coreLessons().at(-1);
