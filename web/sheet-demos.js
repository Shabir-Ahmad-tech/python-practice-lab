const sales = [
  ['Mon', 'Tea', 12], ['Tue', 'Coffee', 19], ['Wed', 'Tea', 8],
  ['Thu', 'Coffee', 16], ['Fri', 'Tea', 15], ['Sat', 'Coffee', 26],
];
const salesCSV = ['day,drink,cups', ...sales.map(row => row.join(','))].join('\n');
const salesSetup = [
  'from io import StringIO',
  'import pandas as pd',
  'df = pd.read_csv(StringIO(' + JSON.stringify(salesCSV) + '))',
];
const signal = [2, 1, 4, 3];
const kernel = [1, 2, 1];
const array = Array.from({ length: 6 }, (_, index) => index + 1);
const python = (...lines) => lines.join('\n');
const asPython = value => JSON.stringify(value);
const grid = (headers, rows) => ({ headers, rows });
const shape = (values, count) => Array.from({ length: values.length / count },
  (_, index) => values.slice(index * count, (index + 1) * count));

export const demos = {
  python: {
    title: 'Filter a list of daily totals',
    label: 'Minimum cups',
    choices: [['0', 'Show every day'], ['12', '12 cups or more'], ['20', '20 cups or more']],
    demo(value) {
      const minimum = Number(value);
      const daily = sales.map(([day, , cups]) => [day, cups]);
      const matching = daily.filter(([, cups]) => cups >= minimum);
      return {
        code: python('daily = ' + asPython(daily), 'minimum = ' + minimum,
          'matching = [(day, cups) for day, cups in daily if cups >= minimum]',
          'for day, cups in matching:', '    print(f"{day}: {cups} cups")'),
        preview: grid(['Day', 'Cups'], matching),
        insight: 'The list comprehension unpacks each pair and keeps the days that meet the minimum.',
      };
    },
  },
  numpy: {
    title: 'Reshape the same six values',
    label: 'Array shape',
    package: 'numpy',
    choices: [['2', '3 rows × 2 columns'], ['3', '2 rows × 3 columns'], ['6', '1 row × 6 columns']],
    demo(value) {
      const columns = Number(value);
      const rows = shape(array, columns);
      return {
        code: python('import numpy as np', 'a = np.arange(1, 7).reshape(' + rows.length + ', ' + columns + ')',
          'print(a)', 'print("Shape:", a.shape)', 'print("Column totals:", a.sum(axis=0))'),
        preview: grid(rows[0].map((_, index) => 'Col ' + index), rows),
        insight: 'reshape keeps all six values in order. axis=0 adds down each column.',
      };
    },
  },
  scipy: {
    title: 'Change what convolution keeps',
    label: 'Convolution mode',
    package: 'scipy',
    choices: [['full', 'Full overlap range'], ['same', 'Same length as input'], ['valid', 'Complete overlaps only']],
    demo(mode) {
      const full = Array(signal.length + kernel.length - 1).fill(0);
      signal.forEach((sample, index) => kernel.forEach((weight, offset) => {
        full[index + offset] += sample * weight;
      }));
      const bounds = { full: [0, full.length], same: [1, 5], valid: [2, 4] };
      const values = full.slice(...bounds[mode]);
      return {
        code: python('from scipy import signal', 'x = ' + asPython(signal), 'kernel = ' + asPython(kernel),
          'print(signal.convolve(x, kernel, mode=' + asPython(mode) + '))'),
        preview: grid(['Output position', 'Value'], values.map((sample, index) => [index, sample])),
        insight: 'The output has ' + values.length + ' values. Each one is a weighted sum from a different overlap.',
      };
    },
  },
  pandas: {
    title: 'Summarize café sales by drink',
    label: 'Table operation',
    package: 'pandas',
    choices: [['sum', 'Total cups'], ['mean', 'Average cups'], ['count', 'Number of rows'],
      ['rolling', 'Three-day rolling mean'], ['join', 'Join a price table']],
    demo(operation) {
      if (operation === 'rolling') {
        const rows = sales.map(([day, , cups], index) => {
          const window = sales.slice(Math.max(0, index - 2), index + 1);
          const average = window.reduce((sum, row) => sum + row[2], 0) / window.length;
          return [day, cups, index < 2 ? 'Missing' : Number(average.toFixed(2))];
        });
        return {
          code: python(...salesSetup, 'df["moving_mean"] = df["cups"].rolling(3).mean().round(2)',
            'print(df[["day", "cups", "moving_mean"]].to_string(index=False))'),
          preview: grid(['Day', 'Cups', 'Three-day mean'], rows),
          insight: 'Each result includes the current day and its two predecessors. The first two windows are incomplete.',
        };
      }
      if (operation === 'join') {
        const prices = { Tea: 2, Coffee: 3 };
        return {
          code: python(...salesSetup, 'menu = pd.DataFrame({"drink": ["Tea", "Coffee"], "price": [2, 3]})',
            'joined = df.merge(menu, how="left", on="drink")',
            'joined["revenue"] = joined["cups"] * joined["price"]',
            'print(joined.to_string(index=False))'),
          preview: grid(['Day', 'Drink', 'Cups', 'Price', 'Revenue'],
            sales.map(([day, drink, cups]) => [day, drink, cups, prices[drink], cups * prices[drink]])),
          insight: 'A left join keeps each sales row and attaches its menu price before calculating revenue.',
        };
      }
      const rows = ['Coffee', 'Tea'].map(drink => {
        const cups = sales.filter(row => row[1] === drink).map(row => row[2]);
        const total = cups.reduce((sum, value) => sum + value, 0);
        return [drink, { sum: total, mean: Number((total / cups.length).toFixed(2)), count: cups.length }[operation]];
      });
      return {
        code: python(...salesSetup, 'print(df.groupby("drink")["cups"].' + operation + '().round(2))'),
        preview: grid(['Drink', { sum: 'Total cups', mean: 'Average cups', count: 'Rows' }[operation]], rows),
        insight: 'Six sales entries become two groups. Each calculation works on one group at a time.',
      };
    },
  },
  'time-series': {
    title: 'Roll six dates into larger intervals',
    label: 'Resampling interval',
    package: 'pandas',
    choices: [['D', 'Daily'], ['2D', 'Every 2 days'], ['W', 'Weekly']],
    demo(frequency) {
      const cups = sales.map(row => row[2]);
      const groups = shape(cups, { D: 1, '2D': 2, W: 6 }[frequency]);
      const rows = groups.map((group, index) => {
        const day = frequency === 'W' ? 11 : 5 + index * group.length;
        return ['2026-01-' + String(day).padStart(2, '0'), group.reduce((sum, value) => sum + value, 0)];
      });
      return {
        code: python('import pandas as pd', 'dates = pd.date_range("2026-01-05", periods=6, freq="D")',
          'cups = pd.Series(' + asPython(cups) + ', index=dates)',
          'print(cups.resample(' + asPython(frequency) + ').sum())'),
        preview: grid(['Bucket label', 'Total cups'], rows),
        insight: frequency === 'W' ? 'The weekly label marks Sunday, the end of this bucket.'
          : 'Each label marks the start of a bucket. The overall total stays the same.',
      };
    },
  },
  matplotlib: {
    title: 'Compare bars and a line',
    label: 'Chart type',
    package: 'matplotlib',
    choices: [['bar', 'Bar chart'], ['plot', 'Line chart']],
    demo(type) {
      const days = sales.map(row => row[0]);
      const cups = sales.map(row => row[2]);
      return {
        code: python('import matplotlib.pyplot as plt', 'days = ' + asPython(days), 'cups = ' + asPython(cups),
          'fig, ax = plt.subplots()', 'ax.' + type + '(days, cups, label="Cups")',
          'ax.set(xlabel="Day", ylabel="Cups sold", title="Café sales")', 'ax.legend()',
          'fig.savefig("sales.png")', 'print("Cups sold:", cups)', 'plt.close(fig)'),
        preview: { chart: type, labels: days, values: cups },
        insight: 'Both charts use the same values. Bars help compare days. A line emphasizes change over time.',
      };
    },
  },
  'scikit-learn': {
    title: 'Choose what the model should learn',
    label: 'Learning task',
    package: 'scikit-learn',
    choices: [['classify', 'Predict a category'], ['regress', 'Predict a quantity'], ['cluster', 'Find groups without labels']],
    demo(task) {
      const train = [[1], [2], [3], [7], [8], [9]];
      const test = [[2.5], [7.5]];
      const options = {
        classify: {
          imports: 'from sklearn.neighbors import KNeighborsClassifier',
          fit: 'model = KNeighborsClassifier(n_neighbors=3).fit(X_train, ["Tea"] * 3 + ["Coffee"] * 3)',
          header: 'Predicted drink',
          predictions: ['Tea', 'Coffee'],
          insight: 'Classification predicts a known label. Each held-out point receives the majority label of its three nearest training points.',
        },
        regress: {
          imports: 'from sklearn.linear_model import LinearRegression',
          fit: 'model = LinearRegression().fit(X_train, [3, 5, 7, 15, 17, 19])',
          displayPrecision: '.round(2)',
          header: 'Predicted cups',
          predictions: [6, 16],
          insight: 'Regression predicts a number. The model fits a line to the labeled training values, then evaluates it at each held-out input.',
        },
        cluster: {
          imports: python('import numpy as np', 'from sklearn.cluster import KMeans'),
          fit: 'model = KMeans(n_clusters=2, init=np.array([[2.0], [8.0]]), n_init=1, random_state=0).fit(X_train)',
          header: 'Assigned group',
          predictions: [0, 1],
          insight: 'Clustering discovers groups from the training measurements without target labels. New points join their nearest center.',
        },
      };
      const selected = options[task];
      return {
        code: python(selected.imports, 'X_train = ' + asPython(train), 'X_test = ' + asPython(test),
          selected.fit, 'predictions = model.predict(X_test)' + (selected.displayPrecision || ''),
          'for [measurement], prediction in zip(X_test, predictions):',
          '    print(f"{measurement} -> {prediction}")'),
        preview: grid(['Held-out measurement', selected.header],
          test.map(([measurement], index) => [measurement, selected.predictions[index]])),
        insight: selected.insight,
      };
    },
  },
  quandl: {
    title: 'Fetch a slice of a sample dataset',
    label: 'Requested period',
    package: 'pandas',
    choices: [['05', 'All six days'], ['08', 'From Thursday'], ['10', 'Saturday only']],
    demo(day) {
      const start = '2026-01-' + day;
      const rows = sales.map((row, index) => ['2026-01-' + String(index + 5).padStart(2, '0'), row[2]]);
      const matching = rows.filter(row => row[0] >= start);
      return {
        code: python('import pandas as pd', '# Simulated dataset response for practice.',
          'data = pd.DataFrame({"date": ' + asPython(rows.map(row => row[0]))
            + ', "cups": ' + asPython(rows.map(row => row[1])) + '})',
          'data["date"] = pd.to_datetime(data["date"])', 'data = data.set_index("date")',
          'print(data.loc[' + asPython(start) + ':])'),
        preview: grid(['Date', 'Cups'], matching),
        insight: 'This uses sample data from the lab. A live Nasdaq Data Link request uses an eligible dataset and your own account.',
      };
    },
  },
};
