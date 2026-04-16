const form = document.getElementById("reader-form");
const input = document.getElementById("url-input");
const errorNode = document.getElementById("error");
const readerNode = document.getElementById("reader");
const titleNode = document.getElementById("article-title");
const contentNode = document.getElementById("focus-content");
const progressNode = document.getElementById("progress");
const modeButton = document.getElementById("mode-toggle");

const state = {
  url: "",
  title: "",
  mode: "focus",
  cursor: 0,
  sentences: [],
  chunks: [],
};

function storageKey(url) {
  return `adhd-reader:${url}`;
}

function getUnits() {
  return state.mode === "focus" ? state.sentences : state.chunks.map((chunk) => chunk.join(""));
}

function render() {
  const units = getUnits();
  if (!units.length) {
    contentNode.textContent = "";
    progressNode.textContent = "0/0";
    return;
  }

  state.cursor = Math.min(Math.max(state.cursor, 0), units.length - 1);
  contentNode.innerHTML = `<span class=\"highlight\">${units[state.cursor]}</span>`;
  progressNode.textContent = `${state.cursor + 1}/${units.length}`;
  localStorage.setItem(storageKey(state.url), JSON.stringify({ mode: state.mode, cursor: state.cursor }));
}

function move(delta) {
  state.cursor += delta;
  render();
}

function toggleMode() {
  state.mode = state.mode === "focus" ? "chunk" : "focus";
  render();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorNode.textContent = "";
  const url = input.value.trim();

  const response = await fetch("/api/read", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });

  const payload = await response.json();
  if (!response.ok) {
    errorNode.textContent = payload.detail || "加载失败。下一步：请稍后重试。";
    return;
  }

  state.url = url;
  state.title = payload.title;
  state.sentences = payload.sentences;
  state.chunks = payload.chunks;

  const saved = localStorage.getItem(storageKey(url));
  if (saved) {
    const parsed = JSON.parse(saved);
    state.mode = parsed.mode || "focus";
    state.cursor = parsed.cursor || 0;
  } else {
    state.mode = "focus";
    state.cursor = 0;
  }

  titleNode.textContent = state.title;
  readerNode.hidden = false;
  render();
});

modeButton.addEventListener("click", toggleMode);

document.addEventListener("keydown", (event) => {
  const key = event.key.toLowerCase();
  if (key === "j") move(1);
  if (key === "k") move(-1);
  if (key === "f") toggleMode();
});
