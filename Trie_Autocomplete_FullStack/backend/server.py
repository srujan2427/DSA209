from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import json
import mimetypes

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False

class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.word_count = 0

    @staticmethod
    def normalise(text):
        return text.strip().lower()

    def insert(self, word):
        word = self.normalise(word)
        if not word:
            return False
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        if node.is_end:
            return False
        node.is_end = True
        self.word_count += 1
        return True

    def _get_node(self, text):
        node = self.root
        for ch in self.normalise(text):
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search(self, word):
        node = self._get_node(word)
        return node is not None and node.is_end

    def starts_with(self, prefix):
        prefix = self.normalise(prefix)
        return bool(prefix) and self._get_node(prefix) is not None

    def autocomplete(self, prefix):
        prefix = self.normalise(prefix)
        if not prefix:
            return []
        start = self._get_node(prefix)
        if start is None:
            return []
        results = []
        def collect(node, current):
            if node.is_end:
                results.append(current)
            for char in sorted(node.children):
                collect(node.children[char], current + char)
        collect(start, prefix)
        return results

WORDS = """
algorithm algorithms analysis application array artificial assistant autocomplete automation
binary bit browser bug cache calculator character chatbot class code coding compiler computer
computing condition constant data database debugging decision dictionary digital document download
dynamic efficiency encryption engineering example execution file filter function graph hardware
hash heap information input integer internet iteration javascript keyboard language learning linked
list logic machine mathematics memory method model module network node object operating operation
optimisation output password path performance prefix print processor programming python queue recursion
register reliability research resource result search security sequence server software sorting stack
storage string structure student system technology testing text time tree trie tutorial user variable
verification web website word apple apply banana band bank basket bat batch beach beautiful begin
beginner believe best better bicycle biology book bottle box brave build building business calculate
camera campus can cancel capacity capital car care career cat catch celebrate center change chart
check child choice circle city classmate clean clear clock close cloud college color command
communication compare complete computer science connect connection consider contact content control
copy correct course create creative current customer cycle dance danger dark day decide deep degree
design detail develop developer development difference direct discover discussion display divide
doctor drive education effect effort email energy enjoy enter environment equal error event exercise
experience explain explore export family fast feature feedback field file final find finish first focus
folder food form free friend future game generate general get give global goal grade group grow guide
handle happy help history home idea image improve include index install instruction intelligent interface
interview introduce item join journey judge knowledge learn lecture letter library life light limit link
local location login main manage manual map mark material math measure meeting message mobile monitor
month morning move music name natural network news note number office online open operate option order
organise page paper parent parse people phone photo picture plan platform play point practice prepare
present price private problem process product program project prompt property question quick random read
record reduce reference refresh register regular relation remember remove repeat report review role root
route run sample save schedule school section select sentence service set share sheet show simple site
skill smart solve source space speak speed spell start state store study subject submit suggestion support
table task teach team telephone test theory think title tool topic type understand update upload useful
value version video view visit voice wait walk welcome work write year
"""

trie = Trie()
for word in WORDS.split():
    trie.insert(word)

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_json(200, {"ok": True})

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        if parsed.path == "/api/suggest":
            prefix = params.get("prefix", [""])[0]
            self.send_json(200, {"prefix": prefix, "suggestions": trie.autocomplete(prefix)})
        elif parsed.path == "/api/prefix":
            prefix = params.get("value", [""])[0]
            self.send_json(200, {"prefix": prefix, "found": trie.starts_with(prefix)})
        elif parsed.path == "/api/stats":
            self.send_json(200, {"word_count": trie.word_count})
        elif parsed.path == "/api/health":
            self.send_json(200, {"status": "ok", "service": "Trie Autocomplete API"})
        else:
            self.serve_frontend(parsed.path)

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self.send_json(400, {"error": "Invalid JSON request"})
        if parsed.path == "/api/search":
            word = str(payload.get("word", ""))
            self.send_json(200, {"word": word, "found": trie.search(word)})
        elif parsed.path == "/api/insert":
            word = str(payload.get("word", ""))
            inserted = trie.insert(word)
            self.send_json(200, {"word": word, "inserted": inserted, "word_count": trie.word_count})
        else:
            self.send_json(404, {"error": "API endpoint not found"})

    def serve_frontend(self, path):
        relative = "index.html" if path == "/" else path.lstrip("/")
        target = (FRONTEND / relative).resolve()
        if FRONTEND.resolve() not in target.parents and target != FRONTEND.resolve():
            return self.send_json(403, {"error": "Forbidden"})
        if not target.is_file():
            return self.send_json(404, {"error": "File not found"})
        content = target.read_bytes()
        content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", content_type + ("; charset=utf-8" if content_type.startswith("text/") else ""))
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, fmt, *args):
        print("[server]", fmt % args)

if __name__ == "__main__":
    host, port = "127.0.0.1", 8000
    print("Trie Autocomplete running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop the server.")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
