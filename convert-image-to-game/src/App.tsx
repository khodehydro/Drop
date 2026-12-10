import { useCallback, useEffect, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";

const WIDTH = 397;
const HEIGHT = 705;
const PLAYER_Y = 246;
const PLAYER_LIMIT = 24;

type Enemy = {
  id: number;
  x: number;
  y: number;
  size: number;
  speed: number;
  phase: number;
  passed: boolean;
};

type Gem = {
  x: number;
  y: number;
  active: boolean;
  cooldown: number;
  round: number;
};

type GameState = {
  playerX: number;
  score: number;
  coins: number;
  elapsed: number;
  spawnCount: number;
  enemies: Enemy[];
  gem: Gem;
  gameOver: boolean;
};

const ENEMY_LANES = [58, 124, 190, 254, 334, 212, 286];
const GEM_LANES = [198, 82, 317, 145, 265, 110];

function createInitialGame(): GameState {
  return {
    playerX: 198,
    score: 12,
    coins: 327,
    elapsed: 0,
    spawnCount: 0,
    enemies: [
      { id: 1, x: 226, y: 198, size: 29, speed: 32, phase: 0.4, passed: false },
      { id: 2, x: 221, y: 309, size: 28, speed: 35, phase: 1.5, passed: true },
      { id: 3, x: 247, y: 380, size: 56, speed: 38, phase: 2.4, passed: true },
      { id: 4, x: 108, y: 448, size: 29, speed: 33, phase: 3.2, passed: true },
    ],
    gem: { x: 198, y: 124, active: true, cooldown: 0, round: 0 },
    gameOver: false,
  };
}

function clamp(value: number, min: number, max: number) {
  return Math.max(min, Math.min(max, value));
}

function Diamond({
  x,
  y,
  size,
  className = "",
}: {
  x: number;
  y: number;
  size: number;
  className?: string;
}) {
  const half = size / 2;
  const inner = half * 0.58;
  return (
    <g transform={`translate(${x} ${y})`}>
      <g className={className}>
        <polygon
          points={`0,${-half} ${half},0 0,${half} ${-half},0`}
          fill="#ffbd08"
          stroke="#60420a"
          strokeWidth={Math.max(1.5, size * 0.075)}
          strokeLinejoin="round"
        />
        <polygon
          points={`0,${-inner} ${inner},0 0,${inner} ${-inner},0`}
          fill="#ffdf26"
          stroke="#e38908"
          strokeWidth={Math.max(1, size * 0.045)}
          strokeLinejoin="round"
        />
        <path
          d={`M ${-inner * 0.45} 0 L 0 ${-inner * 0.45} L ${inner * 0.45} 0`}
          fill="none"
          stroke="#fff39b"
          strokeWidth={Math.max(1, size * 0.055)}
          strokeLinecap="round"
          opacity=".9"
        />
      </g>
    </g>
  );
}

function Buoy({ x, y, id }: { x: number; y: number; id: string }) {
  const clipId = `buoy-clip-${id}`;
  return (
    <>
      <ellipse cx={x + 12.5} cy={y + 47} rx="14" ry="7" fill="#087bb5" opacity=".28" />
      <ellipse cx={x + 12.5} cy={y + 47} rx="17" ry="8" fill="none" stroke="#a0eaff" strokeWidth="1.3" opacity=".34" />
      <defs>
        <clipPath id={clipId} clipPathUnits="userSpaceOnUse">
          <rect x="0" y="0" width="25" height="41" rx="12.5" />
        </clipPath>
      </defs>
      <g transform={`translate(${x} ${y})`}>
        <g className="buoy-float" style={{ animationDelay: `${(x % 4) * 0.12}s` }}>
          <rect x="0" y="0" width="25" height="41" rx="12.5" fill="#f8fbff" />
          <g clipPath={`url(#${clipId})`}>
            <path d="M0 12 Q12.5 18 25 12 V19 Q12.5 25 0 19Z" fill="#f47a39" />
            <path d="M0 26 Q12.5 32 25 26 V33 Q12.5 39 0 33Z" fill="#f47a39" />
          </g>
          <rect x=".8" y=".8" width="23.4" height="39.4" rx="11.7" fill="none" stroke="#18223d" strokeWidth="2.1" />
          <path d="M6 5 Q11 1 16 5" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" opacity=".85" />
        </g>
      </g>
    </>
  );
}

function Gate({ y, id }: { y: number; id: string }) {
  return (
    <g>
      <ellipse cx="147" cy={y + 47} rx="17" ry="8" fill="none" stroke="#9ceaff" strokeWidth="1.4" opacity=".32" />
      <ellipse cx="251" cy={y + 47} rx="17" ry="8" fill="none" stroke="#9ceaff" strokeWidth="1.4" opacity=".32" />
      <rect x="154" y={y + 16} width="89" height="15" rx="4" fill="url(#railFill)" stroke="#18243a" strokeWidth="2.4" />
      <rect x="160" y={y + 19} width="77" height="5" rx="2" fill="#7bc7a9" opacity=".86" />
      <path d={`M159 ${y + 27} H239`} stroke="#17394b" strokeWidth="2" opacity=".72" />
      <rect x="155" y={y + 15} width="7" height="18" rx="2" fill="#20334a" stroke="#111d32" strokeWidth="1.5" />
      <rect x="237" y={y + 15} width="7" height="18" rx="2" fill="#20334a" stroke="#111d32" strokeWidth="1.5" />
      <Buoy x={135} y={y} id={`${id}-left`} />
      <Buoy x={239} y={y} id={`${id}-right`} />
    </g>
  );
}

function Wake({
  x,
  y,
  size,
  player = false,
  reverse = false,
}: {
  x: number;
  y: number;
  size: number;
  player?: boolean;
  reverse?: boolean;
}) {
  const trailWidth = player ? 31 : Math.max(19, size * 0.72);
  return (
    <g transform={`translate(${x} ${y}) ${reverse ? "scale(-1 1)" : ""}`} className="wake-root">
      <g className="wake-spray">
        <path
          d={`M0 0 C ${trailWidth * 0.23} -${size * 0.2} ${trailWidth * 0.32} ${size * 0.16} ${trailWidth * 0.54} 0 S ${trailWidth * 0.83} ${size * 0.12} ${trailWidth} -1`}
          fill="none"
          stroke="#efffff"
          strokeWidth={player ? 2.5 : 2.2}
          strokeLinecap="round"
          opacity=".76"
        />
        <path
          d={`M3 ${size * 0.13} Q ${trailWidth * 0.42} ${size * 0.02} ${trailWidth * 0.76} ${size * 0.18}`}
          fill="none"
          stroke="#b6f3ff"
          strokeWidth="1.5"
          strokeLinecap="round"
          opacity=".85"
        />
        <circle cx={trailWidth * 0.18} cy={-size * 0.25} r={Math.max(1.1, size * 0.045)} fill="#fff" opacity=".9" />
        <circle cx={trailWidth * 0.38} cy={size * 0.24} r={Math.max(1, size * 0.04)} fill="#d8fbff" opacity=".94" />
        <circle cx={trailWidth * 0.72} cy={-size * 0.15} r={Math.max(0.8, size * 0.032)} fill="#fff" opacity=".8" />
        <circle cx={trailWidth * 0.96} cy={size * 0.16} r="1.1" fill="#dffbff" opacity=".78" />
      </g>
    </g>
  );
}

function EnemyBoat({ x, y, size, id }: { x: number; y: number; size: number; id: number }) {
  const scale = size / 58;
  return (
    <g transform={`translate(${x - size / 2} ${y - size / 2}) scale(${scale})`}>
      <ellipse cx="31" cy="47" rx="23" ry="4.5" fill="#056b9d" opacity=".28" />
      <g className="enemy-rock" style={{ animationDelay: `${id * 0.16}s` }}>
        <path
          d="M6 25 L15 21 L24 20 L30 15 L45 17 L51 23 L56 27 L55 40 Q51 46 40 48 L16 46 L7 43 L4 37 L4 29Z"
          fill="#293a42"
          stroke="#14212b"
          strokeWidth="2.5"
          strokeLinejoin="round"
        />
        <path d="M23 21 L26 8 L32 3 L35 21Z" fill="#40545d" stroke="#14212b" strokeWidth="2.2" strokeLinejoin="round" />
        <path d="M34 18 L44 17 L49 23 L49 31 L34 30Z" fill="#33464e" stroke="#14212b" strokeWidth="1.7" strokeLinejoin="round" />
        <path d="M13 29 L30 29 L30 40 L12 39Z" fill="#202f37" />
        <path d="M36 23 H44 V28 H36Z" fill="#b28834" stroke="#18232b" strokeWidth="1" />
        <path d="M38 24 H42" stroke="#f4cf58" strokeWidth="1" strokeLinecap="round" />
        <path d="M11 40 H26" stroke="#e68b38" strokeWidth="2" strokeLinecap="round" />
        <path d="M11 43 H19" stroke="#e5ddd0" strokeWidth="1.3" strokeLinecap="round" opacity=".85" />
        <path d="M31 18 L33 7" stroke="#71858a" strokeWidth="1.3" strokeLinecap="round" opacity=".7" />
      </g>
    </g>
  );
}

function PlayerBoat({ x }: { x: number }) {
  return (
    <g transform={`translate(${x} ${PLAYER_Y})`}>
      <ellipse cx="0" cy="9" rx="14" ry="9" fill="#0674ae" opacity=".29" />
      <g className="player-float">
        <path
          d="M0 -17 Q8 -14 10 -5 L11 7 Q10 14 4 16 H-4 Q-10 14 -11 7 L-10 -5 Q-8 -14 0 -17Z"
          fill="#ffbd08"
          stroke="#182431"
          strokeWidth="2.5"
          strokeLinejoin="round"
        />
        <path d="M0 -13 Q5 -12 7 -7 L6 -2 H-6 L-7 -7Q-5 -12 0 -13Z" fill="#e99016" opacity=".78" />
        <path d="M-6 -8 Q0 -11 6 -8 L5 -2 H-5Z" fill="#354047" stroke="#17222b" strokeWidth="1.5" />
        <path d="M-4 -7 H2" stroke="#b2e6d5" strokeWidth="1.2" strokeLinecap="round" opacity=".85" />
        <path d="M-8 1 H8 L7 9 Q0 12 -7 9Z" fill="#ffcf24" stroke="#e49000" strokeWidth="1" />
        <path d="M-11 4 H-8 V11 H-11Z M8 4 H11 V11 H8Z" fill="#28343c" stroke="#141d25" strokeWidth="1" />
        <path d="M-5 13 H5" stroke="#d77b08" strokeWidth="1.4" strokeLinecap="round" />
      </g>
    </g>
  );
}

export default function App() {
  const [game, setGame] = useState<GameState>(createInitialGame);
  const gameRef = useRef(game);
  const svgRef = useRef<SVGSVGElement>(null);
  const dragging = useRef(false);

  const setPlayerX = useCallback((x: number) => {
    const current = gameRef.current;
    if (current.gameOver) return;
    const next = { ...current, playerX: clamp(x, PLAYER_LIMIT, WIDTH - PLAYER_LIMIT) };
    gameRef.current = next;
    setGame(next);
  }, []);

  const restartGame = useCallback(() => {
    const next = createInitialGame();
    gameRef.current = next;
    setGame(next);
  }, []);

  const moveToPointer = useCallback(
    (clientX: number) => {
      const bounds = svgRef.current?.getBoundingClientRect();
      if (!bounds || bounds.width === 0) return;
      setPlayerX(((clientX - bounds.left) / bounds.width) * WIDTH);
    },
    [setPlayerX],
  );

  const handlePointerDown = (event: ReactPointerEvent<SVGSVGElement>) => {
    if (gameRef.current.gameOver) return;
    dragging.current = true;
    event.currentTarget.setPointerCapture(event.pointerId);
    moveToPointer(event.clientX);
  };

  const handlePointerMove = (event: ReactPointerEvent<SVGSVGElement>) => {
    if (dragging.current) moveToPointer(event.clientX);
  };

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const direction = ["ArrowLeft", "a", "A"].includes(event.key)
        ? -1
        : ["ArrowRight", "d", "D"].includes(event.key)
          ? 1
          : 0;
      if (!direction || gameRef.current.gameOver) return;
      event.preventDefault();
      setPlayerX(gameRef.current.playerX + direction * 25);
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [setPlayerX]);

  useEffect(() => {
    let frame = 0;
    let previousTime = 0;

    const animate = (now: number) => {
      if (!previousTime) previousTime = now;
      const delta = Math.min((now - previousTime) / 1000, 0.05);
      previousTime = now;

      const current = gameRef.current;
      if (!current.gameOver && delta > 0) {
        const elapsed = current.elapsed + delta;
        let score = current.score;
        let coins = current.coins;
        let spawnCount = current.spawnCount;
        let hit = false;

        const enemies = current.enemies.map((enemy) => {
          let y = enemy.y + enemy.speed * delta;
          let x = enemy.x;
          let passed = enemy.passed;

          if (!passed && enemy.y < PLAYER_Y + enemy.size * 0.5 + 8 && y >= PLAYER_Y + enemy.size * 0.5 + 8) {
            score += 1;
            passed = true;
          }

          const sway = Math.sin(elapsed * 1.25 + enemy.phase) * 2.5;
          const verticalGap = Math.abs(y - PLAYER_Y);
          const horizontalGap = Math.abs(x + sway - current.playerX);
          if (
            verticalGap < enemy.size * 0.38 + 8 &&
            horizontalGap < enemy.size * 0.34 + 8
          ) {
            hit = true;
          }

          if (y > HEIGHT + 54) {
            const laneIndex = (spawnCount * 5 + enemy.id * 3) % ENEMY_LANES.length;
            x = ENEMY_LANES[laneIndex];
            y = -54 - ((spawnCount + enemy.id) % 3) * 38;
            passed = false;
            spawnCount += 1;
          }

          return { ...enemy, x, y, passed };
        });

        let gem: Gem;
        if (current.gem.active) {
          const y = current.gem.y + 39 * delta;
          if (Math.abs(y - PLAYER_Y) < 22 && Math.abs(current.gem.x - current.playerX) < 26) {
            score += 1;
            coins += 1;
            gem = { ...current.gem, y, active: false, cooldown: 1.4 };
          } else if (y > PLAYER_Y + 34) {
            gem = { ...current.gem, y, active: false, cooldown: 0.8 };
          } else {
            gem = { ...current.gem, y };
          }
        } else {
          const cooldown = current.gem.cooldown - delta;
          if (cooldown <= 0) {
            const round = current.gem.round + 1;
            gem = {
              x: GEM_LANES[round % GEM_LANES.length],
              y: -24,
              active: true,
              cooldown: 0,
              round,
            };
          } else {
            gem = { ...current.gem, cooldown };
          }
        }

        const next: GameState = {
          ...current,
          score,
          coins,
          elapsed,
          spawnCount,
          enemies,
          gem,
          gameOver: hit,
        };
        gameRef.current = next;
        setGame(next);
      }

      frame = window.requestAnimationFrame(animate);
    };

    frame = window.requestAnimationFrame(animate);
    return () => window.cancelAnimationFrame(frame);
  }, []);

  return (
    <main className="app-shell">
      <section className="game-frame" aria-label="بازی قایق روی آب">
        <svg
          ref={svgRef}
          className="game-scene"
          viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
          preserveAspectRatio="none"
          role="application"
          aria-label="قایق زرد را با کشیدن انگشت یا کلیدهای چپ و راست حرکت بده و از قایق‌های تیره دوری کن."
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={() => {
            dragging.current = false;
          }}
          onPointerCancel={() => {
            dragging.current = false;
          }}
        >
          <title>قایق‌ران</title>
          <desc>از میان قایق‌ها عبور کن و الماس‌های زرد را جمع کن.</desc>
          <defs>
            <linearGradient id="waterBase" x1="0" y1="0" x2="0.18" y2="1">
              <stop offset="0" stopColor="#079fda" />
              <stop offset=".48" stopColor="#0aafe4" />
              <stop offset="1" stopColor="#079fd8" />
            </linearGradient>
            <radialGradient id="waterGlow" cx="50%" cy="46%" r="72%">
              <stop offset="0" stopColor="#65dcf2" stopOpacity=".12" />
              <stop offset=".68" stopColor="#1bc3e8" stopOpacity=".035" />
              <stop offset="1" stopColor="#006fba" stopOpacity=".08" />
            </radialGradient>
            <pattern id="waterRipples" width="38" height="28" patternUnits="userSpaceOnUse">
              <path d="M-8 7 Q0 4 8 7 T24 7 T40 7" fill="none" stroke="#92e8fa" strokeWidth=".8" opacity=".25" />
              <path d="M3 20 Q10 17 17 20 T31 20 T45 20" fill="none" stroke="#067fbe" strokeWidth=".75" opacity=".18" />
              <path d="M-2 26 Q5 24 11 26" fill="none" stroke="#c1f3fb" strokeWidth=".55" opacity=".18" />
            </pattern>
            <linearGradient id="railFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#669d8b" />
              <stop offset="1" stopColor="#2d666b" />
            </linearGradient>
          </defs>

          <rect width={WIDTH} height={HEIGHT} fill="url(#waterBase)" />
          <rect width={WIDTH} height={HEIGHT} fill="url(#waterGlow)" />
          <rect className="water-texture" width={WIDTH} height={HEIGHT} fill="url(#waterRipples)" />

          <Gate y={79} id="upper" />
          <Gate y={590} id="lower" />

          {game.enemies.map((enemy) => {
            const bob = Math.sin(game.elapsed * 1.25 + enemy.phase) * 2.5;
            return (
              <g key={enemy.id}>
                <Wake
                  x={enemy.x + (enemy.id === 1 || enemy.id === 4 ? -1 : 1) * enemy.size * 0.12}
                  y={enemy.y + enemy.size * 0.15}
                  size={enemy.size}
                  reverse={enemy.id === 1 || enemy.id === 4}
                />
                <EnemyBoat x={enemy.x + bob} y={enemy.y + bob * 0.35} size={enemy.size} id={enemy.id} />
              </g>
            );
          })}

          {game.gem.active && <Diamond x={game.gem.x} y={game.gem.y} size={37} className="collectible-gem" />}

          <Wake x={game.playerX - 17} y={PLAYER_Y - 18} size={30} player />
          <PlayerBoat x={game.playerX} />

          <g className="score-hud">
            <text x="17" y="81" className="score-number">{game.score}</text>
            <text x="276" y="67" className="coin-number">{game.coins}</text>
            <Diamond x={363} y={55} size={34} />
          </g>
        </svg>

        {game.gameOver && (
          <div className="game-over" role="dialog" aria-modal="true" dir="rtl">
            <div className="game-over-content">
              <p className="game-over-kicker">قایقت به مانع برخورد کرد</p>
              <h1>پایان بازی</h1>
              <p className="final-score">امتیاز: {game.score}</p>
              <button type="button" onClick={restartGame}>دوباره بازی کن</button>
            </div>
          </div>
        )}
      </section>
    </main>
  );
}