import { useCallback, useEffect, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import {
  createGame,
  drawGame,
  resizeGame,
  sliceSegment,
  startRun,
  updateGame,
  type GameData,
  type GameEvent,
  type GameStatus,
} from "./gameEngine";
import "./App.css";

type IconName = "volume" | "muted" | "fullscreen" | "pause" | "play" | "restart" | "arrow";

function loadBestScore() {
  try {
    const value = Number(window.localStorage.getItem("slice-club-best") ?? 0);
    return Number.isFinite(value) ? value : 0;
  } catch {
    return 0;
  }
}

function Icon({ name }: { name: IconName }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      {name === "volume" && (
        <>
          <path d="M4 10v4h3l4 3V7l-4 3H4Z" />
          <path d="M15 9.2a4 4 0 0 1 0 5.6M17.7 6.6a7.7 7.7 0 0 1 0 10.8" />
        </>
      )}
      {name === "muted" && (
        <>
          <path d="M4 10v4h3l4 3V7l-4 3H4Z" />
          <path d="m16 9 5 6m0-6-5 6" />
        </>
      )}
      {name === "fullscreen" && (
        <>
          <path d="M8 4H4v4m12-4h4v4M4 16v4h4m12-4v4h-4" />
          <path d="M4.5 4.5 9 9m11-4.5L15.5 9M4.5 19.5 9 15m11 4.5L15.5 15" />
        </>
      )}
      {name === "pause" && <path d="M8 5v14m8-14v14" strokeWidth="2.8" />}
      {name === "play" && <path d="m8 5 11 7-11 7V5Z" fill="currentColor" stroke="none" />}
      {name === "restart" && (
        <>
          <path d="M20 11a8 8 0 0 0-14.7-3L4 10" />
          <path d="M4 5v5h5m-5 3a8 8 0 0 0 14.7 3L20 14" />
        </>
      )}
      {name === "arrow" && <path d="M5 12h13m-5-5 5 5-5 5" />}
    </svg>
  );
}

function FruitMark() {
  return (
    <svg className="fruit-mark" aria-hidden="true" viewBox="0 0 40 40" fill="none">
      <path d="M20 5c-1-2-1.2-3.4-.5-4.5 2.4 1.2 3.4 2.7 3.3 4.9" stroke="#9dbd55" strokeWidth="2" strokeLinecap="round" />
      <path d="M19.8 7C11.5 4.7 5 10.3 5 19.7c0 8.4 5.9 14.5 14.8 14.5s15.2-6.1 15.2-14.5C35 10.7 28.3 4.8 19.8 7Z" fill="#f39a31" />
      <path d="M20 8.2C13.3 7.4 8.2 12.4 8.2 19.9c0 7 4.5 11.7 11.8 12.1" stroke="#ffd97d" strokeWidth="2.4" strokeLinecap="round" />
      <path d="M20.8 8.4c6.6-.5 11 4.2 11 11.3 0 6.2-3.6 10.5-9.4 11.8" stroke="#cc5d22" strokeWidth="1.6" strokeLinecap="round" />
      <path d="m7 21 24-8" stroke="#fff0ca" strokeWidth="2.6" strokeLinecap="round" />
      <path d="M6.1 22.4 30 14.5" stroke="#a83429" strokeWidth="1.25" strokeLinecap="round" />
    </svg>
  );
}

function Heart({ active }: { active: boolean }) {
  return (
    <svg className={`heart-icon${active ? " is-active" : ""}`} aria-hidden="true" viewBox="0 0 24 24">
      <path d="M20.5 4.9a5.5 5.5 0 0 0-7.8 0L12 5.7l-.7-.8a5.5 5.5 0 0 0-7.8 7.8l.8.8L12 21l7.7-7.5.8-.8a5.5 5.5 0 0 0 0-7.8Z" />
    </svg>
  );
}

function App() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const stageRef = useRef<HTMLDivElement | null>(null);
  const gameRef = useRef<GameData | null>(null);
  if (!gameRef.current) gameRef.current = createGame();

  const [status, setStatus] = useState<GameStatus>("ready");
  const [score, setScore] = useState(0);
  const [lives, setLives] = useState(3);
  const [best, setBest] = useState(loadBestScore);
  const [muted, setMuted] = useState(false);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const bestRef = useRef(best);
  const mutedRef = useRef(false);
  const audioRef = useRef<AudioContext | null>(null);

  useEffect(() => {
    bestRef.current = best;
    if (gameRef.current) gameRef.current.best = best;
  }, [best]);

  const playSound = useCallback((kind: "slice" | "bomb" | "start") => {
    if (mutedRef.current || typeof window === "undefined" || !window.AudioContext) return;
    try {
      const audio = audioRef.current ?? new window.AudioContext();
      audioRef.current = audio;
      if (audio.state === "suspended") void audio.resume();

      const oscillator = audio.createOscillator();
      const gain = audio.createGain();
      const startAt = audio.currentTime;
      const baseFrequency = kind === "bomb" ? 138 : kind === "start" ? 520 : 740;
      oscillator.type = kind === "bomb" ? "sawtooth" : "sine";
      oscillator.frequency.setValueAtTime(baseFrequency, startAt);
      oscillator.frequency.exponentialRampToValueAtTime(kind === "bomb" ? 54 : baseFrequency * 0.55, startAt + 0.16);
      gain.gain.setValueAtTime(kind === "bomb" ? 0.075 : 0.045, startAt);
      gain.gain.exponentialRampToValueAtTime(0.001, startAt + 0.17);
      oscillator.connect(gain);
      gain.connect(audio.destination);
      oscillator.start(startAt);
      oscillator.stop(startAt + 0.18);
    } catch {
      // Audio is an optional enhancement; the game remains playable without it.
    }
  }, []);

  const startGame = useCallback(() => {
    const game = gameRef.current;
    if (!game) return;
    startRun(game, bestRef.current);
    setStatus("playing");
    setScore(0);
    setLives(3);
    playSound("start");
  }, [playSound]);

  const togglePause = useCallback(() => {
    const game = gameRef.current;
    if (!game) return;
    if (game.status === "playing") {
      game.status = "paused";
      game.pointerDown = false;
      game.lastPointer = null;
      setStatus("paused");
    } else if (game.status === "paused") {
      game.status = "playing";
      setStatus("playing");
    }
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    const stage = stageRef.current;
    const game = gameRef.current;
    const context = canvas?.getContext("2d");
    if (!canvas || !stage || !game || !context) return;

    const resize = () => {
      const rect = stage.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(1, Math.round(rect.width * dpr));
      canvas.height = Math.max(1, Math.round(rect.height * dpr));
      resizeGame(game, rect.width, rect.height, dpr);
    };

    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(stage);
    window.addEventListener("resize", resize);

    let frame = 0;
    let lastFrame = performance.now();
    const tick = (time: number) => {
      const dt = Math.min(0.04, (time - lastFrame) / 1000);
      lastFrame = time;
      updateGame(game, dt, time);
      drawGame(context, game, time);
      frame = window.requestAnimationFrame(tick);
    };
    frame = window.requestAnimationFrame(tick);

    return () => {
      window.cancelAnimationFrame(frame);
      observer.disconnect();
      window.removeEventListener("resize", resize);
    };
  }, []);

  useEffect(() => {
    const syncFullscreen = () => setIsFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", syncFullscreen);
    return () => document.removeEventListener("fullscreenchange", syncFullscreen);
  }, []);

  const applyEvents = useCallback(
    (events: GameEvent[]) => {
      events.forEach((event) => {
        if (event.type === "fruit") {
          setScore(event.score);
          if (event.best > bestRef.current) {
            bestRef.current = event.best;
            setBest(event.best);
            try {
              window.localStorage.setItem("slice-club-best", String(event.best));
            } catch {
              // A blocked storage API should not interrupt a run.
            }
          }
          playSound("slice");
        } else {
          setLives(event.lives);
          playSound("bomb");
          if (event.gameOver) setStatus("over");
        }
      });
    },
    [playSound],
  );

  const pointerPosition = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    return { x: event.clientX - rect.left, y: event.clientY - rect.top };
  };

  const handlePointerDown = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    const game = gameRef.current;
    if (!game || game.status !== "playing") return;
    event.currentTarget.setPointerCapture(event.pointerId);
    const point = pointerPosition(event);
    const now = performance.now();
    game.pointerDown = true;
    game.lastPointer = point;
    game.trail.push({ ...point, t: now });
  };

  const handlePointerMove = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    const game = gameRef.current;
    if (!game || game.status !== "playing" || !game.pointerDown || !game.lastPointer) return;
    const point = pointerPosition(event);
    const now = performance.now();
    applyEvents(sliceSegment(game, game.lastPointer, point, now));
    game.lastPointer = point;
    game.trail.push({ ...point, t: now });
    if (game.trail.length > 32) game.trail.splice(0, game.trail.length - 32);
    if ((game.status as GameStatus) === "over") {
      game.pointerDown = false;
      setStatus("over");
    }
  };

  const handlePointerUp = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    const game = gameRef.current;
    if (!game) return;
    game.pointerDown = false;
    game.lastPointer = null;
    if (event.currentTarget.hasPointerCapture(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }
  };

  const toggleSound = () => {
    const nextMuted = !mutedRef.current;
    mutedRef.current = nextMuted;
    setMuted(nextMuted);
    if (!nextMuted) playSound("start");
  };

  const toggleFullscreen = async () => {
    try {
      if (document.fullscreenElement) {
        await document.exitFullscreen();
      } else {
        await document.documentElement.requestFullscreen();
      }
    } catch {
      setIsFullscreen(false);
    }
  };

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (target?.closest("button, input, textarea, select")) return;
      if (event.code !== "Space") return;
      event.preventDefault();
      const currentStatus = gameRef.current?.status;
      if (currentStatus === "ready" || currentStatus === "over") startGame();
      else togglePause();
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [startGame, togglePause]);

  return (
    <div className="site-shell" dir="rtl">
      <header className="site-header">
        <div className="brand-lockup" aria-label="Slice Club">
          <FruitMark />
          <span className="brand-name"><strong>SLICE</strong><i>/</i> CLUB</span>
        </div>
        <p className="header-note">یک آرکید کوچک برای دست‌های تند</p>
        <div className="header-actions" dir="ltr">
          <button className={`header-control${muted ? " is-muted" : ""}`} onClick={toggleSound} aria-label={muted ? "روشن کردن صدا" : "بی‌صدا کردن بازی"} title={muted ? "روشن کردن صدا" : "بی‌صدا کردن بازی"}>
            <Icon name={muted ? "muted" : "volume"} />
          </button>
          <button className="header-control fullscreen-control" onClick={toggleFullscreen} aria-label={isFullscreen ? "خروج از تمام‌صفحه" : "نمایش تمام‌صفحه"} title={isFullscreen ? "خروج از تمام‌صفحه" : "نمایش تمام‌صفحه"}>
            <Icon name="fullscreen" />
          </button>
        </div>
      </header>

      <main className="game-layout">
        <section className="intro-panel" aria-labelledby="game-title">
          <p className="intro-eyebrow"><span className="eyebrow-dot" />بازی سرعت و دقت <span className="eyebrow-divider">/</span> ۰۱</p>
          <h1 className="intro-heading" id="game-title">
            <span className="wordmark" dir="ltr">SLICE<span>!</span></span>
            <span className="persian-heading">حروف رو<br /><em>شکار کن.</em></span>
          </h1>
          <p className="intro-copy">
            روی میوه‌ها حروف انگلیسی نشسته؛ با کشیدن انگشت یا ماوس برش بزن. بمب‌ها رو جا بذار، فقط سه جان داری.
          </p>
          <div className="swipe-note">
            <svg className="swipe-spark" aria-hidden="true" viewBox="0 0 92 34" fill="none">
              <path d="M4 25C24 26 40 10 78 8" stroke="url(#slash-gradient)" strokeWidth="4" strokeLinecap="round" />
              <path d="M74 4 85 7 77 15" stroke="#f2a744" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              <defs>
                <linearGradient id="slash-gradient" x1="4" y1="25" x2="78" y2="8" gradientUnits="userSpaceOnUse">
                  <stop stopColor="#f2a744" stopOpacity="0.12" />
                  <stop offset="1" stopColor="#fff5dc" />
                </linearGradient>
              </defs>
            </svg>
            <span>یک حرکت تمیز، امتیاز بیشتر</span>
          </div>
        </section>

        <section className="stage-column" aria-label="بازی برش میوه">
          <div className="game-stage" ref={stageRef}>
            <canvas
              ref={canvasRef}
              className="game-canvas"
              aria-label="برای بریدن میوه‌ها انگشت یا ماوس را روی صفحه بکشید"
              onPointerDown={handlePointerDown}
              onPointerMove={handlePointerMove}
              onPointerUp={handlePointerUp}
              onPointerCancel={handlePointerUp}
            />

            <div className="stage-hud" dir="ltr">
              <div className="hud-lives" aria-label={`${lives} جان از 3`}>
                <span className="lives-label" dir="rtl">جان</span>
                <div className="heart-row">
                  {[0, 1, 2].map((heart) => <Heart key={heart} active={heart < lives} />)}
                </div>
              </div>
              <div className="hud-score" aria-live="polite">
                <span>امتیاز</span>
                <strong>{String(score).padStart(4, "0")}</strong>
              </div>
              <div className="stage-actions">
                <button className="stage-control" onClick={togglePause} aria-label={status === "paused" ? "ادامه بازی" : "توقف بازی"} title={status === "paused" ? "ادامه" : "مکث"} disabled={status === "ready" || status === "over"}>
                  <Icon name={status === "paused" ? "play" : "pause"} />
                </button>
                <button className="stage-control" onClick={startGame} aria-label="شروع دوباره بازی" title="شروع دوباره">
                  <Icon name="restart" />
                </button>
              </div>
            </div>

            {status !== "playing" && (
              <div className={`screen-overlay screen-${status}`} aria-live="polite">
                {status === "ready" && (
                  <div className="screen-content">
                    <div className="screen-brand"><FruitMark /><span>SLICE / CLUB</span></div>
                    <p className="screen-kicker">ONE CLEAN SWIPE</p>
                    <h2>آماده‌ای؟</h2>
                    <p className="screen-description">میوه‌ها رو ببر؛ بمب‌ها رو لمس نکن.</p>
                    <button className="start-button" onClick={startGame}>
                      <span>شروع بازی</span>
                      <span className="button-arrow"><Icon name="arrow" /></span>
                    </button>
                    <div className="screen-record"><span>رکورد</span><strong>{String(best).padStart(4, "0")}</strong></div>
                    <p className="keyboard-hint"><kbd>SPACE</kbd><span>برای شروع یا مکث</span></p>
                  </div>
                )}
                {status === "paused" && (
                  <div className="screen-content">
                    <p className="screen-kicker">TAKE A BREATH</p>
                    <h2>مکث کوتاه.</h2>
                    <p className="screen-description">میوه‌ها منتظر حرکت بعدی تو هستند.</p>
                    <button className="start-button" onClick={togglePause}>
                      <span>ادامه بازی</span>
                      <span className="button-arrow"><Icon name="play" /></span>
                    </button>
                    <p className="keyboard-hint"><kbd>SPACE</kbd><span>برای ادامه</span></p>
                  </div>
                )}
                {status === "over" && (
                  <div className="screen-content">
                    <p className="screen-kicker">RUN COMPLETE</p>
                    <h2>تمام شد.</h2>
                    <p className="screen-description">این بار چند حرف رو شکار کردی؟</p>
                    <div className="final-score"><span>امتیاز نهایی</span><strong>{String(score).padStart(4, "0")}</strong></div>
                    <button className="start-button" onClick={startGame}>
                      <span>دوباره بازی کن</span>
                      <span className="button-arrow"><Icon name="restart" /></span>
                    </button>
                    <p className="keyboard-hint"><span>رکورد شخصی</span><strong>{String(best).padStart(4, "0")}</strong></p>
                  </div>
                )}
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
