const TILE_SIZE = 32;
const MAZE_LAYOUT = [
  "#####################",
  "#o........#........o#",
  "#.###.###.#.###.###.#",
  "#...................#",
  "#.###.#.#####.#.###.#",
  "#.....#...#...#.....#",
  "#####.### # ###.#####",
  "    #.#   H   #.#    ",
  "#####.# ## ## #.#####",
  "   ...  #   #  ...   ",
  "#####.# ##### #.#####",
  "    #.#   P   #.#    ",
  "#####.#.#####.#.#####",
  "#.........#.........#",
  "#.###.###.#.###.###.#",
  "#o..#.....#.....#..o#",
  "###.#.#.#####.#.#.###",
  "#.....#...#...#.....#",
  "#.#######.#.#######.#",
  "#...................#",
  "#####################",
];

const ROWS = MAZE_LAYOUT.length;
const COLS = MAZE_LAYOUT[0].length;
const canvas = document.getElementById("gameCanvas");
canvas.width = COLS * TILE_SIZE;
canvas.height = ROWS * TILE_SIZE;
const ctx = canvas.getContext("2d");

const SCIENCE_FACTS = [
  "Photosynthesis: Plants absorb CO2 and sunlight to make glucose.",
  "Respiration & Decomposition: Organisms and microbes return carbon to air and soil.",
  "Ocean Sink: Surface waters dissolve CO2; marine life uses carbon for shells.",
  "Fossil Fuels: Burning coal, oil, and gas releases long-stored carbon rapidly.",
  "Deforestation: Clearing forests reduces CO2 uptake and releases stored biomass carbon.",
];

const QUIZ_QUESTIONS = [
  {
    question: "Which process removes CO2 from the atmosphere using sunlight?",
    options: ["Respiration", "Photosynthesis", "Combustion", "Decomposition"],
    answer: 1,
    explain: "Photosynthesis uses sunlight, water, and CO2 to produce glucose and oxygen.",
  },
  {
    question: "What gas is released when organisms respire or fossil fuels burn?",
    options: ["Nitrogen", "Neon", "Carbon dioxide", "Hydrogen"],
    answer: 2,
    explain: "Both cellular respiration and fossil fuel combustion release CO2.",
  },
  {
    question: "How do oceans act as a major carbon sink?",
    options: [
      "By turning CO2 into rock in seconds",
      "By dissolving CO2 and supporting shell-building life",
      "By blocking sunlight from land plants",
      "By trapping methane in clouds",
    ],
    answer: 1,
    explain: "CO2 dissolves into seawater and is used by marine organisms for calcium carbonate structures.",
  },
  {
    question: "Why does large-scale deforestation affect the carbon cycle?",
    options: [
      "It increases plant CO2 absorption",
      "It stops ocean currents",
      "It lowers CO2 uptake and releases stored carbon",
      "It creates new coal deposits quickly",
    ],
    answer: 2,
    explain: "Fewer trees mean less photosynthesis and more stored carbon entering the atmosphere.",
  },
];

let state;
let quizQueue = [];

function shuffle(arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function createHazards(spawns) {
  const specs = [
    { name: "Fossil Fuel", color: "#ef4444", speed: 2.2 },
    { name: "Deforestation", color: "#a855f7", speed: 2.0 },
    { name: "Wildfire", color: "#f97316", speed: 2.4 },
  ];
  return spawns.map((pos, idx) => {
    const spec = specs[idx % specs.length];
    return {
      startX: pos.x,
      startY: pos.y,
      x: pos.x,
      y: pos.y,
      dx: 0,
      dy: 0,
      color: spec.color,
      speed: spec.speed,
      stabilized: false,
    };
  });
}

function resetGame() {
  const walls = new Set();
  const pellets = new Set();
  const powerPellets = new Set();
  const spawns = [];
  let playerStart = { x: 10, y: 11 };

  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const ch = MAZE_LAYOUT[r][c];
      const key = `${c},${r}`;
      if (ch === "#") walls.add(key);
      else if (ch === ".") pellets.add(key);
      else if (ch === "o") powerPellets.add(key);
      else if (ch === "P") playerStart = { x: c, y: r };
      else if (ch === "H") spawns.push({ x: c, y: r });
    }
  }

  quizQueue = shuffle(QUIZ_QUESTIONS);
  state = {
    walls,
    pellets,
    powerPellets,
    playerStart,
    px: playerStart.x,
    py: playerStart.y,
    pdx: 0,
    pdy: 0,
    queuedDir: { x: 0, y: 0 },
    hazards: createHazards(spawns),
    score: 0,
    lives: 3,
    stabilizedTimer: 0,
    factIndex: 0,
    mode: "PLAYING",
    activeQuiz: null,
  };
  document.getElementById("quiz-modal").classList.add("hidden");
  document.getElementById("end-modal").classList.add("hidden");
  updateHud();
}

function canMove(gx, gy, walls) {
  if (gy === 9 && (gx < 0 || gx >= COLS)) return true;
  return gx >= 0 && gx < COLS && gy >= 0 && gy < ROWS && !walls.has(`${gx},${gy}`);
}

function openQuiz() {
  state.mode = "QUIZ";
  state.pdx = 0;
  state.pdy = 0;
  state.queuedDir = { x: 0, y: 0 };
  if (quizQueue.length === 0) quizQueue = shuffle(QUIZ_QUESTIONS);
  const q = quizQueue.pop();
  state.activeQuiz = q;

  const modal = document.getElementById("quiz-modal");
  const optionsEl = document.getElementById("quiz-options");
  const feedbackEl = document.getElementById("quiz-feedback");
  document.getElementById("quiz-question").textContent = q.question;
  feedbackEl.textContent = "";
  optionsEl.innerHTML = "";

  q.options.forEach((optText, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = `${idx + 1}. ${optText}`;
    btn.addEventListener("click", () => answerQuiz(idx));
    optionsEl.appendChild(btn);
  });

  modal.classList.remove("hidden");
}

function answerQuiz(choiceIdx) {
  if (state.mode !== "QUIZ" || !state.activeQuiz) return;
  const q = state.activeQuiz;
  const feedbackEl = document.getElementById("quiz-feedback");
  if (choiceIdx === q.answer) {
    state.score += 50;
    state.stabilizedTimer = 7.0;
    state.factIndex = 0;
    feedbackEl.textContent = `Correct! +50 pts & 7.0s Sink Active. ${q.explain}`;
  } else {
    state.factIndex = (state.factIndex + 1) % SCIENCE_FACTS.length;
    feedbackEl.textContent = `Not quite. ${q.explain}`;
  }
  updateHud();

  setTimeout(() => {
    document.getElementById("quiz-modal").classList.add("hidden");
    state.activeQuiz = null;
    if (state.pellets.size === 0 && state.powerPellets.size === 0) {
      endGame(true);
    } else {
      state.mode = "PLAYING";
    }
  }, 1300);
}

function endGame(won) {
  state.mode = "ENDED";
  document.getElementById("end-title").textContent = won
    ? "Carbon Cycle Balanced!"
    : "Carbon Imbalance!";
  document.getElementById("end-score").textContent = `Final Carbon Score: ${state.score}`;
  document.getElementById("end-modal").classList.remove("hidden");
}

function updateHud() {
  document.getElementById("score").textContent = `Carbon Score: ${state.score}`;
  document.getElementById("lives").textContent = `Atom Stability (Lives): ${state.lives}`;
  const sinkEl = document.getElementById("sink-status");
  if (state.stabilizedTimer > 0) {
    sinkEl.textContent = `Sink Active: ${state.stabilizedTimer.toFixed(1)}s`;
    sinkEl.style.color = "#38bdf8";
  } else {
    sinkEl.textContent = "Sink Ready: Collect Green Orbs";
    sinkEl.style.color = "#a5b4cb";
  }
  document.getElementById("fact-banner").textContent = `Fact: ${SCIENCE_FACTS[state.factIndex]}`;
}

function stepHazards(dt) {
  for (const h of state.hazards) {
    h.stabilized = state.stabilizedTimer > 0;
    const speed = (h.stabilized ? h.speed * 0.65 : h.speed);
    if (Math.abs(h.x - Math.round(h.x)) < 0.08 && Math.abs(h.y - Math.round(h.y)) < 0.08) {
      const gx = Math.round(h.x);
      const gy = Math.round(h.y);
      h.x = gx;
      h.y = gy;
      const dirs = [
        { x: 1, y: 0 },
        { x: -1, y: 0 },
        { x: 0, y: 1 },
        { x: 0, y: -1 },
      ].filter((d) => canMove(gx + d.x, gy + d.y, state.walls));
      const nonReverse = dirs.filter((d) => !(d.x === -h.dx && d.y === -h.dy));
      const choices = nonReverse.length > 0 ? nonReverse : dirs;
      if (choices.length > 0) {
        const pick = choices[Math.floor(Math.random() * choices.length)];
        h.dx = pick.x;
        h.dy = pick.y;
      }
    }
    h.x += h.dx * speed * dt;
    h.y += h.dy * speed * dt;
    if (h.x < -0.5) h.x = COLS - 0.5;
    else if (h.x > COLS - 0.5) h.x = -0.5;
  }
}

function update(dt) {
  if (state.mode !== "PLAYING") return;

  if (state.stabilizedTimer > 0) {
    state.stabilizedTimer = Math.max(0, state.stabilizedTimer - dt);
    updateHud();
  }

  const gx = Math.round(state.px);
  const gy = Math.round(state.py);
  if (Math.abs(state.px - gx) < 0.14 && Math.abs(state.py - gy) < 0.14) {
    const { x: qx, y: qy } = state.queuedDir;
    if ((qx !== 0 || qy !== 0) && canMove(gx + qx, gy + qy, state.walls)) {
      state.px = gx;
      state.py = gy;
      state.pdx = qx;
      state.pdy = qy;
    }
    if (!canMove(gx + state.pdx, gy + state.pdy, state.walls)) {
      state.px = gx;
      state.py = gy;
      state.pdx = 0;
      state.pdy = 0;
    }
  }

  const playerSpeed = 4.6;
  state.px += state.pdx * playerSpeed * dt;
  state.py += state.pdy * playerSpeed * dt;

  if (state.px < -0.5) state.px = COLS - 0.5;
  else if (state.px > COLS - 0.5) state.px = -0.5;

  const tileKey = `${Math.round(state.px)},${Math.round(state.py)}`;
  if (state.pellets.has(tileKey)) {
    state.pellets.delete(tileKey);
    state.score += 10;
    state.factIndex = (state.factIndex + 1) % SCIENCE_FACTS.length;
    updateHud();
  }
  if (state.powerPellets.has(tileKey)) {
    state.powerPellets.delete(tileKey);
    openQuiz();
    return;
  }

  if (state.pellets.size === 0 && state.powerPellets.size === 0) {
    endGame(true);
    return;
  }

  stepHazards(dt);

  for (const h of state.hazards) {
    const dist = Math.hypot(h.x - state.px, h.y - state.py);
    if (dist < 0.55) {
      if (h.stabilized) {
        state.score += 100;
        h.x = h.startX;
        h.y = h.startY;
        h.dx = 0;
        h.dy = 0;
        updateHud();
      } else {
        state.lives -= 1;
        updateHud();
        if (state.lives <= 0) {
          endGame(false);
        } else {
          state.px = state.playerStart.x;
          state.py = state.playerStart.y;
          state.pdx = 0;
          state.pdy = 0;
          state.queuedDir = { x: 0, y: 0 };
          for (const hz of state.hazards) {
            hz.x = hz.startX;
            hz.y = hz.startY;
            hz.dx = 0;
            hz.dy = 0;
          }
        }
        break;
      }
    }
  }
}

function draw() {
  ctx.fillStyle = "#0c1018";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  for (const key of state.walls) {
    const [wx, wy] = key.split(",").map(Number);
    ctx.fillStyle = "#184480";
    ctx.strokeStyle = "#4287f5";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(wx * TILE_SIZE + 2, wy * TILE_SIZE + 2, TILE_SIZE - 4, TILE_SIZE - 4, 5);
    ctx.fill();
    ctx.stroke();
  }

  ctx.fillStyle = "#f0f5fa";
  for (const key of state.pellets) {
    const [cx, cy] = key.split(",").map(Number);
    ctx.beginPath();
    ctx.arc(cx * TILE_SIZE + TILE_SIZE / 2, cy * TILE_SIZE + TILE_SIZE / 2, 4, 0, Math.PI * 2);
    ctx.fill();
  }

  for (const key of state.powerPellets) {
    const [cx, cy] = key.split(",").map(Number);
    const x = cx * TILE_SIZE + TILE_SIZE / 2;
    const y = cy * TILE_SIZE + TILE_SIZE / 2;
    ctx.fillStyle = "#22c55e";
    ctx.strokeStyle = "#f0f5fa";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x, y, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }

  const px = (state.px + 0.5) * TILE_SIZE;
  const py = (state.py + 0.5) * TILE_SIZE;
  ctx.fillStyle = "#facc15";
  ctx.beginPath();
  ctx.arc(px, py, TILE_SIZE / 2 - 4, 0, Math.PI * 2);
  ctx.fill();

  for (const h of state.hazards) {
    const hx = (h.x + 0.5) * TILE_SIZE;
    const hy = (h.y + 0.5) * TILE_SIZE;
    const r = TILE_SIZE / 2 - 4;
    ctx.fillStyle = h.stabilized ? "#38bdf8" : h.color;
    ctx.beginPath();
    ctx.arc(hx, hy, r, Math.PI, 0);
    ctx.lineTo(hx + r, hy + r);
    ctx.lineTo(hx - r, hy + r);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = "#f0f5fa";
    ctx.beginPath();
    ctx.arc(hx - 4, hy - 2, 3, 0, Math.PI * 2);
    ctx.arc(hx + 4, hy - 2, 3, 0, Math.PI * 2);
    ctx.fill();
  }
}

window.addEventListener("keydown", (e) => {
  if (state.mode === "QUIZ") {
    const idx = ["1", "2", "3", "4"].indexOf(e.key);
    if (idx !== -1) answerQuiz(idx);
    return;
  }
  if (["ArrowLeft", "a", "A"].includes(e.key)) state.queuedDir = { x: -1, y: 0 };
  else if (["ArrowRight", "d", "D"].includes(e.key)) state.queuedDir = { x: 1, y: 0 };
  else if (["ArrowUp", "w", "W"].includes(e.key)) state.queuedDir = { x: 0, y: -1 };
  else if (["ArrowDown", "s", "S"].includes(e.key)) state.queuedDir = { x: 0, y: 1 };
});

document.getElementById("restart-btn").addEventListener("click", resetGame);

resetGame();
let lastTime = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - lastTime) / 1000);
  lastTime = now;
  update(dt);
  draw();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);