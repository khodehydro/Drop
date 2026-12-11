export type GameStatus = "ready" | "playing" | "paused" | "over";

export type FruitKind =
  | "watermelon"
  | "orange"
  | "apple"
  | "lemon"
  | "pear"
  | "strawberry"
  | "plum"
  | "kiwi";

type Fruit = {
  kind: FruitKind;
  letter: string;
  x: number;
  y: number;
  r: number;
  vx: number;
  vy: number;
  rot: number;
  spin: number;
};

type Bomb = {
  x: number;
  y: number;
  r: number;
  vx: number;
  vy: number;
  rot: number;
  spin: number;
};

type SlicePiece = {
  kind: FruitKind;
  side: -1 | 1;
  x: number;
  y: number;
  r: number;
  vx: number;
  vy: number;
  rot: number;
  spin: number;
  age: number;
};

type Particle = {
  x: number;
  y: number;
  vx: number;
  vy: number;
  r: number;
  color: string;
  age: number;
  life: number;
  rotation: number;
};

type FloatingText = {
  x: number;
  y: number;
  text: string;
  color: string;
  age: number;
  life: number;
  size: number;
};

type TrailPoint = { x: number; y: number; t: number };

export type GameEvent =
  | { type: "fruit"; score: number; best: number; combo: number }
  | { type: "bomb"; lives: number; gameOver: boolean };

export type GameData = {
  status: GameStatus;
  width: number;
  height: number;
  dpr: number;
  score: number;
  best: number;
  lives: number;
  elapsed: number;
  spawnTimer: number;
  bombTimer: number;
  combo: number;
  lastSliceAt: number;
  shakeUntil: number;
  damageFlashUntil: number;
  hitFlashUntil: number;
  seed: number;
  background: HTMLCanvasElement | null;
  fruits: Fruit[];
  bombs: Bomb[];
  pieces: SlicePiece[];
  particles: Particle[];
  floatingTexts: FloatingText[];
  trail: TrailPoint[];
  pointerDown: boolean;
  lastPointer: { x: number; y: number } | null;
};

const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const FRUIT_KINDS: FruitKind[] = [
  "watermelon",
  "orange",
  "apple",
  "lemon",
  "pear",
  "strawberry",
  "plum",
  "kiwi",
];

const FRUIT_COLORS: Record<
  FruitKind,
  { light: string; mid: string; dark: string; juice: string; inside: string }
> = {
  watermelon: {
    light: "#b8e16a",
    mid: "#62a83a",
    dark: "#28602c",
    juice: "#f36550",
    inside: "#f78370",
  },
  orange: {
    light: "#ffd06a",
    mid: "#ff941e",
    dark: "#c84913",
    juice: "#ffb22f",
    inside: "#ffc34c",
  },
  apple: {
    light: "#ff8a64",
    mid: "#e83d35",
    dark: "#932528",
    juice: "#ff6651",
    inside: "#ffe2b0",
  },
  lemon: {
    light: "#fff09b",
    mid: "#f8c944",
    dark: "#c18a1c",
    juice: "#ffd957",
    inside: "#fff2b2",
  },
  pear: {
    light: "#eff082",
    mid: "#b4c747",
    dark: "#657b2c",
    juice: "#d2de61",
    inside: "#f2e8a4",
  },
  strawberry: {
    light: "#ff806b",
    mid: "#e9413e",
    dark: "#9c2032",
    juice: "#f94d49",
    inside: "#ffc6a5",
  },
  plum: {
    light: "#c495d4",
    mid: "#795290",
    dark: "#3f315e",
    juice: "#a86fc1",
    inside: "#eac2d2",
  },
  kiwi: {
    light: "#c4d66b",
    mid: "#83a438",
    dark: "#526d2b",
    juice: "#9fbf48",
    inside: "#dce79a",
  },
};

export function createGame(): GameData {
  return {
    status: "ready",
    width: 0,
    height: 0,
    dpr: 1,
    score: 0,
    best: 0,
    lives: 3,
    elapsed: 0,
    spawnTimer: 0.5,
    bombTimer: 4.5,
    combo: 0,
    lastSliceAt: Number.NEGATIVE_INFINITY,
    shakeUntil: 0,
    damageFlashUntil: 0,
    hitFlashUntil: 0,
    seed: Math.floor(Math.random() * 2_000_000) + 1,
    background: null,
    fruits: [],
    bombs: [],
    pieces: [],
    particles: [],
    floatingTexts: [],
    trail: [],
    pointerDown: false,
    lastPointer: null,
  };
}

export function resizeGame(game: GameData, width: number, height: number, dpr: number) {
  const oldWidth = game.width;
  const oldHeight = game.height;

  if (oldWidth > 0 && oldHeight > 0) {
    const sx = width / oldWidth;
    const sy = height / oldHeight;
    const sr = Math.min(sx, sy);

    game.fruits.forEach((fruit) => {
      fruit.x *= sx;
      fruit.y *= sy;
      fruit.vx *= sx;
      fruit.vy *= sy;
      fruit.r *= sr;
    });
    game.bombs.forEach((bomb) => {
      bomb.x *= sx;
      bomb.y *= sy;
      bomb.vx *= sx;
      bomb.vy *= sy;
      bomb.r *= sr;
    });
    game.pieces.forEach((piece) => {
      piece.x *= sx;
      piece.y *= sy;
      piece.vx *= sx;
      piece.vy *= sy;
      piece.r *= sr;
    });
    game.trail.forEach((point) => {
      point.x *= sx;
      point.y *= sy;
    });
    if (game.lastPointer) {
      game.lastPointer.x *= sx;
      game.lastPointer.y *= sy;
    }
  }

  game.width = width;
  game.height = height;
  game.dpr = dpr;

  const background = document.createElement("canvas");
  background.width = Math.max(1, Math.round(width * dpr));
  background.height = Math.max(1, Math.round(height * dpr));
  const context = background.getContext("2d");
  if (context) {
    context.setTransform(dpr, 0, 0, dpr, 0, 0);
    paintWood(context, width, height);
  }
  game.background = background;
}

export function resetGame(game: GameData, best: number) {
  game.status = "ready";
  game.score = 0;
  game.best = best;
  game.lives = 3;
  game.elapsed = 0;
  game.spawnTimer = 0.5;
  game.bombTimer = 4.5;
  game.combo = 0;
  game.lastSliceAt = Number.NEGATIVE_INFINITY;
  game.shakeUntil = 0;
  game.damageFlashUntil = 0;
  game.hitFlashUntil = 0;
  game.fruits = [];
  game.bombs = [];
  game.pieces = [];
  game.particles = [];
  game.floatingTexts = [];
  game.trail = [];
  game.pointerDown = false;
  game.lastPointer = null;
}

export function startRun(game: GameData, best: number) {
  resetGame(game, best);
  game.status = "playing";
  game.spawnTimer = 0.3;
  game.bombTimer = 4.2;
}

export function updateGame(game: GameData, dt: number, now: number) {
  const step = Math.min(dt, 0.04);
  game.trail = game.trail.filter((point) => now - point.t < 280);

  if (game.status === "playing") {
    game.elapsed += step;
    game.spawnTimer -= step;
    game.bombTimer -= step;

    if (game.spawnTimer <= 0) {
      spawnWave(game);
      game.spawnTimer = randomBetween(game, 0.92, 1.48);
    }

    if (game.bombTimer <= 0 && game.elapsed > 3.5) {
      spawnBomb(game);
      game.bombTimer = randomBetween(game, 5.8, 8.6);
    }

    const gravity = game.height * 1.9;
    game.fruits.forEach((fruit) => {
      fruit.vy += gravity * step;
      fruit.x += fruit.vx * step;
      fruit.y += fruit.vy * step;
      fruit.rot += fruit.spin * step;
    });
    game.bombs.forEach((bomb) => {
      bomb.vy += gravity * step;
      bomb.x += bomb.vx * step;
      bomb.y += bomb.vy * step;
      bomb.rot += bomb.spin * step;
    });

    game.fruits = game.fruits.filter(
      (fruit) => fruit.y < game.height + fruit.r * 2.8 && fruit.x > -fruit.r * 2 && fruit.x < game.width + fruit.r * 2,
    );
    game.bombs = game.bombs.filter(
      (bomb) => bomb.y < game.height + bomb.r * 2.8 && bomb.x > -bomb.r * 2 && bomb.x < game.width + bomb.r * 2,
    );
  }

  if (game.status === "playing" || game.status === "over") {
    game.pieces.forEach((piece) => {
      piece.age += step;
      piece.vy += game.height * 1.5 * step;
      piece.x += piece.vx * step;
      piece.y += piece.vy * step;
      piece.rot += piece.spin * step;
    });
    game.pieces = game.pieces.filter((piece) => piece.age < 1.35 && piece.y < game.height + piece.r * 2);

    game.particles.forEach((particle) => {
      particle.age += step;
      particle.vy += game.height * 0.8 * step;
      particle.x += particle.vx * step;
      particle.y += particle.vy * step;
      particle.rotation += particle.vx * step * 0.018;
    });
    game.particles = game.particles.filter((particle) => particle.age < particle.life);

    game.floatingTexts.forEach((item) => {
      item.age += step;
      item.y -= game.height * 0.16 * step;
    });
    game.floatingTexts = game.floatingTexts.filter((item) => item.age < item.life);
  }
}

export function sliceSegment(
  game: GameData,
  from: { x: number; y: number },
  to: { x: number; y: number },
  now: number,
): GameEvent[] {
  if (game.status !== "playing") return [];

  for (let index = game.bombs.length - 1; index >= 0; index -= 1) {
    const bomb = game.bombs[index];
    if (distanceToSegment(bomb.x, bomb.y, from.x, from.y, to.x, to.y) <= bomb.r * 0.9) {
      game.bombs.splice(index, 1);
      game.lives = Math.max(0, game.lives - 1);
      game.shakeUntil = now + 270;
      game.damageFlashUntil = now + 220;
      game.combo = 0;
      game.lastSliceAt = Number.NEGATIVE_INFINITY;
      emitBurst(game, bomb.x, bomb.y, ["#ffbf52", "#ff7046", "#f04b3e", "#fff0c4"], 24, 260);
      addFloatingText(game, bomb.x, bomb.y - bomb.r, "-1 جان", "#ff7664", 24);

      if (game.lives === 0) game.status = "over";
      return [{ type: "bomb", lives: game.lives, gameOver: game.lives === 0 }];
    }
  }

  const events: GameEvent[] = [];
  for (let index = game.fruits.length - 1; index >= 0; index -= 1) {
    const fruit = game.fruits[index];
    if (distanceToSegment(fruit.x, fruit.y, from.x, from.y, to.x, to.y) > fruit.r * 0.88) continue;

    game.fruits.splice(index, 1);
    const combo = now - game.lastSliceAt < 620 ? game.combo + 1 : 1;
    game.combo = combo;
    game.lastSliceAt = now;

    const points = 10 + Math.max(0, combo - 1) * 5;
    game.score += points;
    game.best = Math.max(game.best, game.score);
    game.hitFlashUntil = now + 90;

    game.pieces.push(
      {
        kind: fruit.kind,
        side: -1,
        x: fruit.x - fruit.r * 0.08,
        y: fruit.y,
        r: fruit.r,
        vx: fruit.vx - randomBetween(game, 70, 150),
        vy: fruit.vy - randomBetween(game, 35, 105),
        rot: fruit.rot,
        spin: fruit.spin - randomBetween(game, 1.8, 4.2),
        age: 0,
      },
      {
        kind: fruit.kind,
        side: 1,
        x: fruit.x + fruit.r * 0.08,
        y: fruit.y,
        r: fruit.r,
        vx: fruit.vx + randomBetween(game, 70, 150),
        vy: fruit.vy - randomBetween(game, 35, 105),
        rot: fruit.rot,
        spin: fruit.spin + randomBetween(game, 1.8, 4.2),
        age: 0,
      },
    );

    const palette = FRUIT_COLORS[fruit.kind];
    emitBurst(game, fruit.x, fruit.y, [palette.juice, palette.inside, "#fff1c8"], 11, 205);
    addFloatingText(game, fruit.x, fruit.y - fruit.r * 0.35, `+${points}`, "#ffe2a4", 22);
    if (combo > 1) {
      addFloatingText(game, fruit.x, fruit.y - fruit.r, `COMBO x${combo}`, "#ffad53", 13);
    }
    events.push({ type: "fruit", score: game.score, best: game.best, combo });
  }
  return events;
}

export function drawGame(context: CanvasRenderingContext2D, game: GameData, now: number) {
  const { width, height, dpr } = game;
  if (!width || !height) return;

  context.setTransform(dpr, 0, 0, dpr, 0, 0);
  context.clearRect(0, 0, width, height);
  if (game.background) {
    context.drawImage(game.background, 0, 0, width, height);
  } else {
    context.fillStyle = "#170e08";
    context.fillRect(0, 0, width, height);
  }

  const shake = Math.max(0, game.shakeUntil - now);
  context.save();
  if (shake > 0) {
    const amount = (shake / 270) * 5.5;
    context.translate(Math.sin(now * 0.08) * amount, Math.cos(now * 0.1) * amount * 0.55);
  }

  if (game.status === "ready") drawAmbientFruit(context, game, now);
  game.fruits.forEach((fruit) => drawFruit(context, fruit));
  game.bombs.forEach((bomb) => drawBomb(context, bomb, now));
  game.pieces.forEach((piece) => drawSlicePiece(context, piece));
  game.particles.forEach((particle) => drawParticle(context, particle));
  game.floatingTexts.forEach((item) => drawFloatingText(context, item));

  if (game.damageFlashUntil > now) {
    const alpha = Math.min(0.18, ((game.damageFlashUntil - now) / 220) * 0.18);
    context.fillStyle = `rgba(206, 38, 32, ${alpha})`;
    context.fillRect(0, 0, width, height);
  } else if (game.hitFlashUntil > now) {
    context.fillStyle = `rgba(255, 246, 219, ${((game.hitFlashUntil - now) / 90) * 0.1})`;
    context.fillRect(0, 0, width, height);
  }
  context.restore();

  drawBlade(context, game.trail, now);
}

function spawnWave(game: GameData) {
  const countRoll = random(game);
  const count = countRoll < 0.32 ? 1 : countRoll < 0.83 ? 2 : 3;
  const baseX = randomBetween(game, game.width * 0.2, game.width * 0.8);
  const radiusBase = Math.min(game.width * 0.103, 44);

  for (let index = 0; index < count; index += 1) {
    const radius = randomBetween(game, radiusBase * 0.76, radiusBase * 1.08);
    const spread = (index - (count - 1) / 2) * radius * 2.25;
    const x = Math.min(game.width - radius, Math.max(radius, baseX + spread));
    const kind = FRUIT_KINDS[Math.floor(random(game) * FRUIT_KINDS.length)];
    const letter = LETTERS[Math.floor(random(game) * LETTERS.length)];

    game.fruits.push({
      kind,
      letter,
      x,
      y: game.height + radius * 1.1,
      r: radius,
      vx: randomBetween(game, -game.width * 0.12, game.width * 0.12) + (index - (count - 1) / 2) * 24,
      vy: -(game.height * randomBetween(game, 1.6, 1.79)),
      rot: randomBetween(game, -0.42, 0.42),
      spin: randomBetween(game, -1.25, 1.25),
    });
  }
}

function spawnBomb(game: GameData) {
  const radius = Math.min(game.width * randomBetween(game, 0.062, 0.078), 34);
  game.bombs.push({
    x: randomBetween(game, game.width * 0.23, game.width * 0.77),
    y: game.height + radius * 1.3,
    r: radius,
    vx: randomBetween(game, -game.width * 0.095, game.width * 0.095),
    vy: -(game.height * randomBetween(game, 1.46, 1.62)),
    rot: randomBetween(game, -0.35, 0.35),
    spin: randomBetween(game, -0.8, 0.8),
  });
}

function emitBurst(game: GameData, x: number, y: number, colors: string[], count: number, speed: number) {
  for (let index = 0; index < count; index += 1) {
    const angle = randomBetween(game, 0, Math.PI * 2);
    const velocity = randomBetween(game, speed * 0.28, speed);
    game.particles.push({
      x,
      y,
      vx: Math.cos(angle) * velocity,
      vy: Math.sin(angle) * velocity - randomBetween(game, 10, 90),
      r: randomBetween(game, 1.8, 5.2),
      color: colors[Math.floor(random(game) * colors.length)],
      age: 0,
      life: randomBetween(game, 0.42, 0.82),
      rotation: angle,
    });
  }
}

function addFloatingText(game: GameData, x: number, y: number, text: string, color: string, size: number) {
  game.floatingTexts.push({ x, y, text, color, age: 0, life: 0.86, size });
}

function paintWood(context: CanvasRenderingContext2D, width: number, height: number) {
  let seed = 82731;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  context.fillStyle = "#110b07";
  context.fillRect(0, 0, width, height);

  let x = -16;
  let plankIndex = 0;
  while (x < width + 16) {
    const plankWidth = 72 + rand() * 31;
    const left = x;
    const right = x + plankWidth;
    const gradient = context.createLinearGradient(left, 0, right, 0);
    gradient.addColorStop(0, "#100906");
    gradient.addColorStop(0.07, "#251408");
    gradient.addColorStop(0.2, plankIndex % 2 === 0 ? "#4b290f" : "#3d220d");
    gradient.addColorStop(0.43, plankIndex % 2 === 0 ? "#38200d" : "#512e12");
    gradient.addColorStop(0.69, plankIndex % 2 === 0 ? "#523012" : "#3d220d");
    gradient.addColorStop(0.92, "#251408");
    gradient.addColorStop(1, "#0d0806");

    context.fillStyle = gradient;
    context.fillRect(left, 0, plankWidth + 1, height);

    context.fillStyle = "rgba(8, 5, 3, 0.46)";
    context.fillRect(left, 0, 3, height);
    context.fillStyle = "rgba(175, 105, 48, 0.11)";
    context.fillRect(left + 4, 0, 1.5, height);

    for (let line = 0; line < 5; line += 1) {
      const grainX = left + rand() * plankWidth;
      const drift = (rand() - 0.5) * 19;
      context.beginPath();
      context.moveTo(grainX, -12);
      context.bezierCurveTo(
        grainX + drift,
        height * 0.29,
        grainX - drift * 0.7,
        height * 0.64,
        grainX + (rand() - 0.5) * 13,
        height + 12,
      );
      context.strokeStyle = line % 2 === 0 ? "rgba(7, 4, 2, 0.22)" : "rgba(224, 146, 67, 0.055)";
      context.lineWidth = line % 2 === 0 ? 1 + rand() * 1.6 : 0.7;
      context.stroke();
    }

    const seamY = height * (0.14 + rand() * 0.72);
    context.beginPath();
    context.moveTo(left + 2, seamY);
    context.bezierCurveTo(left + plankWidth * 0.28, seamY + 4, left + plankWidth * 0.72, seamY - 3, right - 1, seamY + 1);
    context.strokeStyle = "rgba(8, 5, 3, 0.76)";
    context.lineWidth = 3;
    context.stroke();
    context.beginPath();
    context.moveTo(left + 4, seamY + 3);
    context.bezierCurveTo(left + plankWidth * 0.3, seamY + 6, left + plankWidth * 0.75, seamY, right - 2, seamY + 3);
    context.strokeStyle = "rgba(192, 119, 52, 0.17)";
    context.lineWidth = 1;
    context.stroke();

    if (rand() > 0.24) {
      const knotX = left + plankWidth * (0.25 + rand() * 0.5);
      const knotY = height * (0.18 + rand() * 0.65);
      context.beginPath();
      context.ellipse(knotX, knotY, 3 + rand() * 2.5, 9 + rand() * 7, (rand() - 0.5) * 0.12, 0, Math.PI * 2);
      context.strokeStyle = "rgba(9, 5, 3, 0.34)";
      context.lineWidth = 1.3;
      context.stroke();
      context.beginPath();
      context.ellipse(knotX + 1, knotY, 1.2, 4, 0, 0, Math.PI * 2);
      context.strokeStyle = "rgba(210, 139, 70, 0.09)";
      context.stroke();
    }

    x += plankWidth;
    plankIndex += 1;
  }

  const centerLight = context.createRadialGradient(width * 0.52, height * 0.42, width * 0.04, width * 0.52, height * 0.44, Math.max(width, height) * 0.73);
  centerLight.addColorStop(0, "rgba(255, 174, 76, 0.095)");
  centerLight.addColorStop(0.48, "rgba(117, 63, 20, 0.025)");
  centerLight.addColorStop(1, "rgba(0, 0, 0, 0.7)");
  context.fillStyle = centerLight;
  context.fillRect(0, 0, width, height);

  const topShade = context.createLinearGradient(0, 0, 0, height);
  topShade.addColorStop(0, "rgba(0, 0, 0, 0.32)");
  topShade.addColorStop(0.2, "rgba(0, 0, 0, 0.02)");
  topShade.addColorStop(0.78, "rgba(0, 0, 0, 0.02)");
  topShade.addColorStop(1, "rgba(0, 0, 0, 0.38)");
  context.fillStyle = topShade;
  context.fillRect(0, 0, width, height);

  for (let speck = 0; speck < 130; speck += 1) {
    const alpha = rand() * 0.075;
    context.fillStyle = `rgba(255, 196, 122, ${alpha})`;
    context.fillRect(rand() * width, rand() * height, 0.7 + rand() * 1.2, 0.7 + rand() * 1.2);
  }
}

function drawAmbientFruit(context: CanvasRenderingContext2D, game: GameData, now: number) {
  const t = now * 0.001;
  const w = game.width;
  const h = game.height;
  const items: Array<{ x: number; y: number; r: number; kind: FruitKind; letter: string; phase: number; rot: number }> = [
    { x: w * 0.2, y: h * 0.78, r: w * 0.08, kind: "orange", letter: "A", phase: 0.3, rot: -0.12 },
    { x: w * 0.49, y: h * 0.77, r: w * 0.119, kind: "watermelon", letter: "M", phase: 1.4, rot: 0.08 },
    { x: w * 0.79, y: h * 0.79, r: w * 0.082, kind: "pear", letter: "E", phase: 2.1, rot: 0.18 },
    { x: w * 0.75, y: h * 0.62, r: w * 0.057, kind: "lemon", letter: "R", phase: 2.8, rot: -0.3 },
  ];

  items.forEach((item) => {
    context.save();
    context.globalAlpha = 0.89;
    drawFruit(context, {
      kind: item.kind,
      letter: item.letter,
      x: item.x,
      y: item.y + Math.sin(t * 1.2 + item.phase) * 5,
      r: item.r,
      vx: 0,
      vy: 0,
      rot: item.rot + Math.sin(t * 0.65 + item.phase) * 0.07,
      spin: 0,
    });
    context.restore();
  });
}

function drawFruit(context: CanvasRenderingContext2D, fruit: Fruit) {
  context.save();
  context.translate(fruit.x, fruit.y);
  context.rotate(fruit.rot);
  drawFruitBody(context, fruit.kind, fruit.r, fruit.letter);
  context.restore();
}

function drawFruitBody(context: CanvasRenderingContext2D, kind: FruitKind, radius: number, letter?: string) {
  const colors = FRUIT_COLORS[kind];
  context.save();
  context.shadowColor = "rgba(0, 0, 0, 0.42)";
  context.shadowBlur = radius * 0.32;
  context.shadowOffsetY = radius * 0.12;
  fruitPath(context, kind, radius);
  const fill = context.createRadialGradient(-radius * 0.34, -radius * 0.43, radius * 0.08, 0, 0, radius * 1.28);
  fill.addColorStop(0, colors.light);
  fill.addColorStop(0.47, colors.mid);
  fill.addColorStop(1, colors.dark);
  context.fillStyle = fill;
  context.fill();
  context.shadowColor = "transparent";
  context.shadowBlur = 0;
  context.shadowOffsetY = 0;

  context.save();
  fruitPath(context, kind, radius);
  context.clip();

  if (kind === "watermelon") {
    for (let stripe = -2; stripe <= 2; stripe += 1) {
      const stripeX = stripe * radius * 0.39;
      context.beginPath();
      context.moveTo(stripeX - radius * 0.1, -radius * 1.12);
      context.bezierCurveTo(stripeX - radius * 0.28, -radius * 0.47, stripeX + radius * 0.27, radius * 0.34, stripeX + radius * 0.08, radius * 1.12);
      context.strokeStyle = stripe % 2 === 0 ? "rgba(28, 86, 36, 0.74)" : "rgba(35, 103, 43, 0.56)";
      context.lineWidth = radius * 0.13;
      context.lineCap = "round";
      context.stroke();
    }
  } else if (kind === "orange" || kind === "lemon") {
    for (let dot = 0; dot < 23; dot += 1) {
      const angle = (dot * 2.4) % (Math.PI * 2);
      const distance = radius * (0.2 + ((dot * 7) % 10) / 18);
      context.beginPath();
      context.arc(Math.cos(angle) * distance, Math.sin(angle) * distance, Math.max(0.7, radius * 0.018), 0, Math.PI * 2);
      context.fillStyle = "rgba(255, 244, 190, 0.28)";
      context.fill();
    }
  } else if (kind === "strawberry") {
    for (let row = 0; row < 4; row += 1) {
      for (let column = -1; column <= 1; column += 1) {
        const seedX = column * radius * 0.35 + (row % 2) * radius * 0.12;
        const seedY = -radius * 0.28 + row * radius * 0.33;
        context.beginPath();
        context.ellipse(seedX, seedY, radius * 0.035, radius * 0.075, -0.2, 0, Math.PI * 2);
        context.fillStyle = "rgba(255, 228, 154, 0.75)";
        context.fill();
      }
    }
  } else if (kind === "kiwi") {
    context.beginPath();
    context.ellipse(0, 0, radius * 0.46, radius * 0.46, 0, 0, Math.PI * 2);
    context.strokeStyle = "rgba(225, 239, 155, 0.5)";
    context.lineWidth = radius * 0.08;
    context.stroke();
    for (let seed = 0; seed < 9; seed += 1) {
      const angle = (seed / 9) * Math.PI * 2;
      context.beginPath();
      context.ellipse(Math.cos(angle) * radius * 0.34, Math.sin(angle) * radius * 0.34, radius * 0.026, radius * 0.065, angle, 0, Math.PI * 2);
      context.fillStyle = "rgba(40, 46, 22, 0.7)";
      context.fill();
    }
  } else {
    const shine = context.createRadialGradient(-radius * 0.35, -radius * 0.38, 1, -radius * 0.25, -radius * 0.25, radius * 0.9);
    shine.addColorStop(0, "rgba(255, 248, 222, 0.24)");
    shine.addColorStop(1, "rgba(255, 248, 222, 0)");
    context.fillStyle = shine;
    context.fillRect(-radius, -radius, radius * 2, radius * 2);
  }

  const gloss = context.createLinearGradient(-radius * 0.7, -radius * 0.8, radius * 0.2, radius * 0.55);
  gloss.addColorStop(0, "rgba(255, 250, 225, 0.26)");
  gloss.addColorStop(0.34, "rgba(255, 250, 225, 0.055)");
  gloss.addColorStop(1, "rgba(255, 250, 225, 0)");
  context.fillStyle = gloss;
  context.fillRect(-radius, -radius, radius * 2, radius * 2);
  context.restore();

  fruitPath(context, kind, radius);
  context.strokeStyle = "rgba(255, 226, 166, 0.27)";
  context.lineWidth = Math.max(0.8, radius * 0.026);
  context.stroke();

  if (kind === "apple" || kind === "pear" || kind === "watermelon") {
    context.beginPath();
    context.moveTo(0, -radius * 0.68);
    context.quadraticCurveTo(radius * 0.02, -radius * 0.95, radius * 0.16, -radius * 0.99);
    context.strokeStyle = "#4f3519";
    context.lineWidth = Math.max(2, radius * 0.07);
    context.lineCap = "round";
    context.stroke();
    context.beginPath();
    context.moveTo(radius * 0.08, -radius * 0.88);
    context.quadraticCurveTo(radius * 0.36, -radius * 1.08, radius * 0.48, -radius * 0.88);
    context.quadraticCurveTo(radius * 0.25, -radius * 0.75, radius * 0.08, -radius * 0.88);
    context.fillStyle = "#98bd46";
    context.fill();
    context.strokeStyle = "rgba(36, 85, 33, 0.62)";
    context.lineWidth = Math.max(0.8, radius * 0.025);
    context.stroke();
  }

  if (letter) {
    const fontSize = Math.max(14, radius * 0.56);
    context.textAlign = "center";
    context.textBaseline = "middle";
    context.font = `900 ${fontSize}px Arial, sans-serif`;
    context.lineJoin = "round";
    context.lineWidth = Math.max(1.4, radius * 0.065);
    context.strokeStyle = "rgba(25, 20, 12, 0.52)";
    context.strokeText(letter, 0, radius * 0.035);
    context.shadowColor = "rgba(20, 13, 8, 0.28)";
    context.shadowBlur = radius * 0.08;
    context.fillStyle = "#fff3d7";
    context.fillText(letter, 0, radius * 0.035);
  }
  context.restore();
}

function fruitPath(context: CanvasRenderingContext2D, kind: FruitKind, radius: number) {
  context.beginPath();
  if (kind === "apple") {
    context.moveTo(0, -radius * 0.64);
    context.bezierCurveTo(-radius * 0.24, -radius * 0.94, -radius * 0.78, -radius * 0.73, -radius * 0.88, -radius * 0.22);
    context.bezierCurveTo(-radius * 1.02, radius * 0.34, -radius * 0.56, radius * 0.88, -radius * 0.07, radius * 0.94);
    context.quadraticCurveTo(0, radius * 0.9, radius * 0.08, radius * 0.94);
    context.bezierCurveTo(radius * 0.59, radius * 0.87, radius * 1.02, radius * 0.35, radius * 0.88, -radius * 0.22);
    context.bezierCurveTo(radius * 0.76, -radius * 0.75, radius * 0.26, -radius * 0.94, 0, -radius * 0.64);
  } else if (kind === "pear") {
    context.moveTo(0, -radius * 0.86);
    context.bezierCurveTo(-radius * 0.04, -radius * 0.48, -radius * 0.25, -radius * 0.28, -radius * 0.48, -radius * 0.04);
    context.bezierCurveTo(-radius * 1.04, radius * 0.55, -radius * 0.67, radius * 0.97, 0, radius * 0.96);
    context.bezierCurveTo(radius * 0.66, radius * 0.96, radius * 1.03, radius * 0.53, radius * 0.48, -radius * 0.04);
    context.bezierCurveTo(radius * 0.25, -radius * 0.29, radius * 0.04, -radius * 0.49, 0, -radius * 0.86);
  } else if (kind === "lemon") {
    context.moveTo(-radius, 0);
    context.quadraticCurveTo(-radius * 0.7, -radius * 0.78, 0, -radius * 0.7);
    context.quadraticCurveTo(radius * 0.73, -radius * 0.63, radius, 0);
    context.quadraticCurveTo(radius * 0.68, radius * 0.72, 0, radius * 0.69);
    context.quadraticCurveTo(-radius * 0.72, radius * 0.62, -radius, 0);
  } else if (kind === "strawberry") {
    context.moveTo(-radius * 0.66, -radius * 0.42);
    context.bezierCurveTo(-radius * 0.92, -radius * 0.94, -radius * 0.18, -radius * 0.85, 0, -radius * 0.58);
    context.bezierCurveTo(radius * 0.24, -radius * 0.91, radius * 0.91, -radius * 0.82, radius * 0.68, -radius * 0.34);
    context.bezierCurveTo(radius * 0.55, radius * 0.21, radius * 0.18, radius * 0.77, 0, radius * 0.98);
    context.bezierCurveTo(-radius * 0.2, radius * 0.75, -radius * 0.55, radius * 0.2, -radius * 0.66, -radius * 0.42);
  } else if (kind === "plum") {
    context.ellipse(0, 0, radius * 0.82, radius, -0.12, 0, Math.PI * 2);
  } else {
    context.arc(0, 0, radius * 0.9, 0, Math.PI * 2);
  }
  context.closePath();
}

function drawBomb(context: CanvasRenderingContext2D, bomb: Bomb, now: number) {
  context.save();
  context.translate(bomb.x, bomb.y);
  context.rotate(bomb.rot);

  context.beginPath();
  context.moveTo(bomb.r * 0.26, -bomb.r * 0.68);
  context.quadraticCurveTo(bomb.r * 0.48, -bomb.r * 0.98, bomb.r * 0.72, -bomb.r * 1.04);
  context.strokeStyle = "#5d3620";
  context.lineWidth = Math.max(3, bomb.r * 0.11);
  context.lineCap = "round";
  context.stroke();

  const body = context.createRadialGradient(-bomb.r * 0.35, -bomb.r * 0.48, bomb.r * 0.08, 0, 0, bomb.r * 1.12);
  body.addColorStop(0, "#55534b");
  body.addColorStop(0.35, "#282724");
  body.addColorStop(0.76, "#111210");
  body.addColorStop(1, "#050605");
  context.beginPath();
  context.arc(0, 0, bomb.r * 0.82, 0, Math.PI * 2);
  context.fillStyle = body;
  context.shadowColor = "rgba(0, 0, 0, 0.55)";
  context.shadowBlur = bomb.r * 0.38;
  context.shadowOffsetY = bomb.r * 0.16;
  context.fill();
  context.shadowBlur = 0;
  context.shadowOffsetY = 0;
  context.strokeStyle = "rgba(223, 101, 52, 0.72)";
  context.lineWidth = Math.max(2, bomb.r * 0.07);
  context.beginPath();
  context.arc(0, 0, bomb.r * 0.63, -0.18, Math.PI * 1.73);
  context.stroke();

  context.beginPath();
  context.ellipse(-bomb.r * 0.27, -bomb.r * 0.36, bomb.r * 0.13, bomb.r * 0.25, -0.56, 0, Math.PI * 2);
  context.fillStyle = "rgba(255, 255, 231, 0.29)";
  context.fill();
  context.textAlign = "center";
  context.textBaseline = "middle";
  context.font = `900 ${bomb.r * 0.78}px Arial, sans-serif`;
  context.fillStyle = "#ffad45";
  context.shadowColor = "rgba(255, 90, 40, 0.55)";
  context.shadowBlur = bomb.r * 0.18;
  context.fillText("!", 0, bomb.r * 0.12);

  const sparkPulse = 0.65 + Math.sin(now * 0.025) * 0.35;
  context.beginPath();
  context.arc(bomb.r * 0.74, -bomb.r * 1.06, bomb.r * 0.09, 0, Math.PI * 2);
  context.fillStyle = `rgba(255, 222, 122, ${sparkPulse})`;
  context.shadowColor = "#ff8a39";
  context.shadowBlur = bomb.r * 0.42;
  context.fill();
  context.restore();
}

function drawSlicePiece(context: CanvasRenderingContext2D, piece: SlicePiece) {
  const fade = Math.max(0, 1 - piece.age / 1.35);
  context.save();
  context.globalAlpha = fade;
  context.translate(piece.x, piece.y);
  context.rotate(piece.rot);
  context.beginPath();
  if (piece.side < 0) {
    context.rect(-piece.r * 1.4, -piece.r * 1.5, piece.r * 1.4, piece.r * 3);
  } else {
    context.rect(0, -piece.r * 1.5, piece.r * 1.4, piece.r * 3);
  }
  context.clip();
  drawFruitBody(context, piece.kind, piece.r);

  const inside = FRUIT_COLORS[piece.kind].inside;
  context.beginPath();
  context.moveTo(0, -piece.r * 0.65);
  context.quadraticCurveTo(piece.side * piece.r * 0.1, 0, 0, piece.r * 0.65);
  context.lineTo(piece.side * piece.r * 0.09, piece.r * 0.5);
  context.quadraticCurveTo(piece.side * piece.r * 0.13, 0, piece.side * piece.r * 0.09, -piece.r * 0.5);
  context.closePath();
  context.fillStyle = inside;
  context.fill();
  context.strokeStyle = "rgba(255, 239, 193, 0.7)";
  context.lineWidth = Math.max(1, piece.r * 0.035);
  context.stroke();
  context.restore();
}

function drawParticle(context: CanvasRenderingContext2D, particle: Particle) {
  const alpha = Math.max(0, 1 - particle.age / particle.life);
  context.save();
  context.translate(particle.x, particle.y);
  context.rotate(particle.rotation);
  context.globalAlpha = alpha;
  context.fillStyle = particle.color;
  context.shadowColor = particle.color;
  context.shadowBlur = particle.r * 2.6;
  context.beginPath();
  context.ellipse(0, 0, particle.r * 0.76, particle.r * 1.2, 0, 0, Math.PI * 2);
  context.fill();
  context.restore();
}

function drawFloatingText(context: CanvasRenderingContext2D, item: FloatingText) {
  const progress = item.age / item.life;
  const alpha = Math.min(1, (1 - progress) * 1.65);
  context.save();
  context.globalAlpha = alpha;
  context.textAlign = "center";
  context.textBaseline = "middle";
  context.font = `900 ${item.size}px Arial, Tahoma, sans-serif`;
  context.lineJoin = "round";
  context.lineWidth = 3;
  context.strokeStyle = "rgba(35, 17, 9, 0.7)";
  context.strokeText(item.text, item.x, item.y);
  context.fillStyle = item.color;
  context.shadowColor = "rgba(0, 0, 0, 0.5)";
  context.shadowBlur = 10;
  context.fillText(item.text, item.x, item.y);
  context.restore();
}

function drawBlade(context: CanvasRenderingContext2D, points: TrailPoint[], now: number) {
  const visible = points.filter((point) => now - point.t < 245);
  if (visible.length < 2) return;

  context.save();
  context.lineCap = "round";
  context.lineJoin = "round";
  for (let index = 1; index < visible.length; index += 1) {
    const previous = visible[index - 1];
    const current = visible[index];
    const progress = index / (visible.length - 1);
    const age = (now - current.t) / 245;
    const alpha = Math.max(0, 1 - age) * (0.36 + progress * 0.64);
    const width = 0.55 + progress * 6.3;

    context.beginPath();
    context.moveTo(previous.x, previous.y);
    context.lineTo(current.x, current.y);
    context.strokeStyle = `rgba(255, 247, 225, ${alpha * 0.48})`;
    context.lineWidth = width * 2.5;
    context.shadowColor = "rgba(255, 255, 232, 0.95)";
    context.shadowBlur = 15 * alpha;
    context.stroke();

    context.beginPath();
    context.moveTo(previous.x, previous.y);
    context.lineTo(current.x, current.y);
    context.strokeStyle = `rgba(255, 255, 247, ${alpha})`;
    context.lineWidth = width;
    context.shadowBlur = 6 * alpha;
    context.stroke();
  }
  context.restore();
}

function distanceToSegment(px: number, py: number, x1: number, y1: number, x2: number, y2: number) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  if (dx === 0 && dy === 0) return Math.hypot(px - x1, py - y1);
  const projection = Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)));
  return Math.hypot(px - (x1 + projection * dx), py - (y1 + projection * dy));
}

function random(game: GameData) {
  game.seed = (game.seed * 16807) % 2147483647;
  return (game.seed - 1) / 2147483646;
}

function randomBetween(game: GameData, minimum: number, maximum: number) {
  return minimum + random(game) * (maximum - minimum);
}