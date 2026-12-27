const SCORE_SECRET = "yeti-loves-round-numbers";

let score = 0;
let round = 0;
let currentCell = null;
let timeoutHandle = null;
let gameActive = false;

function cells() {
  return document.querySelectorAll(".cell");
}

function startGame() {
  score = 0;
  round = 0;
  gameActive = true;
  document.getElementById("score").textContent = score;
  document.getElementById("game-over").classList.add("hidden");
  document.getElementById("result-message").textContent = "";
  nextRound();
}

function nextRound() {
  if (!gameActive) return;
  round++;
  const windowMs = Math.max(1000 * Math.pow(0.75, round - 1), 10);
  cells().forEach((c) => c.classList.remove("active"));
  const list = cells();
  const idx = Math.floor(Math.random() * list.length);
  currentCell = list[idx];
  currentCell.classList.add("active");
  currentCell.innerHTML = '<img src="/static/img/bandit-yeti.png" alt="Bandit Yeti" class="yeti-sprite">';
  clearTimeout(timeoutHandle);
  timeoutHandle = setTimeout(endGame, windowMs);
}

function hitCell(cell) {
  if (!gameActive || cell !== currentCell) return;
  clearTimeout(timeoutHandle);
  score++;
  document.getElementById("score").textContent = score;
  cell.classList.remove("active");
  cell.textContent = "";
  nextRound();
}

async function submitScore(finalScore) {
  const sig = hmacSha256Hex(SCORE_SECRET, String(finalScore));
  const res = await fetch("/api/score", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ score: finalScore, sig }),
  });
  const data = await res.json();
  const resultEl = document.getElementById("result-message");
  if (data.won) {
    resultEl.textContent = data.message + " Redirecting to the vault...";
    setTimeout(() => {
      window.location.href = "/vault";
    }, 1200);
  } else if (data.ok) {
    resultEl.textContent = "Not this time. Nobody beats the Yeti's game.";
  } else {
    resultEl.textContent = "Error: " + data.error;
  }
}

async function endGame() {
  gameActive = false;
  if (currentCell) {
    currentCell.classList.remove("active");
    currentCell.textContent = "";
  }
  document.getElementById("final-score").textContent = score;
  document.getElementById("game-over").classList.remove("hidden");
  await submitScore(score);
}

document.addEventListener("DOMContentLoaded", () => {
  cells().forEach((c) => c.addEventListener("click", () => hitCell(c)));
  document.getElementById("start-btn").addEventListener("click", startGame);
  document.getElementById("retry-btn").addEventListener("click", startGame);
});
