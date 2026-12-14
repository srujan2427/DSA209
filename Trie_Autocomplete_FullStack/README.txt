TRIE AUTOCOMPLETE SYSTEM — FRONTEND + BACKEND
================================================

PROJECT STRUCTURE
Trie_Autocomplete_FullStack/
  frontend/
    index.html       User interface
    style.css        Page design and responsive layout
    app.js           Browser logic and API calls
  backend/
    server.py        Python HTTP server and Trie implementation
  README.txt         Setup and project explanation

TECHNOLOGIES
- Frontend: HTML5, CSS3, JavaScript (Fetch API)
- Backend: Python 3 standard library HTTP server
- Data structure: Trie (prefix tree)
- No third-party packages are required.

RUN ON WINDOWS (VS CODE)
1. Extract the ZIP file.
2. Open the extracted Trie_Autocomplete_FullStack folder in VS Code.
3. Open Terminal.
4. Run:
      python backend/server.py
   If that command does not work, try:
      py backend/server.py
5. Open this address in your browser:
      http://127.0.0.1:8000

IMPORTANT
Keep the terminal running while using the website. The Python server serves both
the frontend files and the API. Do not open index.html directly as a file.

API ENDPOINTS
GET  /api/health
GET  /api/stats
GET  /api/suggest?prefix=comp
GET  /api/prefix?value=comp
POST /api/search   JSON: {"word":"computer"}
POST /api/insert   JSON: {"word":"compiler"}

ASSIGNMENT FEATURES
- Insert: Trie.insert()
- Exact search: Trie.search()
- Prefix search: Trie.starts_with()
- Autocomplete: Trie.autocomplete() using depth-first traversal
- Input is normalised to lowercase.
- Duplicate words are ignored.
- Initial vocabulary contains more than 100 entries.

COMPLEXITY
Let L be the number of characters in a word or prefix, and V the number of Trie
nodes visited while collecting suggestions.
- Insertion: O(L)
- Exact search: O(L)
- Prefix search: O(L)
- Autocomplete: O(L + V)
