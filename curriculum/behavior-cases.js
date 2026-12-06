// Expressions are authored Python fixtures, never learner input. Existing named
// starter assignments are replaced; function contracts use direct calls instead.
const c = (assignments, expected, label = 'Changed input', hint = 'Calculate from the supplied values, including boundaries and empty inputs.') => ({ assignments, expected, label, hint });
const call = (source, expected, label = 'Function contract') => ({ call: source, expected, label, hint: 'Return the result for the arguments given by the caller; preserve independent object state.' });
export const behaviorCases = {
  1: {
    'exercise-1': [c({ copies: '0' }, 'Desk closed', 'No copies')],
    'exercise-2': [c({ room: '101', seat: "'0'", open_now: 'None' }, 'int\nstr\nNoneType', 'Different value types')],
    project: [c({ station: "'East'", shelves: '2', slots_per_shelf: '5', open_now: 'False' }, 'Station East\nSlots 10\nOpen False'), c({ shelves: '0' }, 'Station Workshop\nSlots 0\nOpen True', 'Zero shelves')],
  },
  2: {
    'exercise-1': [c({ ride_text: "'0'", transfer_minutes: '1.5' }, '1.5\nfloat')],
    'exercise-2': [c({ counts: '(0, 12, -2, 6)' }, '12 6\n-2 12')],
    project: [c({ first: "'0'", second: "'8'", third: "'2'" }, 'Donations 3\nTotal 10\nLargest 8')],
  },
  3: {
    'exercise-1': [c({ tiles: '24', per_tray: '12' }, '2\n0', 'Exact tray'), c({ tiles: '3', per_tray: '12' }, '0\n3', 'Less than a tray')],
    'exercise-2': [c({ reading: '18' }, 'True\nFalse', 'Inclusive boundary'), c({ reading: '23' }, 'False\nTrue', 'Outside range')],
    project: [c({ crates: '2', kg_per_crate: '10', padding_kg: '5', reserved: 'False' }, 'Weight 25\nFits False\nRoom left 0', 'Full but unreserved')],
  },
  4: {
    'exercise-2': [c({ route: "'xx-go-up-go-end'" }, '3 9\n-up-')],
    project: [c({ record: "' blue bowl | large | 12,25 '" }, 'Blue Bowl (large) - $12.25')],
  },
  5: {
    'exercise-2': [c({ crate: "['clip', 'nut', 'bolt']" }, "fuse\n['tape', 'clip', 'bolt']")],
    project: [c({ picks: "['sleeve', 'sleeve', 'sleeve']", follow_up: "['zip']" }, "Sleeves 2\n['sleeve', 'sleeve', 'zip']\n['sleeve', 'sleeve', 'sleeve']")],
  },
  6: {
    'exercise-2': [c({ racers: "('A', 'B')" }, 'A B\n[]\nFalse', 'Empty middle'), c({ racers: "('A', 'Nico', 'B')" }, "A B\n['Nico']\nTrue")],
    project: [c({ route: "('North', 'Old', 'South', 'West')" }, "('North', 'Museum', 'South', 'West', 'Depot')\n('Museum', 'South', 'West')\n('North', 'Old', 'South', 'West')")],
  },
  7: {
    'exercise-2': [c({ required: "{'tape'}", available: "{'tape', 'brush'}" }, 'True\n[]\nFalse'), c({ required: 'set()', available: 'set()' }, 'True\n[]\nTrue', 'Empty sets')],
    project: [c({ morning: "['A', 'B', 'B']", afternoon: "['B', 'C']" }, 'Unique guests 3\nBoth B\nOne only A C')],
  },
  8: {
    'exercise-2': [c({ pickups: "{'A2': 0, 'Z9': 8}" }, "0\n[('Z9', 8)]\n['A2', 'Z9']")],
    project: [c({ morning: "{'postcard': 0, 'pin': 5}", afternoon: "{'postcard': 2, 'pin': 3}" }, 'Items 2\nTotal units 10\npostcard, pin')],
  },
  9: {
    'exercise-2': [c({ role: "'staff'", seats_left: '0' }, 'waitlist', 'No seats'), c({ role: "'guest'", seats_left: '4' }, 'waitlist', 'Ineligible visitor'), c({ role: "'student'", seats_left: '1' }, 'confirmed')],
    project: [c({ zone: "'regional'", weight_kg: '1', express: 'False' }, 'Zone regional\nFee $9'), c({ weight_kg: '3', express: 'False' }, 'Zone local\nFee $7')],
  },
  10: {
    'exercise-2': [c({ rows: "['A']" }, 'A1\nA3'), c({ rows: '[]' }, '', 'Empty rows')],
    project: [c({ readings: "[0, -2, 5, 'STOP', 100]" }, 'Readings 2\nTotal 3'), c({ readings: "['STOP', 2]" }, 'Readings 0\nTotal 0', 'Stop immediately'), c({ readings: '[]' }, 'Readings 0\nTotal 0', 'Empty batch')],
  },
  11: {
    'exercise-2': [call("print(report())\nprint(report(0, -2, label='Delta'))", 'Total 0\nDelta -2')],
    project: [call("print(subtotal([]))\nprint(invoice([(2, 4)], discount=3))\nprint(invoice([]))", '0\n$5.00\n$0.00')],
  },
  12: {
    'exercise-1': [c({ kilometers: '0.5' }, '500.0')],
    project: [c({ sample_size: '1', seed: '7' }, 'Sample size 1\nUnique 1\nUppercase True')],
  },
  13: {
    'exercise-1': [c({ rows: '[[], [-1, 0], [2, 2]]' }, '[2, 2]'), c({ rows: '[]' }, '[]', 'Empty rows')],
    'exercise-2': [c({ jobs: "[('A', 2), ('B', 1), ('C', 1)]" }, "[('B', 1), ('C', 1), ('A', 2)]\n[('A', 2), ('B', 1), ('C', 1)]", 'Stable ties')],
    project: [c({ menu: "[('a', 200, False), ('b', 150, True)]", discount_cents: '25' }, "[('b', 125)]"), c({ menu: '[]' }, '[]', 'Empty menu')],
  },
  14: {
    'exercise-1': [call("a = make_labeler('X:')\nb = make_labeler('Y:')\nprint(a('Bo'))\nprint(b('Al'))\nprint(a('Cy'))", 'X:Bo\nY:Al\nX:Cy')],
    'exercise-2': [call("@decorate_with('Hi ')\ndef greet(name, suffix='!'):\n    return name + suffix\nprint(greet('Bo', suffix='?'))\nprint(greet.__name__)", 'Hi Bo?\ngreet')],
    project: [c({ gross_kg: '[4, 5, 8]', crate_kg: '2' }, '[3, 6]\nNet kg 9'), c({ gross_kg: '[]' }, '[]\nNet kg 0', 'Empty loads')],
  },
  15: {
    'exercise-1': [c({ sign: "'A'" }, 'A', 'One character'), c({ sign: "''" }, '', 'Empty sign')],
    'exercise-2': [c({ parcel_area: '0' }, '0.0'), c({ parcel_area: '25' }, '5.0')],
    project: [c({ readings: "[('Z', '9', 2), ('X', 'bad', 0), ('Y', '4', 2)]" }, 'Z 4.5\nX ValueError\nY 2.0')],
  },
  16: {
    'exercise-1': [c({ raw_start: "'2028-12-01 23:05'" }, '01/12 23:05')],
    'exercise-2': [c({ checked_on: 'date(2028, 2, 28)', due_on: 'date(2028, 3, 1)' }, 'Days remaining: 2', 'Leap day'), c({ due_on: 'checked_on' }, 'Days remaining: 0')],
    project: [c({ opens_at: "'2027-03-04 23:00'", closes_at: "'2027-03-05 00:00'", cleaning_minutes: '15' }, 'Studio opens: 23:00\nBookable again: 00:15\nMinutes open: 60')],
  },
  17: {
    'exercise-1': [c({ values: "['0', '-3', 'x']" }, '0\n-6\nSkipped: x'), c({ values: '[]' }, '')],
    'exercise-2': [c({ first: "('East', 0)", second: "{'slots': 3, 'room': 'West'}" }, 'East: 0 slots\nWest: 3 slots')],
    project: [c({ shifts: "['Night', 'Early']", entries: "['0', 'x']" }, '1. Night: 0\n2. Early: unknown')],
  },
  18: {
    'exercise-1': [c({ note: "'Readings: +5, -10, 0'" }, '[5, -10, 0]\nSpread: 15')],
    'exercise-2': [c({ candidates: "['AA-000', 'AB-123x', 'ZZ-999', 'ＡB-123', 'AB-１２３']" }, 'AA-000\nZZ-999'), c({ candidates: '[]' }, '')],
    project: [c({ note: "'Plain words #Sun #sun #RAIN'" }, '#rain: 1\n#sun: 2'), c({ note: "'no tags here'" }, '')],
  },
  19: {
    'exercise-1': [c({ note: "'one\\n\\n two three\\n'" }, 'Lines: 2\nWords: 3'), c({ note: "''" }, 'Lines: 0\nWords: 0')],
    'exercise-2': [c({ source: "StringIO('item,count\\nGlue,0\\n\"Box, large\",2\\n')" }, 'Glue: 0\nBox, large: 2')],
    project: [c({ source: "StringIO('item,count\\nBox,0\\nGlue,3\\n')" }, 'Rows: 2\nTotal units: 3'), c({ source: "StringIO('item,count\\n')" }, 'Rows: 0\nTotal units: 0')],
  },
  20: {
    'exercise-2': [c({ response: "{'status': 503, 'body': 'not json'}" }, 'Request failed'), c({ response: "{'status': 200, 'body': '[]'}" }, '')],
    project: [c({ orders: "[('Zero', 0, 8), ('Box', 4, 3)]" }, 'Zero: 0\nBox: 12\nTotal units: 12')],
  },
  21: {
    'exercise-1': [call("a = Sketchbook('A')\nb = Sketchbook('B')\na.add_page('One')\na.add_page('Two')\nassert a.name == 'A'\nassert a.pages == ['One', 'Two']\nassert b.pages == []\nprint('independent pages')", 'independent pages')],
    'exercise-2': [call("x = DeskLabel('East')\nassert isinstance(x, Label)\nprint(x.display())", 'East desk')],
    project: [call("x = Workshop('X', 2)\ny = Workshop('Y', 1)\nassert x.reserve(0) is False\nassert x.reserve(-1) is False\nassert x.reserve(3) is False\nassert x.reserve(2) is True\nassert x.reserve(1) is False\nassert y.reserve(1) is True\nprint('reservation boundaries')", 'reservation boundaries')],
  },
  22: {
    'exercise-1': [c({ html: "'<ul><li>Ignore</li></ul><ul id=\"schedule\"><li> A </li></ul>'" }, 'A')],
    'exercise-2': [c({ html: "'<nav id=\"tools\"><a href=\"/a?q=1\"> A </a></nav><a href=\"/b\">B</a>'" }, 'A -> /a?q=1')],
    project: [c({ html: "'<table id=\"catalog\"><tr><th>Header</th></tr><tr><td> A </td><td>0</td></tr><tr><td>Skip</td></tr></table>'" }, '[{"copies": 0, "name": "A"}]')],
  },
  24: {
    'exercise-1': [c({ waits: '[0, 2, 4, 10]' }, 'Mean: 4.0\nMedian: 3.0')],
    'exercise-2': [c({ readings: 'np.array([[0, -1], [4, 2], [1, 1]])' }, 'Row totals: [-1, 6, 2]\nColumn maxima: [4, 2]')],
    project: [c({ readings: 'np.array([[0., 2.], [4., np.nan]])' }, 'A: mean 2.0, samples 2\nB: mean 2.0, samples 1')],
  },
  25: {
    'exercise-1': [c({ sections: "['Ocean', 'Orbit', 'Forest']", totals: '[3, 0, 2]' }, 'Orbit: 0\nTotal: 5')],
    'exercise-2': [c({ records: "[{'room':'A','seats':15,'open':True}, {'room':'B','seats':50,'open':False}, {'room':'C','seats':20,'open':True}]" }, 'C\nA')],
    project: [c({ source: "StringIO('stall,price,quantity,status\\nZ,2,3,paid\\nA,1.5,2,paid\\nZ,50,9,pending\\n')" }, 'A: 3.00\nZ: 6.00\nTotal: 9.00')],
  },
  26: {
    'exercise-1': [call("print(*room_page(1))\nprint(*room_page(-1))", '200 Lantern Room\n404 Room not found')],
    'exercise-2': [c({ title: "'A < B & C'" }, '<h1>A &lt; B &amp; C</h1>')],
  },
  27: {
    'exercise-1': [c({ documents: "[{'name':'A','seats':20},{'name':'B','seats':19}]" }, 'A')],
    'exercise-2': [c({ documents: "{'m1':{'name':'Camera','checked_out':False},'m2':{'name':'Delete','checked_out':False},'m0':{'name':'Cable','checked_out':False}}" }, 'm0: Cable (available)\nm1: Camera (checked out)')],
    project: [c({ inventory: "[{'_id':'b','name':'B','quantity':2,'active':True},{'_id':'a','name':'A','quantity':2,'active':True},{'_id':'c','name':'C','quantity':0,'active':True}]" }, 'A: 2\nB: 2'), c({ inventory: '[]' }, '')],
  },
  28: {
    'exercise-1': [c({ raw: "'POST /items?q=two HTTP/1.1\\r\\nHost: example.invalid\\r\\n\\r\\n'" }, 'Method: POST\nTarget: /items?q=two\nVersion: HTTP/1.1')],
    'exercise-2': [c({ raw: "'HTTP/1.1 201 Created\\r\\nContent-Type: application/json\\r\\n\\r\\n{\"label\":\"East\"}'" }, 'Status: 201\nType: application/json\nLabel: East')],
    project: [call("print(describe_response({'status':200,'body':'{\"name\":\"East\"}'}))\nprint(describe_response({'status':204,'body':'invalid json'}))\nprint(describe_response({'status':500,'body':'invalid json'}))", 'OK: East\nNo content\nHTTP error: 500')],
  },
  29: {
    'exercise-1': [call("assert get_bookmark(-1) == (404, {'error':'Bookmark not found'})\nbookmarks[8] = {'id':8,'title':'New'}\nassert get_bookmark(8) == (200, bookmarks[8])\nprint('lookup contract')", 'lookup contract')],
    'exercise-2': [call("records.clear()\nfor value in ({}, {'title':None}, {'title':7}, {'title':'  '}):\n    assert create_bookmark(value) == (422, {'error':'Title is required'})\nassert records == []\nassert create_bookmark({'title':'  East  '}) == (201, {'id':1,'title':'East'})\nassert records == [{'id':1,'title':'East'}]\nprint('validation contract')", 'validation contract')],
  },
  30: {
    'exercise-1': [call("print(activity_counts([]))\nprint(activity_counts(['A','A','B','A']))", "{}\n{'A': 3, 'B': 1}")],
    'exercise-2': [call("print(seats_left(0, 0))\nprint(seats_left(3, 7))\nprint(seats_left(12, 1))", '0\n0\n11')],
    project: [c({ capacity_json: "'{\"A\":1,\"B\":0}'", signup_csv: "StringIO('activity,volunteer\\nA,One\\nA,Two\\nUnknown,Three\\n')" }, 'A: 0 open\nB: 0 open\nSkipped rows: 1')],
  },
  31: {
    'exercise-1': [c({ readings: 'np.array([[1, 8], [2, 9]])' }, '(2, 2)\n[8, 9]')],
    'exercise-2': [c({ measurements: 'np.array([[0, 4], [6, 0]])' }, '[[0.0, 8.0], [3.0, 0.0]]')],
    project: [c({ readings: 'np.array([[2, 6], [4, 8], [9, 5]])' }, '(2, 2)\n[3.0, 7.0]\n[[-1.0, -1.0], [1.0, 1.0]]')],
  },
  32: {
    'exercise-1': [c({ readings: "['0', '', '-2', 'x']" }, '1 1 2'), c({ readings: '[]' }, '0 0 0')],
    'exercise-2': [c({ train: "[('x',1)]", evaluation: "[('x',2),('y',3),('y',4)]" }, "['x']\n2"), c({ train: '[]', evaluation: '[]' }, '[]\n0')],
    project: [c({ logs: "[('A','bad',2,4),('A','0',3,8),('A','2',4,9),('B','-1',3,5)]" }, '1\n[[0, 3]]\n[8]'), c({ logs: '[]' }, '0\n[]\n[]')],
  },
  33: {
    'exercise-1': [call("assert ax.get_xlabel() == 'Day'\nassert ax.get_ylabel() == 'Score'\nassert list(ax.lines[0].get_xdata()) == [1,2,3]\nassert list(ax.lines[0].get_ydata()) == [4,6,8]\nprint('line and labels')", 'line and labels')],
    'exercise-2': [call("assert ax.get_xlabel().strip() and ax.get_ylabel().strip()\nassert points.get_offsets().tolist() == [[20.,5.],[23.,8.],[26.,4.]]\nassert points in ax.collections\nprint('scatter and labels')", 'scatter and labels')],
    project: [c({ waits: '[0, 3, 6, 8]' }, '4\n[1, 1, 2]'), call("assert all(a.get_title().strip() and a.get_xlabel().strip() and a.get_ylabel().strip() for a in axes)\nassert list(axes[0].lines[0].get_ydata()) == waits\nassert [p.get_x() for p in axes[1].patches] == [0,3,6]\nprint('two labeled panels')", 'two labeled panels')],
  },
  34: {
    'exercise-1': [c({ a: '[0, 2, 4]', b: '[1, 3, 20]' }, '2.0 8.0\n2.0 3.0')],
    'exercise-2': [c({ actual: 'np.array([0, 4])', predicted: 'np.array([0, 2])' }, '2\n1.00')],
    project: [c({ training: 'np.array([0, 2, 4])', actual: 'np.array([2, 2])', candidate: 'np.array([5, 5])' }, '0.0\n3.0\nbaseline')],
  },
  35: {
    'exercise-1': [c({ X: '[[1],[2],[3],[4]]', y: '[0,0,1,1]' }, '2 2\n[0, 1]')],
    'exercise-2': [c({ X_test: '[[0],[2],[12],[15]]', y_test: '[0,0,1,1]' }, '[0, 0, 1, 1]\n1.00')],
    project: [c({ y_train: '[3, 5, 7, 9]', y_test: '[4, 8]' }, '2.0\n0.0\n10.0')],
  },
  36: {
    'exercise-1': [c({ logs: "pd.DataFrame({'job':['X','Y','Z','W'],'pending':[1,2,3,4],'wait':['?','0','2','4']})" }, "['Y', 'Z']\n['W']")],
    'exercise-2': [c({ train_wait: '[0, 2, 4]', actual_wait: '[2, 4]', model_wait: '[2, 4]' }, '1.0\n0.0')],
  },
};
