export const browserOpenings = {
  1: {
    code: 'minutes = 3 * 25\nprint("Study minutes:", minutes)',
    output: 'Study minutes: 75',
  },
  10: {
    code: 'readings = [2, 4, 6]\ntotal = 0\nfor reading in readings:\n    total += reading\nprint(total)',
    output: '12',
    intro: 'Click Step to watch total update, then move print(total) inside the loop and predict what appears.',
  },
  12: {
    code: 'from conversion import minutes_to_seconds as to_seconds\n\nprint(to_seconds(3))',
    files: { 'conversion.py': 'def minutes_to_seconds(minutes):\n    return minutes * 60\n' },
    output: '180',
  },
  20: {
    code: 'import sys\nfrom importlib.util import find_spec\n\nprint("Python major version:", sys.version_info.major)\nprint("statistics is available:", find_spec("statistics") is not None)',
    output: 'Python major version: 3\nstatistics is available: True',
  },
  22: {
    code: 'from xml.etree.ElementTree import fromstring\n\npage = fromstring("<main><p>Morning session</p><p>Evening session</p></main>")\nsessions = [paragraph.text for paragraph in page.findall("p")]\nprint(sessions)',
    output: "['Morning session', 'Evening session']",
  },
  23: {
    code: 'import sys\n\nprint("Interpreter:", sys.executable)\nprint("Active prefix:", sys.prefix)\nprint("Base prefix:", sys.base_prefix)\nprint("In a virtual environment:", sys.prefix != sys.base_prefix)',
  },
  26: {
    code: 'def home():\n    return "Welcome to the study room"\n\nroutes = {"/": home}\npath = "/"\nprint(routes[path]())',
    output: 'Welcome to the study room',
    intro: 'Try a small route simulation in Python. The local commands below start Flask on your computer.',
  },
  27: {
    code: 'rooms = [{"_id": "r1", "name": "Loft", "seats": 18},\n         {"_id": "r2", "name": "Studio", "seats": 6}]\n\nfor room in rooms:\n    if room["seats"] >= 8:\n        print(room["name"], room["seats"])',
    output: 'Loft 18',
    intro: 'Try filtering two sample documents stored as Python dictionaries.',
  },
  28: {
    code: 'contract = {"/rooms": "200 List of rooms", "/rooms/1": "200 Single room or 404"}\n\npath = "/rooms"\nprint(contract[path])',
    output: '200 List of rooms',
  },
  29: {
    code: 'def health():\n    return {"ready": True}\n\nroutes = {("GET", "/health"): health}\nhandler = routes[("GET", "/health")]\nprint(handler())',
    output: "{'ready': True}",
    intro: 'Try a small route simulation in Python. The local example uses FastAPI to serve the same route over HTTP.',
  },
  30: {
    code: 'def available(capacity, booked):\n    return max(0, capacity - booked)\n\nassert available(8, 3) == 5\nassert available(8, 10) == 0\nprint("Both capacity checks passed.")',
    output: 'Both capacity checks passed.',
  },
};
