const levels = ['Easy', 'Medium', 'Hard'];
const perLevel = 5;

export function showQuiz({ main, show, escape, day, data, submit }) {
  const { questions } = data;
  const lesson = '#day/' + day.day;
  show(`<section class="quiz-page">
    <a class="back" href="${lesson}/learn">← Lesson</a>
    <header class="quiz-heading"><p class="eyebrow">Day ${day.day} · ${escape(day.title)}</p>
      <h1>Lesson quiz</h1><p>Choose one answer per question. Review the explanations after you submit.</p></header>
    <div class="quiz-toolbar">
      <div class="quiz-levels" role="group" aria-label="Difficulty">${levels.map((level, index) =>
        `<button class="button" type="button" data-level="${index}" aria-controls="quiz-level-${index}" aria-pressed="${index === 0}">${level}</button>`).join('')}</div>
      <p class="quiz-history" id="quiz-history"></p>
    </div>
    <div class="quiz-completion"><progress id="quiz-progress" max="${questions.length}" value="0" aria-label="Questions answered"></progress>
      <span id="quiz-answered">0 of ${questions.length} answered</span></div>
    <section id="quiz-results" class="panel quiz-results" hidden aria-live="polite"></section>
    <form id="quiz-form">
      ${levels.map((level, levelIndex) => {
        const start = levelIndex * perLevel;
        return `<section id="quiz-level-${levelIndex}" class="quiz-level" aria-label="${level} questions"${levelIndex === 0 ? '' : ' hidden'}>
          ${questions.slice(start, start + perLevel).map(({ question, choices }, offset) => {
            const index = start + offset;
            return `<fieldset class="panel quiz-question" data-question="${index}">
              <legend><span>${index + 1}.</span> ${escape(question)}</legend>
              <div class="quiz-choices">${choices.map((choice, number) =>
                `<label><input type="radio" name="q${index}" value="${number}"><span>${escape(choice)}</span></label>`).join('')}</div>
              <p class="quiz-explanation" hidden></p></fieldset>`;
          }).join('')}</section>`;
      }).join('')}
      <div class="quiz-footer">
        <button class="button" id="quiz-back" type="button" hidden>← Previous difficulty</button>
        <button class="button primary" id="quiz-next" type="button">Next difficulty →</button>
        <button class="button primary" id="quiz-submit" hidden>Check answers</button>
      </div>
      <p id="quiz-status" class="banner" role="status"></p>
    </form>
  </section>`);
  const form = main.querySelector('#quiz-form');
  const levelTabs = [...main.querySelectorAll('[data-level]')];
  const sections = [...main.querySelectorAll('.quiz-level')];
  const fields = [...form.querySelectorAll('[data-question]')];
  const previous = form.querySelector('#quiz-back');
  const next = form.querySelector('#quiz-next');
  const submitButton = form.querySelector('#quiz-submit');
  const status = form.querySelector('#quiz-status');
  const report = main.querySelector('#quiz-results');
  const history = main.querySelector('#quiz-history');
  let record = data.record;
  let selected = 0;
  let graded = false;

  function showLevel(index) {
    selected = index;
    sections.forEach((section, position) => { section.hidden = position !== index; });
    levelTabs.forEach((tab, position) => tab.setAttribute('aria-pressed', String(position === index)));
    previous.hidden = index === 0;
    next.hidden = index === levels.length - 1;
    submitButton.hidden = graded || !next.hidden;
  }

  function moveTo(index) {
    showLevel(index);
    fields[index * perLevel].querySelector('input').focus();
  }

  function updateCount() {
    const count = form.querySelectorAll('input:checked').length;
    main.querySelector('#quiz-progress').value = count;
    main.querySelector('#quiz-answered').textContent = count + ' of ' + questions.length + ' answered';
  }

  function updateHistory() {
    history.textContent = record ? 'Best ' + record.bestScore + '/' + questions.length + ' · Attempts ' + record.attempts : '';
  }

  function resetQuiz() {
    graded = false;
    form.reset();
    fields.forEach(field => {
      field.querySelector('.quiz-explanation').hidden = true;
      field.querySelectorAll('[data-answer]').forEach(label => { delete label.dataset.answer; });
      field.querySelectorAll('input').forEach(input => { input.disabled = false; });
    });
    report.hidden = true;
    status.textContent = '';
    updateCount();
    moveTo(0);
  }

  levelTabs.forEach((tab, index) => tab.addEventListener('click', () => showLevel(index)));
  previous.addEventListener('click', () => moveTo(selected - 1));
  next.addEventListener('click', () => moveTo(selected + 1));
  form.addEventListener('change', updateCount);
  updateHistory();

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (graded || submitButton.disabled) return;
    const values = new FormData(form);
    const answers = questions.map((_, index) => values.get('q' + index));
    const firstMissing = answers.indexOf(null);
    if (firstMissing !== -1) {
      showLevel(Math.floor(firstMissing / perLevel));
      fields[firstMissing].querySelector('input').focus();
      status.textContent = 'Answer question ' + (firstMissing + 1) + ' before checking your quiz.';
      return;
    }
    submitButton.disabled = true;
    // Keep the submitted selections fixed while the server grades them.
    fields.forEach(field => field.querySelectorAll('input').forEach(input => { input.disabled = true; }));
    status.textContent = 'Checking answers…';
    try {
      const result = await submit(answers.map(Number));
      if (!form.isConnected) return;
      graded = true;
      record = result.record || record;
      updateHistory();
      result.results.forEach(({ correct, correctIndex, explanation }, index) => {
        const field = fields[index];
        const labels = field.querySelectorAll('.quiz-choices label');
        labels[correctIndex].dataset.answer = 'correct';
        if (!correct) labels[Number(answers[index])].dataset.answer = 'incorrect';
        const feedback = field.querySelector('.quiz-explanation');
        feedback.textContent = (correct ? 'Correct. ' : 'Correct answer: ' + questions[index].choices[correctIndex] + '. ') + explanation;
        feedback.hidden = false;
      });
      const scores = levels.map((level, index) => {
        const start = index * perLevel;
        const count = result.results.slice(start, start + perLevel).filter(item => item.correct).length;
        return `<span>${level} <strong>${count}/${perLevel}</strong></span>`;
      }).join('');
      report.innerHTML = `<h2 tabindex="-1">${result.score} of ${questions.length} correct</h2><div class="quiz-scores">${scores}</div>
        ${result.reviewCount ? `<p>Your five-minute review includes ${result.reviewCount} ${result.reviewCount === 1 ? 'concept' : 'concepts'} from this attempt. New prompts are due tomorrow.</p>` : ''}
        <div class="controls"><button class="button" id="quiz-retake" type="button">Retake quiz</button>
          ${result.reviewCount ? '<a class="button" href="#review">Open review</a>' : ''}
          <a class="button primary" href="${lesson}/practice/exercise-1">Continue to exercises →</a></div>`;
      report.hidden = false;
      report.querySelector('#quiz-retake').addEventListener('click', resetQuiz);
      showLevel(0);
      report.querySelector('h2').focus();
      status.textContent = '';
    } catch (error) {
      status.textContent = error.message;
    } finally {
      submitButton.disabled = false;
      if (!graded) fields.forEach(field => field.querySelectorAll('input').forEach(input => { input.disabled = false; }));
    }
  });
}
