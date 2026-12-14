const API = "";
const searchInput = document.getElementById("searchInput");
const suggestions = document.getElementById("suggestions");
const resultCount = document.getElementById("resultCount");
const message = document.getElementById("message");
const wordCount = document.getElementById("wordCount");

async function request(path, options = {}) {
  const response = await fetch(`${API}/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}

function showMessage(text, type = "") {
  message.textContent = text;
  message.className = `message ${type}`;
}

function renderSuggestions(words) {
  suggestions.innerHTML = "";
  resultCount.textContent = `${words.length} result${words.length === 1 ? "" : "s"}`;
  if (!words.length) {
    suggestions.innerHTML = `<div class="empty-state"><div class="empty-icon">⌕</div><strong>No matching words</strong><span>Try another prefix or add a new word.</span></div>`;
    return;
  }
  words.forEach(word => {
    const button = document.createElement("button");
    button.className = "suggestion";
    button.innerHTML = `<span></span><span class="arrow">Use word ↗</span>`;
    button.firstElementChild.textContent = word;
    button.addEventListener("click", () => {
      searchInput.value = word;
      loadSuggestions();
    });
    suggestions.appendChild(button);
  });
}

async function loadSuggestions() {
  const prefix = searchInput.value.trim();
  if (!prefix) {
    renderSuggestions([]);
    showMessage("Enter a prefix such as comp to see suggestions.");
    return;
  }
  try {
    const data = await request(`/suggest?prefix=${encodeURIComponent(prefix)}`);
    renderSuggestions(data.suggestions);
    showMessage(data.suggestions.length
      ? `${data.suggestions.length} suggestion(s) found for "${prefix}".`
      : `No suggestions found for "${prefix}".`, data.suggestions.length ? "success" : "");
  } catch (error) {
    showMessage(error.message, "error");
  }
}

async function exactSearch() {
  const word = searchInput.value.trim();
  if (!word) return showMessage("Enter a complete word first.", "error");
  try {
    const data = await request("/search", {
      method: "POST", body: JSON.stringify({ word })
    });
    showMessage(data.found ? `"${word}" is stored in the Trie.` : `"${word}" is not stored in the Trie.`,
      data.found ? "success" : "error");
  } catch (error) { showMessage(error.message, "error"); }
}

async function prefixSearch() {
  const prefix = searchInput.value.trim();
  if (!prefix) return showMessage("Enter a prefix first.", "error");
  try {
    const data = await request(`/prefix?value=${encodeURIComponent(prefix)}`);
    showMessage(data.found ? `The prefix "${prefix}" exists.` : `The prefix "${prefix}" does not exist.`,
      data.found ? "success" : "error");
  } catch (error) { showMessage(error.message, "error"); }
}

async function insertWord() {
  const input = document.getElementById("newWord");
  const word = input.value.trim();
  if (!word) return showMessage("Type a word to insert.", "error");
  try {
    const data = await request("/insert", {
      method: "POST", body: JSON.stringify({ word })
    });
    showMessage(data.inserted ? `"${word.toLowerCase()}" inserted successfully.` :
      `"${word.toLowerCase()}" already exists or is invalid.`, data.inserted ? "success" : "");
    if (data.inserted) {
      input.value = "";
      await refreshStats();
      await loadSuggestions();
    }
  } catch (error) { showMessage(error.message, "error"); }
}

async function refreshStats() {
  try {
    const data = await request("/stats");
    wordCount.textContent = data.word_count;
  } catch (error) {
    wordCount.textContent = "—";
    showMessage("Cannot connect to backend. Start the Python server.", "error");
  }
}

searchInput.addEventListener("input", loadSuggestions);
document.getElementById("suggestBtn").addEventListener("click", loadSuggestions);
document.getElementById("exactBtn").addEventListener("click", exactSearch);
document.getElementById("prefixBtn").addEventListener("click", prefixSearch);
document.getElementById("insertBtn").addEventListener("click", insertWord);
document.getElementById("newWord").addEventListener("keydown", e => {
  if (e.key === "Enter") insertWord();
});
document.getElementById("clearBtn").addEventListener("click", () => {
  searchInput.value = "";
  renderSuggestions([]);
  showMessage("Search cleared. Enter a prefix to begin.");
  searchInput.focus();
});

refreshStats();
