const TILE = 40;
const MAZE = [
  "####################",
  "#..................#",
  "#.###.###..###.###.#",
  "#..................#",
  "#.###.#.####.#.###.#",
  "#.....#......#.....#",
  "###.#.##.##.##.#.###",
  "#...#..........#...#",
  "#.#.###.####.###.#.#",
  "#..................#",
  "#.###.#.####.#.###.#",
  "#.....#......#.....#",
  "#.###.###..###.###.#",
  "#..................#",
  "####################",
];

const ROWS = MAZE.length;
const COLS = MAZE[0].length;
const canvas = document.getElementById("gameCanvas");
canvas.width = COLS * TILE;
canvas.height = ROWS * TILE;
const ctx = canvas.getContext("2d");

const QUESTIONS = [
  ["Which sphere contains carbon dioxide in the air?", ["Atmosphere", "Geosphere", "Biosphere"], 0],
  ["Which process removes CO2 from the atmosphere?", ["Combustion", "Photosynthesis", "Respiration"], 1],
  ["Which sphere includes oceans and rivers?", ["Biosphere", "Atmosphere", "Hydrosphere"], 2],
  ["Where is carbon stored in rocks and fossil fuels?", ["Geosphere", "Hydrosphere", "Atmosphere"], 0],
  ["What releases carbon when fossil fuels are burned?", ["Photosynthesis", "Combustion", "Condensation"], 1],
  ["How do oceans absorb atmospheric carbon?", ["By dissolving CO2", "By burning coal", "By melting rocks"], 0],
  ["Which process releases carbon when organisms decay?", ["Evaporation", "Photosynthesis", "Decomposition"], 2],
  ["What can excess atmospheric CO2 cause?", ["Global cooling", "Global warming", "Less sunlight"], 1],
  ["Which sphere includes plants and animals?", ["Geosphere", "Hydrosphere", "Biosphere"], 2],
  ["How can climate change affect humans?", ["More extreme heat", "No weather changes", "Less flooding everywhere"], 0],
];

const ENEMY_COLOURS = ["#ff4646", "#b450ff", "#ff9628"];
const INITIAL_ENEMIES = [
  [18, 13],
  [1, 13],
  [18, 1],
];

let walls = new Set();
let particles = new Set();
let shuffledQuestions = [];
let player = { x: 1, y: 1 };
let direction = { x: 0, y: 0 };
let enemies = [];
let score = 0;
let lives = 3;
let collected = 0;
let questionIndex = 0;
let quizActive = false;
let gameOver = false;
let won = false;
let feedback = "";
let moveTimer = 0;
let enemyTimer = 0;

function shuffle(arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function validPosition(x, y) {
  return x >= 0 && x < COLS && y >= 0 && y < ROWS && !walls.has(`${x},${y}`);
}

function resetGame() {
  walls = new Set();
  particles = new Set();

  for (let y = 0; y < ROWS; y++) {
    for (let x = 0; x < COLS; x++) {
      const cell = MAZE[y][x];
      if (cell === "#") walls.add(`${x},${y}`);
      else if (cell === ".") particles.add(`${x},${y}`);
    }
  }

  player = { x: 1, y: 1 };
  direction = { x: 0, y: 0 };
  particles.delete(`${player.x},${player.y}`);

  enemies = INITIAL_ENEMIES.map(([x, y]) => ({ x, y }));
  shuffledQuestions = shuffle(QUESTIONS);

  score = 0;
  lives = 3;
  collected = 0;
  questionIndex = 0;
  quizActive = false;
  gameOver = false;
  won = false;
  feedback = "";
  moveTimer = 0;
  enemyTimer = 0;

  document.getElementById("quiz-modal").classList.add("hidden");
  document.getElementById("end-modal").classList.add("hidden");
  updateHud();
}

function updateHud() {
  document.getElementById("score").textContent = `Score: ${score}`;
  document.getElementById("lives").textContent = `Lives: ${lives}`;
  document.getElementById("quiz-progress").textContent = `Quiz: ${questionIndex}/10`;
  document.getElementById("feedback-bar").textContent = feedback;
}

function openQuiz() {
  if (questionIndex >= shuffledQuestions.length) return;
  quizActive = true;
  const [question, answers] = shuffledQuestions[questionIndex];
  document.getElementById("quiz-question").textContent = question;
  const optionsEl = document.getElementById("quiz-options");
  optionsEl.innerHTML = "";

  answers.forEach((ans, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = `${idx + 1}. ${ans}`;
    btn.addEventListener("click", () => handleQuizAnswer(idx));
    optionsEl.appendChild(btn);
  });

  document.getElementById("quiz-modal").classList.remove("hidden");
}

function handleQuizAnswer(choiceIdx) {
  if (!quizActive || questionIndex >= shuffledQuestions.length) return;
  const [, answers, correct] = shuffledQuestions[questionIndex];

  if (choiceIdx === correct) {
    score += 100;
    feedback = "Correct! +100 points";
  } else {
    lives -= 1;
    feedback = `Correct answer: ${answers[correct]}`;
  }

  questionIndex += 1;
  quizActive = false;
  document.getElementById("quiz-modal").classList.add("hidden");

  if (lives <= 0) {
    gameOver = true;
    showEndModal();
  } else if (particles.size === 0) {
    won = true;
    showEndModal();
  }
  updateHud();
}

function showEndModal() {
  const modal = document.getElementById("end-modal");
  const titleEl = document.getElementById("end-title");
  titleEl.textContent = won ? "YOU SAVED THE PLANET!" : "GAME OVER";
  titleEl.style.color = won ? "#32dc64" : "#ff4646";
  document.getElementById("end-score").textContent = `Final score: ${score}`;
  modal.classList.remove("hidden");
}

function stepGame(dt) {
  if (quizActive || gameOver || won) return;

  moveTimer += dt;
  enemyTimer += dt;

  if (moveTimer >= 150) {
    moveTimer = 0;
    const nx = player.x + direction.x;
    const ny = player.y + direction.y;
    if (validPosition(nx, ny)) {
      player.x = nx;
      player.y = ny;
    }

    const pKey = `${player.x},${player.y}`;
    if (particles.has(pKey)) {
      particles.delete(pKey);
      score += 10;
      collected += 1;
      if (collected % 10 === 0 && questionIndex < shuffledQuestions.length) {
        openQuiz();
      }
      updateHud();
    }
  }

  if (enemyTimer >= 350 && !quizActive) {
    enemyTimer = 0;
    for (let i = 0; i < enemies.length; i++) {
      const e = enemies[i];
      const candidates = [
        [e.x + 1, e.y],
        [e.x - 1, e.y],
        [e.x, e.y + 1],
        [e.x, e.y - 1],
      ].filter(([x, y]) => validPosition(x, y));

      if (candidates.length > 0) {
        let chosen;
        if (Math.random() < 0.45) {
          chosen = candidates.reduce((best, cur) => {
            const dBest = Math.abs(best[0] - player.x) + Math.abs(best[1] - player.y);
            const dCur = Math.abs(cur[0] - player.x) + Math.abs(cur[1] - player.y);
            return dCur < dBest ? cur : best;
          });
        } else {
          chosen = candidates[Math.floor(Math.random() * candidates.length)];
        }
        enemies[i] = { x: chosen[0], y: chosen[1] };
      }
    }
  }

  if (enemies.some((e) => e.x === player.x && e.y === player.y)) {
    lives -= 1;
    player = { x: 1, y: 1 };
    direction = { x: 0, y: 0 };
    enemies = INITIAL_ENEMIES.map(([x, y]) => ({ x, y }));
    feedback = "Watch out! You lost a life.";
    updateHud();
  }

  if (particles.size === 0 && !quizActive && lives > 0) {
    won = true;
    showEndModal();
  }

  if (lives <= 0 && !quizActive) {
    gameOver = true;
    showEndModal();
  }
}

function draw() {
  ctx.fillStyle = "#0a0f19";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.fillStyle = "#2878f0";
  for (const key of walls) {
    const [x, y] = key.split(",").map(Number);
    ctx.beginPath();
    ctx.roundRect(x * TILE, y * TILE, TILE, TILE, 5);
    ctx.fill();
  }

  ctx.fillStyle = "#32dc64";
  for (const key of particles) {
    const [x, y] = key.split(",").map(Number);
    ctx.beginPath();
    ctx.arc(x * TILE + 20, y * TILE + 20, 5, 0, Math.PI * 2);
    ctx.fill();
  }

  // Pac-Man
  const px = player.x * TILE + 20;
  const py = player.y * TILE + 20;
  ctx.fillStyle = "#ffdc00";
  ctx.beginPath();
  ctx.arc(px, py, 16, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#0a0f19";
  ctx.beginPath();
  ctx.moveTo(px, py);
  ctx.lineTo(px + 17, py - 9);
  ctx.lineTo(px + 17, py + 9);
  ctx.closePath();
  ctx.fill();

  // Enemies
  enemies.forEach((e, i) => {
    const cx = e.x * TILE + 20;
    const cy = e.y * TILE + 20;
    const colour = ENEMY_COLOURS[i % ENEMY_COLOURS.length];

    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.arc(cx, cy, 16, Math.PI, 0);
    ctx.lineTo(cx + 16, cy + 15);
    ctx.lineTo(cx - 16, cy + 15);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(cx - 6, cy - 3, 5, 0, Math.PI * 2);
    ctx.arc(cx + 6, cy - 3, 5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#0a0f19";
    ctx.beginPath();
    ctx.arc(cx - 5, cy - 3, 2, 0, Math.PI * 2);
    ctx.arc(cx + 7, cy - 3, 2, 0, Math.PI * 2);
    ctx.fill();
  });
}

window.addEventListener("keydown", (e) => {
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) {
    e.preventDefault();
  }

  if (quizActive) {
    const idx = ["1", "2", "3"].indexOf(e.key);
    if (idx !== -1) handleQuizAnswer(idx);
    return;
  }

  if (!gameOver && !won) {
    if (e.key === "ArrowUp") direction = { x: 0, y: -1 };
    else if (e.key === "ArrowDown") direction = { x: 0, y: 1 };
    else if (e.key === "ArrowLeft") direction = { x: -1, y: 0 };
    else if (e.key === "ArrowRight") direction = { x: 1, y: 0 };
  }
});

document.getElementById("restart-btn").addEventListener("click", resetGame);

resetGame();
let lastTime = performance.now();
function loop(now) {
  const dt = now - lastTime;
  lastTime = now;
  stepGame(dt);
  draw();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
