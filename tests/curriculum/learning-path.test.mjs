import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
const lessons = JSON.parse(readFileSync(new URL('../../curriculum/lessons.json', import.meta.url)));
test('The first ten modules have recall, prediction, modification, and transfer tasks', () => {
  for (let day = 1; day <= 10; day++) {
    const lesson = lessons[day].lesson;
    for (const field of ['recall', 'predict', 'modify', 'transfer', 'criterion']) assert.ok(lesson.learningCycle?.[field], `${day}: ${field}`);
    const recall = lesson.tasks.find(t => t.id === 'recall');
    assert.ok(recall?.expected && recall.starter && recall.optional);
  }
  const first = lessons[1].lesson.tasks.find(t => t.id === 'exercise-1');
  assert.doesNotMatch(first.starter, /\bif\b/);
});
