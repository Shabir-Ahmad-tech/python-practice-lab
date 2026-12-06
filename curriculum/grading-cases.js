// Each check uses the supplied starter variables or calls the function named in the task.
export const gradingCases = {
  4: { 'exercise-1': { cases: [
    { label: 'Mixed case and extra whitespace', assignments: { heading: JSON.stringify('\tSCIENCE  fair\nSchedule  ') }, expected: 'science-fair-schedule',
      hint: 'Split on any whitespace before joining the words.' },
    { label: 'One word', assignments: { heading: '"  PYTHON  "' }, expected: 'python',
      hint: 'A single word has no hyphens. Use the words that actually came from the heading.' },
  ] } },
  5: { 'exercise-1': { cases: [
    { label: 'A longer queue', assignments: { queue: "['lime', 'plum', 'gold', 'blue', 'red']" },
      expected: "['lime', 'quartz', 'gold']\n['lime', 'plum', 'gold', 'blue', 'red']",
      hint: 'Take only the first three entries and edit the slice, leaving the full queue as it was.' },
    { label: 'Exactly three entries', assignments: { queue: "['ruby', 'ruby', 'onyx']" },
      expected: "['ruby', 'quartz', 'onyx']\n['ruby', 'ruby', 'onyx']",
      hint: 'Replace by position so another entry with the same value stays in place.' },
  ] } },
  6: { 'exercise-1': { cases: [
    { label: 'A different suffix', assignments: { record: "('A2', 'queued')", suffix: "'west'" },
      expected: "('A2', 'queued', 'west')\n3", hint: 'Use the supplied suffix to create a one-item tuple.' },
    { label: 'A longer record', assignments: { record: "('R3', 'ready', 'fragile')", suffix: "'east'" },
      expected: "('R3', 'ready', 'fragile', 'east')\n4", hint: 'Append to the entire tuple and measure the resulting length.' },
  ] } },
  7: { 'exercise-1': { prompt: "Convert the badge list to a set. Add 'Mira' and use discard to remove 'Inez' if present. Print the updated number of unique badges, then print the badges as a list sorted alphabetically.", cases: [
    { label: 'Mira and Inez already on the list', assignments: { badges: "['Inez', 'Mira', 'Inez', 'Bo']" },
      expected: "2\n['Bo', 'Mira']", hint: 'Adding a member that is already present leaves the count alone. Discard Inez whenever she is present.' },
    { label: 'Empty list', assignments: { badges: '[]' }, expected: "1\n['Mira']",
      hint: 'The updates still apply to an empty set.' },
  ] } },
  8: { 'exercise-1': { cases: [
    { label: 'Tape already in stock', assignments: { stock: "{'folders': 3, 'tape': 7}", folders_delivered: '2', clips_delivered: '4' },
      expected: '3\n5 4\n7', hint: 'Return the tape count when its key exists and use 0 only when it is missing.' },
    { label: 'No new folders delivered', assignments: { stock: "{'folders': 8, 'labels': 1, 'tags': 2}", folders_delivered: '0', clips_delivered: '1' },
      expected: '4\n8 1\n0', hint: 'Add the delivered count to the existing folders and preserve all other items.' },
  ] } },
  9: { 'exercise-1': { prompt: "Use if, elif, and else to print one word for the supplied length. Use 'short' below 40 cm, 'standard' from 40 to 60 cm inclusive, and 'long' above 60 cm.", cases: [
    { label: 'Just below the standard range', assignments: { length_cm: '39' }, expected: 'short',
      hint: 'The short range ends just before 40 cm.' },
    { label: 'Lower boundary of the standard range', assignments: { length_cm: '40' }, expected: 'standard',
      hint: 'The standard range includes 40 and 60 cm.' },
    { label: 'Just above the standard range', assignments: { length_cm: '61' }, expected: 'long',
      hint: 'Lengths above 60 cm need their own result.' },
  ] } },
  10: {
    debug: {
      cases: [
        { label: 'Four orders', assignments: { orders: '[2, 8, 1, 4]' }, expected: '15',
          hint: 'Keep total = 0 before the loop so every order adds up.' },
        { label: 'Empty orders', assignments: { orders: '[]' }, expected: '0',
          hint: 'With total = 0 before the loop, an empty list still prints 0.' },
      ],
    },
    'exercise-1': { prompt: 'Use a while loop to build an increasing list of numbers, starting at the value in step and increasing it by 2 each time. Include each value up to and including limit. Print the list, then print its sum on a second line.', cases: [
    { label: 'Limit between two steps', assignments: { step: '2', limit: '7' }, expected: '[2, 4, 6]\n12',
      hint: 'Stop before appending a value that would go past the limit.' },
    { label: 'Start equals the limit', assignments: { step: '8', limit: '8' }, expected: '[8]\n8',
      hint: 'When the first value equals the limit, append it exactly once.' },
  ] } },
  11: { 'exercise-1': { cases: [
    { label: 'A different price and the default fee', call: 'print(repr(quote(9)))', expected: '11',
      hint: 'Return a number computed from the price and the default arguments.' },
    { label: 'Overrides for quantity and delivery', call: 'print(repr(quote(5, quantity=0, delivery=4)))\nprint(repr(quote(4, quantity=2, delivery=0)))',
      expected: '4\n8', hint: 'Use the keyword values given by the caller, including 0 when supplied.' },
  ] } },
  12: { 'exercise-2': { cases: [
    { label: 'Even count with different middle readings', assignments: { readings: '[8, 1, 3, 20]' }, expected: '8.0\n5.5',
      hint: 'Use median() to average the two middle values after ordering. Format each result to one decimal place.' },
    { label: 'Odd count with a negative reading', assignments: { readings: '[10, -4, 3]' }, expected: '3.0\n3.0',
      hint: 'Pass the whole list to both functions, even when it contains a negative reading.' },
  ] } },
  36: { project: { cases: [
    { label: 'Invalid target before the training cutoff', assignments: { csv: JSON.stringify('day,pending,wait\n1,1,4\n2,8,invalid\n3,,8\n4,5,12\n5,2,7\n6,4,11') },
      expected: '3 2\n2.0\n1.0\n14.0\n1.0\nLimitation: only two synthetic test rows.',
      hint: 'Drop invalid targets before splitting, then fit both the baseline and pipeline using the three usable training rows.' },
    { label: 'Missing test feature and different error sizes', assignments: { csv: JSON.stringify('day,pending,wait\n1,2,20\n2,,16\n3,6,12\n4,9,unknown\n5,,16\n6,8,5') },
      expected: '3 2\n5.5\n1.5\n12.0\n3.0\nLimitation: only two synthetic test rows.',
      hint: 'Keep usable test targets even when pending is missing. Predict with the fitted pipeline and calculate the largest error separately from the mean.' },
  ] } },
};
