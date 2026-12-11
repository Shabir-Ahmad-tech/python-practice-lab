// The course outline: paths, chapters, and lessons. Lesson pages load when they are opened.
// A lesson's `day` is its permanent ID, which saved work refers to. `number` is its place in the course.
import { api } from './session.js';

export let catalog;
const lessonById = new Map();
const chapterByNumber = new Map();
const pathById = new Map();

export async function loadCatalog() {
  catalog = await api('catalog');
  for (const lesson of catalog.lessons) lessonById.set(lesson.day, lesson);
  for (const chapter of catalog.chapters) chapterByNumber.set(chapter.number, chapter);
  for (const path of catalog.paths) pathById.set(path.id, path);
}

// Each takes the ID as a number or as text from the address.
export const findLesson = id => lessonById.get(Number(id));
export const findChapter = number => chapterByNumber.get(Number(number));
export const findPath = id => pathById.get(id);

export const corePaths = () => catalog.paths.filter(path => path.kind === 'core');
export const lessonsOf = path => [...path.chapters.flatMap(number => findChapter(number).lessons), path.project].map(findLesson);
export const coreLessons = () => corePaths().flatMap(lessonsOf);
export const required = lesson => lesson.tasks.filter(task => !task.optional);

export const activityOf = (lesson, task) => `${lesson.day}:${task.id}`;
export const lessonUrl = (lesson, card) => '#lesson/' + lesson.day + (card ? '/' + card : '');
// The exercises come after the pages to read.
export const taskUrl = (lesson, task) => lessonUrl(lesson, lesson.learn + lesson.tasks.indexOf(task));

// Finds an exercise from its saved ID, such as 12:ex-3.
export function findExercise(activity) {
  const [day, id] = activity.split(':');
  const lesson = findLesson(day);
  const task = lesson?.tasks.find(item => item.id === id);
  return task ? { lesson, task } : null;
}

const opened = new Map();
export function loadLesson(lesson) {
  if (!opened.has(lesson.day)) {
    const loading = api('lesson?day=' + lesson.day).then(data => data.lesson);
    loading.catch(() => opened.delete(lesson.day));   // try again next time
    opened.set(lesson.day, loading);
  }
  return opened.get(lesson.day);
}
