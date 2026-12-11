// The course content, and what can be looked up from it. Everything here is fixed at build time.
import catalog from '../curriculum/catalog.json' with { type: 'json' };
import lessons from '../curriculum/lessons.json' with { type: 'json' };
import quizzes from '../curriculum/quizzes.json' with { type: 'json' };
import { digest } from './security.mjs';

// One record per learner keeps the daily goal, XP history, review schedule, and placement.
const learnerState = '0:state';
const idsOf = (lesson, tasks = lesson.tasks) => tasks.map(task => `${lesson.day}:${task.id}`);

const exercises = new Set(catalog.lessons.flatMap(lesson => idsOf(lesson)));
const freeActivities = new Set([learnerState, ...catalog.lessons.filter(lesson => lesson.free).flatMap(lesson => idsOf(lesson))]);

export const isExercise = activity => exercises.has(activity);
export const isActivity = activity => activity === learnerState || isExercise(activity);
export const isFreeActivity = activity => freeActivities.has(activity);

// Bonus exercises are optional. The certificate covers the core paths.
export const lessonPlan = catalog.lessons.map(lesson => ({
  day: lesson.day, required: idsOf(lesson, lesson.tasks.filter(task => !task.optional)), certificate: Boolean(lesson.certificate),
}));
export const certificatePlan = lessonPlan.filter(lesson => lesson.certificate).flatMap(lesson => lesson.required);
export const { finalProject } = catalog;

const entry = (collection, id) => id && Object.hasOwn(collection, id) ? collection[id] : null;
export const findLesson = id => entry(lessons, id);
export const findQuiz = id => entry(quizzes, id);

// Public content is turned into text once, then reused for every visitor.
const prepared = new Map();
async function prepare(key, data) {
  if (!prepared.has(key)) {
    const body = JSON.stringify(data);
    prepared.set(key, { body, tag: (await digest(body)).slice(0, 32) });
  }
  return prepared.get(key);
}
export const catalogText = () => prepare('catalog', catalog);
export const freeLessonText = id => prepare(id, lessons[id]);
