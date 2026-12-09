import { readFile, writeFile } from 'node:fs/promises';
import { lessons1 } from './lesson-content-1.js';
import { lessons2 } from './lesson-content-2.js';
import { originalTopics1 } from './original-topics-1.js';
import { originalTopics2 } from './original-topics-2.js';
import { topicDrills } from './topic-drills.js';
import { workedTopics } from './lesson-examples.js';
import { openingWalkthroughs } from './lesson-walkthroughs.js';

const file = name => new URL(name, import.meta.url);
const read = async name => JSON.parse(await readFile(file(name), 'utf8'));
const course = [...await read('course.json'), ...await read('ai-course.json'), ...await read('advanced-course.json')];
// Optional stretch and expert challenges for days 1–30, compiled by author/compile.py.
const challenges = await read('challenges.json');

// Four levels of twelve days. Each level has two six-day stages on the course map.
const levels = [[12, 'Beginner'], [24, 'Intermediate'], [36, 'Applied'], [Infinity, 'Advanced']];
const levelFor = day => levels.find(([last]) => day <= last)[1];
// A realistic study time: reading and trying each topic, the quiz, and the three required activities.
const minutesFor = (topics, tasks) => Math.max(30, Math.round((topics * 7 + 12 + tasks * 10) / 5) * 5);
const original = { ...lessons1, ...lessons2 };
const supplements = { ...originalTopics1, ...originalTopics2 };

const topicWalkthroughs = {
  4: [/slic/i, 'Walk through a slice', [['word = "python"', 'p · y · t · h · o · n'], ['start = 1', 'Start at y'], ['stop = 4', 'Stop before o'], ['word[1:4]', 'yth']]],
  7: [/union/i, 'Compare two sets', [['A = {1, 2}', 'Left set'], ['B = {2, 3}', 'Right set'], ['A & B', '{2}'], ['A | B', '{1, 2, 3}']]],
  8: [/keys|reading/i, 'Follow a dictionary lookup', [['scores = {"Mina": 8}', 'Key → value'], ['scores["Mina"]', '8'], ['scores.get("Jin", 0)', '0 · default']]],
  10: [/while/i, 'Follow a countdown', [['count = 3', '3'], ['count -= 1', '2'], ['count -= 1', '1'], ['count -= 1', '0'], ['count > 0', 'False · stop']]],
  13: [/filter/i, 'Filter a list', [['[2, 5, 8]', 'Start with three values'], ['2 > 4', 'Skip 2'], ['5 > 4', 'Keep 5'], ['8 > 4', 'Keep 8'], ['[n for n in values if n > 4]', '[5, 8]']]],
  16: [/format/i, 'From text to a date and back', [['"2027-03-04"', 'Input text'], ['strptime(…, "%Y-%m-%d")', 'A datetime object'], ['strftime("%d/%m")', '"04/03"']]],
  17: [/handle exceptions/i, 'Follow the exception path', [['int("12")', 'Returns 12'], ['int("oops")', 'Raises ValueError'], ['except ValueError:', 'Runs the recovery block']]],
  19: [/JSON/i, 'Trace JSON conversion', [['\'{"ready": true}\'', 'JSON text'], ['json.loads(text)', 'Python dictionary'], ['data["ready"]', 'True']]],
  21: [/change state/i, 'Follow an object’s state', [['counter = Counter()', 'Count starts at 0'], ['counter.add()', 'Count becomes 1'], ['counter.add()', 'Count becomes 2']]],
  24: [/along an axis/i, 'Sum a matrix', [['[[1, 2], [3, 4]]', 'Two rows'], ['grid.sum(axis=0)', '[4, 6] · column totals'], ['grid.sum(axis=1)', '[3, 7] · row totals']]],
  25: [/filter, sort/i, 'Filter and sort rows', [['cups = [4, 2, 5]', 'Three rows'], ['cups >= 4', 'Keep 4 and 5'], ['sort_values(ascending=False)', '5, 4']]],
  28: [/request and response/i, 'Follow a request', [['GET /sales', 'Client asks for sales'], ['200 OK', 'The request succeeds'], ['{"rows": 3}', 'Client receives JSON']]],
};

function walkthrough(lesson, title, index) {
  const trace = lesson.trace && [lesson.traceTitle, lesson.trace];
  if (index === 0) {
    if (openingWalkthroughs[lesson.day]) return openingWalkthroughs[lesson.day];
    if (lesson.topics && trace) return trace;
  }
  if (trace && /for with|adding and combining|defining/i.test(title)) return trace;
  const demo = topicWalkthroughs[lesson.day];
  return demo?.[0].test(title) ? demo.slice(1) : undefined;
}

const lessons = {};
const catalog = course.map(({ topics: aiTopics, ...lesson }) => {
  const { day, title, summary, guide } = lesson;
  lesson.tasks = [...lesson.tasks, ...(challenges[day] ?? [])];
  const topics = (aiTopics ?? [...original[day], ...(supplements[day] ?? [])]).map((topic, index) => ({
    ...topic,
    practice: topic.practice ?? topicDrills[day]?.[index] ?? undefined,
    trace: walkthrough({ ...lesson, topics: aiTopics }, topic.title, index),
  }));
  lesson.level = levelFor(day);
  lesson.minutes = minutesFor(topics.length, lesson.tasks.filter(task => !task.optional && task.kind !== 'local').length);
  const worked = workedTopics[day] ?? [];
  lessons[day] = { lesson, topics, worked, trace: topics[0]?.trace ?? null };
  return {
    day, title, summary, guide, level: lesson.level, minutes: lesson.minutes,
    challenges: lesson.tasks.filter(task => task.id.startsWith('challenge')).length,
    topicTitles: topics.map(topic => topic.title),
    tasks: lesson.tasks.map(({ id, kind, title, optional }) => ({ id, kind, title, optional })),
  };
});

await Promise.all([
  writeFile(file('catalog.json'), JSON.stringify(catalog, null, 2) + '\n'),
  writeFile(file('lessons.json'), JSON.stringify(lessons, null, 2) + '\n'),
]);
