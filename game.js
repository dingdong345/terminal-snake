const canvas = document.querySelector("#game");
const context = canvas.getContext("2d");
const scoreElement = document.querySelector("#score");
const bonusTimerElement = document.querySelector("#bonus-timer");
const menu = document.querySelector("#menu");
const gameOver = document.querySelector("#game-over");
const finalScore = document.querySelector("#final-score");

const gridSize = 24;
const cellSize = canvas.width / gridSize;
const directions = {
  ArrowUp: { x: 0, y: -1 },
  ArrowDown: { x: 0, y: 1 },
  ArrowLeft: { x: -1, y: 0 },
  ArrowRight: { x: 1, y: 0 },
  w: { x: 0, y: -1 },
  s: { x: 0, y: 1 },
  a: { x: -1, y: 0 },
  d: { x: 1, y: 0 },
};

let snake;
let direction;
let nextDirection;
let apple;
let bonus;
let score;
let nextBonusScore;
let gameTimer;
let gameState = "menu";

function randomPosition() {
  return {
    x: Math.floor(Math.random() * gridSize),
    y: Math.floor(Math.random() * gridSize),
  };
}

function positionIsSnake(position) {
  return snake.some((part) => part.x === position.x && part.y === position.y);
}

function placeApple() {
  do {
    apple = randomPosition();
  } while (positionIsSnake(apple));
}

function placeBonus() {
  do {
    bonus = { ...randomPosition(), expiresAt: Date.now() + 15000 };
  } while (positionIsSnake(bonus) || (bonus.x === apple.x && bonus.y === apple.y));
}

function resetGame() {
  snake = [
    { x: 12, y: 12 },
    { x: 11, y: 12 },
    { x: 10, y: 12 },
  ];
  direction = { x: 1, y: 0 };
  nextDirection = direction;
  score = 0;
  nextBonusScore = 10;
  bonus = null;
  placeApple();
  updateScore();
}

function updateScore() {
  scoreElement.textContent = `Score: ${score}`;
  bonusTimerElement.textContent = bonus
    ? `Blue bonus: ${Math.max(0, Math.ceil((bonus.expiresAt - Date.now()) / 1000))}s`
    : "";
}

function drawCell(position, color, label) {
  context.fillStyle = color;
  context.fillRect(
    position.x * cellSize + 2,
    position.y * cellSize + 2,
    cellSize - 4,
    cellSize - 4,
  );
  if (label) {
    context.fillStyle = "#101418";
    context.font = "bold 18px system-ui";
    context.textAlign = "center";
    context.textBaseline = "middle";
    context.fillText(
      label,
      position.x * cellSize + cellSize / 2,
      position.y * cellSize + cellSize / 2,
    );
  }
}

function draw() {
  context.clearRect(0, 0, canvas.width, canvas.height);
  context.strokeStyle = "#26343d";
  context.lineWidth = 1;
  for (let line = 0; line <= gridSize; line += 1) {
    context.beginPath();
    context.moveTo(line * cellSize, 0);
    context.lineTo(line * cellSize, canvas.height);
    context.moveTo(0, line * cellSize);
    context.lineTo(canvas.width, line * cellSize);
    context.stroke();
  }

  drawCell(apple, "#e65050", "A");
  if (bonus) drawCell(bonus, "#4d9dff", "O");
  snake.forEach((part, index) => drawCell(part, "#65d66f", index === 0 ? "@" : "#"));
}

function endGame() {
  clearInterval(gameTimer);
  gameState = "game-over";
  finalScore.textContent = `Score: ${score}`;
  gameOver.classList.remove("hidden");
}

function tick() {
  if (bonus && Date.now() >= bonus.expiresAt) bonus = null;
  direction = nextDirection;
  const head = snake[0];
  const newHead = { x: head.x + direction.x, y: head.y + direction.y };
  const hitsWall =
    newHead.x < 0 ||
    newHead.x >= gridSize ||
    newHead.y < 0 ||
    newHead.y >= gridSize;
  const hitsSelf = snake.some((part) => part.x === newHead.x && part.y === newHead.y);

  if (hitsWall || hitsSelf) {
    endGame();
    return;
  }

  snake.unshift(newHead);
  if (newHead.x === apple.x && newHead.y === apple.y) {
    score += 1;
    placeApple();
  } else if (bonus && newHead.x === bonus.x && newHead.y === bonus.y) {
    score += 5;
    bonus = null;
  } else {
    snake.pop();
  }

  if (!bonus && score >= nextBonusScore) {
    placeBonus();
    nextBonusScore += 10;
  }
  updateScore();
  draw();
}

function startGame() {
  resetGame();
  menu.classList.add("hidden");
  gameOver.classList.add("hidden");
  gameState = "playing";
  draw();
  clearInterval(gameTimer);
  gameTimer = setInterval(tick, 120);
}

function showMenu() {
  clearInterval(gameTimer);
  gameState = "menu";
  gameOver.classList.add("hidden");
  menu.classList.remove("hidden");
}

document.querySelector("#start-button").addEventListener("click", startGame);
document.querySelector("#restart-button").addEventListener("click", startGame);
document.querySelector("#menu-button").addEventListener("click", showMenu);
document.querySelector("#quit-button").addEventListener("click", showMenu);

document.addEventListener("keydown", (event) => {
  const key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
  if (gameState === "menu") {
    if (key === "e" || key === "Enter") startGame();
    if (key === "q" || key === "Escape") showMenu();
    return;
  }
  if (gameState === "game-over") {
    if (key === "r") startGame();
    if (key === "m") showMenu();
    if (key === "q" || key === "Escape") showMenu();
    return;
  }
  if (directions[key]) {
    const newDirection = directions[key];
    if (newDirection.x !== -direction.x || newDirection.y !== -direction.y) {
      nextDirection = newDirection;
    }
    event.preventDefault();
  }
});

resetGame();
draw();
