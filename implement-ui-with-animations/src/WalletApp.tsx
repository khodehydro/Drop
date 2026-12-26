import { Component, createRef, type CSSProperties, type PointerEvent, type ReactNode } from "react";
import "@fontsource-variable/outfit";
import janvis from "./assets/janvis.jpg";
import alina from "./assets/alina.jpg";
import mark from "./assets/mark.jpg";
import rabia from "./assets/rabia.jpg";

/* اندازه‌ی طرح اصلی؛ همه‌ی مختصات بر همین اساس است و کل صحنه مقیاس می‌شود */
const W = 407;
const H = 775;

type Sheet = null | "Send" | "Request" | "Payment" | "Withdraw" | "Scan" | "Notifications" | "Rewards" | "Add" | "Menu" | "Contacts" | "Transactions";

interface Tx { id: string; title: string; amount: number; time: string }
interface Contact { name: string; mask: string; img?: string }

interface State {
  scale: number;
  balance: number;
  shown: number;
  percent: number;
  hidden: boolean;
  expanded: boolean;
  tab: string;
  sheet: Sheet;
  amount: string;
  target: string;
  newName: string;
  toast: string;
  unread: boolean;
  txs: Tx[];
  contacts: Contact[];
}

const ICONS: Record<string, ReactNode> = {
  send: <path d="M7 17 17 7M8.5 7H17v8.5" />,
  request: <path d="M17 7 7 17M15.5 17H7V8.5" />,
  payment: <path d="M4 8.5V6a2 2 0 0 1 2-2h2.5M15.5 4H18a2 2 0 0 1 2 2v2.5M20 15.500V18a2 2 0 0 1-2 2h-2.500M8.500 20H6a2 2 0 0 1-2-2v-2.500M7.500 12h9" />,
  withdraw: <><path d="M5 9H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1h-1" /><path d="M6.5 7.500h11V19a1.500 1.500 0 0 1-1.500 1.500H8A1.500 1.500 0 0 1 6.500 19Z" /><circle cx="12" cy="14" r="2.200" /></>,
  trophy: <><path d="M8 4h8v5a4 4 0 0 1-8 0ZM8 6H5v1a3 3 0 0 0 3 3M16 6h3v1a3 3 0 0 1-3 3M12 13v4M8.500 20h7M10 20v-3h4v3" /><path d="M12 6.500v3" /></>,
  bell: <path d="M6 16.500V11a6 6 0 0 1 12 0v5.500l1.500 1.500h-15ZM10 20.500a2.200 2.200 0 0 0 4 0" />,
  eye: <><path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12Z" /><circle cx="12" cy="12" r="3" /></>,
  eyeOff: <path d="M3 3l18 18M10 5.700c7-1.200 11.500 6.300 11.500 6.300a18 18 0 0 1-3.200 3.800M14 18.300C7 19.500 2.500 12 2.500 12a18 18 0 0 1 4-4.500M9.900 9.900a3 3 0 0 0 4.200 4.200" />,
  down: <path d="m6 9 6 6 6-6" />,
  right: <path d="m9 5 7 7-7 7" />,
  plus: <path d="M12 4v16M4 12h16" />,
  card: <><rect x="3" y="5" width="18" height="14" rx="4" /><path d="M3 10h18M7 15h4" /></>,
  history: <><path d="M11 21H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3h9a3 3 0 0 1 3 3v4M8 8h7M8 12h4" /><circle cx="16.500" cy="17" r="4.500" /><path d="M16.500 15v2l1.500 1" /></>,
  search: <><circle cx="11" cy="11" r="7.500" /><path d="m16.500 16.500 4 4" /></>,
};

const Icon = ({ name, size = 20, stroke = 1.6, color = "currentColor" }: { name: string; size?: number; stroke?: number; color?: string }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round">
    {ICONS[name]}
  </svg>
);

const at = (left: number, top: number, width?: number, height?: number, extra: CSSProperties = {}): CSSProperties => ({
  position: "absolute", left, top, width, height, ...extra,
});

const money = (n: number) => n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export default class WalletApp extends Component<object, State> {
  state: State = {
    scale: 1,
    balance: 23590.73,
    shown: 0,
    percent: 0,
    hidden: false,
    expanded: false,
    tab: "Home",
    sheet: null,
    amount: "",
    target: "Alina",
    newName: "",
    toast: "",
    unread: true,
    txs: [
      { id: "CJ4901TUZ0", title: "Send Money to Kuraishi H.", amount: -450, time: "05:29 PM" },
      { id: "CJ790Z8UX4", title: "Receive from Alina", amount: 1250, time: "12:37 PM" },
    ],
    contacts: [
      { name: "Alina", mask: "*****46", img: alina },
      { name: "Mark", mask: "*****37", img: mark },
      { name: "Rabia", mask: "*****82", img: rabia },
    ],
  };

  private raf = 0;
  private toastTimer = 0;
  private scanTimer = 0;
  private strip = createRef<HTMLDivElement>();
  private drag = { active: false, x: 0, left: 0, moved: false };

  componentDidMount() {
    this.resize();
    window.addEventListener("resize", this.resize);
    window.addEventListener("keydown", this.onKey);
    this.countTo(this.state.balance, 1600, 350);
  }

  componentWillUnmount() {
    window.removeEventListener("resize", this.resize);
    window.removeEventListener("keydown", this.onKey);
    cancelAnimationFrame(this.raf);
    clearTimeout(this.toastTimer);
    clearTimeout(this.scanTimer);
  }

  resize = () => this.setState({ scale: Math.min(window.innerWidth / W, window.innerHeight / H) });

  onKey = (e: KeyboardEvent) => { if (e.key === "Escape") this.close(); };

  countTo(to: number, duration: number, delay = 0) {
    cancelAnimationFrame(this.raf);
    const from = this.state.shown;
    const fromPct = this.state.percent;
    const start = performance.now() + delay;
    const step = (now: number) => {
      const t = Math.min(Math.max((now - start) / duration, 0), 1);
      const e = 1 - Math.pow(1 - t, 4);
      this.setState({ shown: from + (to - from) * e, percent: Math.round(fromPct + (24 - fromPct) * e) });
      if (t < 1) this.raf = requestAnimationFrame(step);
    };
    this.raf = requestAnimationFrame(step);
  }

  toast(text: string) {
    clearTimeout(this.toastTimer);
    this.setState({ toast: text });
    this.toastTimer = window.setTimeout(() => this.setState({ toast: "" }), 2200);
  }

  open(sheet: Sheet, target = this.state.target) {
    clearTimeout(this.scanTimer);
    this.setState({ sheet, target, amount: "", newName: "" });
    if (sheet === "Notifications") this.setState({ unread: false });
    if (sheet === "Scan") this.scanTimer = window.setTimeout(() => { this.close(); this.toast("QR code scanned ✓"); }, 3200);
  }

  close = () => {
    clearTimeout(this.scanTimer);
    this.setState({ sheet: null, tab: "Home" });
  };

  confirm = () => {
    const { sheet, target, balance, txs } = this.state;
    const value = Number(this.state.amount);
    if (!value) return this.toast("Enter an amount");
    if (sheet === "Request") { this.close(); return this.toast(`Requested $${money(value)} from ${target}`); }
    if (value > balance) return this.toast("Insufficient balance");
    const title = sheet === "Send" ? `Send Money to ${target}` : sheet === "Payment" ? "Merchant Payment" : "Cash Withdraw";
    const tx: Tx = {
      id: "CJ" + Math.random().toString(36).slice(2, 10).toUpperCase(),
      title,
      amount: -value,
      time: new Date().toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" }),
    };
    this.setState({ txs: [tx, ...txs], balance: balance - value });
    this.countTo(balance - value, 900);
    this.close();
    this.toast(`${sheet} successful ✓`);
  };

  press = (key: string) => {
    this.setState(({ amount }) => {
      if (key === "⌫") return { amount: amount.slice(0, -1) };
      if (key === "." && amount.includes(".")) return null;
      const next = amount + key;
      return /^\d{0,6}(\.\d{0,2})?$/.test(next) ? { amount: next } : null;
    });
  };

  /* اسکرول کشیدنی مخاطبین */
  dragStart = (e: PointerEvent) => { this.drag = { active: true, x: e.clientX, left: this.strip.current!.scrollLeft, moved: false }; };
  dragMove = (e: PointerEvent) => {
    if (!this.drag.active) return;
    const dx = (e.clientX - this.drag.x) / this.state.scale;
    if (Math.abs(dx) > 4) this.drag.moved = true;
    this.strip.current!.scrollLeft = this.drag.left - dx;
  };
  dragEnd = () => { this.drag.active = false; };

  renderFrame() {
    const side = (l: number, t: number, h: number) => <div style={at(l, t, 4, h, { borderRadius: 2, background: "linear-gradient(90deg,#4a5030,#15180c,#4a5030)" })} />;
    return (
      <>
        <div style={at(0, 393, W, H - 393, { background: "linear-gradient(180deg,#a3b35c 0%,#7d8c3c 40%,#4c5920 100%)", opacity: 0.85 })} />
        {[5, 13, 20, 388, 397].map((l) => <div key={l} style={at(l, 393, 3, H - 393, { background: "rgba(230,245,160,.16)", filter: "blur(1px)" })} />)}
        {side(25, 145, 27)}{side(25, 196, 46)}{side(25, 251, 46)}{side(383, 222, 78)}
        <div style={at(28, 25, 357, 746, { borderRadius: 62, background: "#050603", boxShadow: "inset 0 0 0 2px #59603c, inset 0 0 0 5px #0b0d06, inset 0 0 0 6px #262a18, 0 28px 50px rgba(20,28,0,.55)" })} />
      </>
    );
  }

  renderStatus() {
    return (
      <>
        <div style={at(65, 46, undefined, undefined, { fontSize: 16.5, fontWeight: 600, color: "#0c1002", lineHeight: "19px" })}>9:41</div>
        <div className="island" style={at(155, 45, 104, 30)}><i /></div>
        <svg style={at(274, 47, 76, 16)} viewBox="0 0 76 16" fill="#0c1002">
          {[0, 1, 2, 3].map((i) => <rect key={i} x={2 + i * 5} y={10 - i * 2.7} width="3.3" height={4 + i * 2.7} rx="1" />)}
          <path d="M27 5.500a13 13 0 0 1 17 0l-2.200 2.300a9.800 9.800 0 0 0-12.600 0ZM30.500 9.200a8 8 0 0 1 10 0l-2.200 2.300a4.600 4.600 0 0 0-5.600 0ZM35.500 15l-2.700-2.800a3.700 3.700 0 0 1 5.400 0Z" />
          <rect x="50.5" y="3" width="21" height="11" rx="3.5" fill="none" stroke="#0c1002" opacity=".45" />
          <rect x="52.500" y="5" width="17" height="7" rx="2" />
          <path d="M73 6.500c1.800.5 1.800 3.500 0 4Z" opacity=".5" />
        </svg>
      </>
    );
  }

  renderHeader() {
    const { unread } = this.state;
    return (
      <div className="anim-down">
        <button className="press" aria-label="Profile" onClick={() => this.toast("Hi Janvis 👋")} style={at(57, 87, 35, 35, { borderRadius: "50%", overflow: "hidden" })}>
          <img src={janvis} alt="Janvis David" />
        </button>
        <div style={at(98.5, 93, undefined, undefined, { color: "#10150a" })}>
          <div style={{ fontSize: 11.5, fontWeight: 500, lineHeight: "13px" }}>Janvis David</div>
          <div style={{ fontSize: 9.5, lineHeight: "12px" }}>@janvisd</div>
        </div>
        <button className="press dark-btn" aria-label="Rewards" onClick={() => this.open("Rewards")} style={at(276, 89, 33, 33)}>
          <Icon name="trophy" size={17} color="#dff26f" />
        </button>
        <button className="press dark-btn" aria-label="Notifications" onClick={() => this.open("Notifications")} style={at(316, 89, 33, 33)}>
          <span className={unread ? "wiggle" : ""}><Icon name="bell" size={17} color="#dff26f" /></span>
          {unread && <b className="dot" />}
        </button>
      </div>
    );
  }

  renderBalance() {
    const { shown, percent, hidden, expanded } = this.state;
    const [int, dec] = money(shown).split(".");
    const actions: [Sheet & string, string, number, number][] = [
      ["Send", "send", 83, 257], ["Request", "request", 148, 257], ["Payment", "payment", 217, 258.5], ["Withdraw", "withdraw", 287, 258.5],
    ];
    return (
      <>
        <div className="card anim-card" style={at(58, 141, 298, expanded ? 249 : 193)} />
        <div className="anim-up" style={{ animationDelay: ".2s" }}>
          <div style={at(82, 158, undefined, undefined, { fontSize: 11, color: "#12170a" })}>Total Balance</div>
          <button className="press dots" aria-label="More options" onClick={() => this.open("Menu")} style={at(311, 154, 24, 20)}><i /><i /><i /></button>
          <div style={at(81, 176, undefined, 40, { display: "flex", alignItems: "center", color: "#0d1203" })}>
            <span key={String(hidden)} className="flip" style={{ fontSize: 32.3, fontWeight: 600, letterSpacing: "-.3px", lineHeight: "40px", whiteSpace: "nowrap", fontVariantNumeric: "tabular-nums" }}>
              {hidden ? "$••••••" : <>${int}<small style={{ fontSize: 23, fontWeight: 500 }}>.{dec}</small></>}
            </span>
            <button className="press" aria-label="Toggle balance" onClick={() => this.setState({ hidden: !hidden })}
              style={{ marginLeft: 10, marginTop: 4, width: 20, height: 20, borderRadius: 6, background: "#c4e23c", display: "grid", placeItems: "center" }}>
              <Icon name={hidden ? "eyeOff" : "eye"} size={12} stroke={1.8} />
            </button>
          </div>
          <div style={at(83, 224, 41, 14.5, { borderRadius: 8, background: "#087408", color: "#e9ffd0", fontSize: 9.5, lineHeight: "14.5px", textAlign: "center" })}>↑ {percent}%</div>
          <div style={at(128, 225, undefined, undefined, { fontSize: 9.5, color: "#12170a", lineHeight: "13px" })}>Last week</div>
        </div>
        {actions.map(([label, icon, x, y], i) => (
          <button key={label} className="action anim-pop" onClick={() => this.open(label)} style={at(x - 6, y, 48, 56, { animationDelay: `${0.35 + i * 0.08}s` })}>
            <span className="dark-btn" style={{ width: 36, height: 36 }}><Icon name={icon} size={19} color="#dff26f" /></span>
            <em>{label}</em>
          </button>
        ))}
        {expanded && (
          <div className="anim-up" style={at(72, 326, 270, 50, { display: "flex", gap: 10 })}>
            {[["Income", "+ $4,820.00"], ["Expense", "- $1,930.00"]].map(([a, b]) => (
              <div key={a} style={{ flex: 1, borderRadius: 14, background: "#c9e542", padding: "8px 14px", color: "#12170a" }}>
                <div style={{ fontSize: 9.5 }}>{a} · this month</div>
                <div style={{ fontSize: 14, fontWeight: 600 }}>{hidden ? "••••" : b}</div>
              </div>
            ))}
          </div>
        )}
      </>
    );
  }

  renderContacts() {
    const { contacts } = this.state;
    return (
      <div className="anim-up" style={{ animationDelay: ".45s" }}>
        <h2 style={at(58, 399.5)}>Favourite Contacts</h2>
        {this.renderViewAll(396.5, "Contacts")}
        <div ref={this.strip} className="strip" style={at(57, 436, 316, 45)}
          onPointerDown={this.dragStart} onPointerMove={this.dragMove} onPointerUp={this.dragEnd} onPointerLeave={this.dragEnd}>
          <button className="press add" aria-label="Add contact" onClick={() => this.open("Add")}>
            <svg width="43" height="45"><rect x=".5" y=".5" width="42" height="44" rx="10" fill="#142004" stroke="#8a9c4c" strokeDasharray="3 2.600" /></svg>
            <span><Icon name="plus" size={17} color="#fff" /></span>
          </button>
          {contacts.map((c, i) => (
            <button key={c.name + i} className="press chip anim-slide" style={{ animationDelay: `${0.55 + i * 0.12}s` }}
              onClick={() => !this.drag.moved && this.open("Send", c.name)}>
              {c.img ? <img src={c.img} alt={c.name} draggable={false} /> : <span className="initial">{c.name[0].toUpperCase()}</span>}
              <span style={{ textAlign: "right" }}>
                <span style={{ display: "block", fontSize: 12.5, lineHeight: "14px", color: "#fff" }}>{c.name}</span>
                <span style={{ display: "block", fontSize: 9.5, lineHeight: "12px", color: "#a9b291" }}>{c.mask}</span>
              </span>
            </button>
          ))}
        </div>
        <div className="fade" style={at(338, 436, 35, 45)} />
      </div>
    );
  }

  renderViewAll(top: number, sheet: Sheet) {
    return (
      <button className="press view" onClick={() => this.open(sheet)} style={at(294, top, 62.5, 19.5)}>
        View all <Icon name="right" size={9} stroke={2.6} />
      </button>
    );
  }

  renderTx(t: Tx) {
    const out = t.amount < 0;
    return (
      <>
        <span className="tx-icon"><Icon name={out ? "send" : "request"} size={17} color="#dff26f" /></span>
        <span style={{ flex: 1, minWidth: 0, marginLeft: 13 }}>
          <span className="line1">{t.title}</span>
          <span className="line2">TrxID: {t.id}</span>
        </span>
        <span style={{ textAlign: "right", flexShrink: 0 }}>
          <span className="line1" style={{ color: out ? "#f8736b" : "#dff7a0" }}>{out ? "-" : "+"} ${money(Math.abs(t.amount))}</span>
          <span className="line2">{t.time}</span>
        </span>
      </>
    );
  }

  renderTransactions() {
    return (
      <div className="anim-up" style={{ animationDelay: ".6s" }}>
        <h2 style={at(58, 518)}>Transactions</h2>
        {this.renderViewAll(515.5, "Transactions")}
        <div style={at(58, 541, undefined, undefined, { fontSize: 9.5, color: "#8f987c", lineHeight: "12px" })}>Today</div>
        <div style={at(58, 569, 298, 105, { overflow: "hidden" })}>
          {this.state.txs.slice(0, 2).map((t, i) => (
            <button key={t.id} className="tx anim-slide" style={{ animationDelay: `${0.7 + i * 0.15}s` }} onClick={() => this.toast(`TrxID ${t.id}`)}>
              {this.renderTx(t)}
            </button>
          ))}
        </div>
      </div>
    );
  }

  renderNav() {
    const { tab } = this.state;
    const items: [string, string, number, Sheet][] = [
      ["Home", "home", 78.5, null], ["Cards", "card", 132.5, "Menu"], ["History", "history", 276.5, "Transactions"], ["Search", "search", 332, "Contacts"],
    ];
    return (
      <div className="anim-nav">
        <svg style={at(0, 0, W, H, { pointerEvents: "none" })} viewBox={`0 0 ${W} ${H}`}>
          <path fill="#dff26f" d="M41 706C41 691 50 682 66 682H161C176 682 179 667.500 204.500 667.500S233 682 248 682H348C364 682 373 691 373 706V714C373 742 356 759 328 759H86C58 759 41 742 41 714Z" />
        </svg>
        {items.map(([name, icon, x, sheet]) => (
          <button key={name} className={`nav ${tab === name ? "on" : ""}`} style={at(x - 24, 691, 48, 36)}
            onClick={() => { if (sheet) this.open(sheet); else this.close(); this.setState({ tab: name }); }}>
            <span key={String(tab === name)}>
              {icon === "home" ? (
                <svg width="20" height="20" viewBox="0 0 24 24" fill={tab === name ? "currentColor" : "none"} stroke="currentColor" strokeWidth="1.700" strokeLinejoin="round">
                  <path d="M3.500 10.500c0-1 .4-1.700 1.200-2.300l5.500-4.400a3 3 0 0 1 3.600 0l5.500 4.400c.8.600 1.200 1.300 1.200 2.300V17a4 4 0 0 1-4 4h-9a4 4 0 0 1-4-4Z" />
                  <path d="M9 16.500h6" stroke={tab === name ? "#dff26f" : "currentColor"} strokeLinecap="round" />
                </svg>
              ) : <Icon name={icon} />}
            </span>
            <em>{name}</em>
          </button>
        ))}
        <button className="fab" aria-label="Scan QR" onClick={() => this.open("Scan")} style={at(177, 671, 55, 55)}>
          <svg width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="#e6f98a" strokeWidth="1.700" strokeLinecap="round" strokeLinejoin="round">
            <path d="M2.500 7V5a2.500 2.500 0 0 1 2.500-2.500h2M17 2.500h2A2.500 2.500 0 0 1 21.500 5v2M21.500 17v2a2.500 2.500 0 0 1-2.500 2.500h-2M7 21.500H5A2.500 2.500 0 0 1 2.500 19v-2" />
            <rect x="6.500" y="6.500" width="4" height="4" rx="1" /><rect x="13.500" y="6.500" width="4" height="4" rx="1" /><rect x="6.500" y="13.500" width="4" height="4" rx="1" />
            <path d="M14 14h.01M17.500 14v3.500H14" />
          </svg>
        </button>
        <div style={at(137, 744, 139, 4, { borderRadius: 4, background: "#0c1002" })} />
      </div>
    );
  }

  renderSheet() {
    const { sheet, amount, target, contacts, txs, newName, balance } = this.state;
    if (!sheet) return null;
    if (sheet === "Scan")
      return (
        <div className="scan">
          <p>Scan QR Code</p>
          <div className="finder"><i /></div>
          <button className="press cta" onClick={this.close}>Cancel</button>
        </div>
      );

    const list = (rows: [string, string][]) => rows.map(([a, b], i) => (
      <button key={a} className="row anim-slide" style={{ animationDelay: `${i * 0.07}s` }} onClick={() => { this.close(); this.toast(a); }}>
        <span>{a}</span><small>{b}</small>
      </button>
    ));
    let title: string = sheet;
    let body: ReactNode;

    if (sheet === "Send" || sheet === "Request" || sheet === "Payment" || sheet === "Withdraw") {
      title = sheet === "Send" ? "Send Money" : sheet === "Request" ? "Request Money" : sheet;
      body = (
        <>
          {(sheet === "Send" || sheet === "Request") && (
            <div className="pills">
              {contacts.map((c) => <button key={c.name} className={c.name === target ? "on" : ""} onClick={() => this.setState({ target: c.name })}>{c.name}</button>)}
            </div>
          )}
          <div className="amount">${amount || "0"}<i /></div>
          <div style={{ textAlign: "center", fontSize: 10, color: "#8f987c" }}>Available ${money(balance)}</div>
          <div className="keys">
            {["1", "2", "3", "4", "5", "6", "7", "8", "9", ".", "0", "⌫"].map((k) => <button key={k} onClick={() => this.press(k)}>{k}</button>)}
          </div>
          <button className="press cta" onClick={this.confirm}>Confirm {sheet}</button>
        </>
      );
    } else if (sheet === "Add") {
      title = "Add Contact";
      body = (
        <form onSubmit={(e) => {
          e.preventDefault();
          const name = newName.trim();
          if (!name) return;
          if (contacts.some((c) => c.name === name)) return this.toast("Contact already exists");
          this.setState({ contacts: [...contacts, { name, mask: "*****" + Math.floor(10 + Math.random() * 90) }] });
          this.close();
          this.toast(`${name} added ✓`);
        }}>
          <input autoFocus maxLength={10} placeholder="Contact name" value={newName} onChange={(e) => this.setState({ newName: e.target.value })} />
          <button className="press cta">Add</button>
        </form>
      );
    } else if (sheet === "Transactions") {
      body = txs.map((t) => <div key={t.id} className="tx">{this.renderTx(t)}</div>);
    } else if (sheet === "Contacts") {
      body = contacts.map((c) => (
        <button key={c.name} className="row" onClick={() => this.open("Send", c.name)}><span>{c.name}</span><small>{c.mask}</small></button>
      ));
    } else if (sheet === "Notifications") {
      body = list([["Money received", "+ $1,250.00 from Alina"], ["Payment sent", "- $450.00 to Kuraishi H."], ["Weekly report", "Balance up 24%"]]);
    } else if (sheet === "Rewards") {
      body = list([["Gold member", "2,450 points"], ["5% cashback", "On your next payment"], ["Invite a friend", "Earn $10"]]);
    } else {
      title = "My Wallet";
      body = list([["Visa Platinum", "•••• 4821"], ["Mastercard", "•••• 0937"], ["Statement", "Download PDF"]]);
    }

    return (
      <div className="overlay" onClick={this.close}>
        <div className="sheet" role="dialog" aria-label={title} onClick={(e) => e.stopPropagation()}>
          <div className="grab" />
          <header><b>{title}</b><button aria-label="Close" onClick={this.close}>✕</button></header>
          <div className="sheet-body">{body}</div>
        </div>
      </div>
    );
  }

  render() {
    const { scale, expanded, toast } = this.state;
    return (
      <main className="stage">
        <style>{CSS}</style>
        <div style={{ width: W * scale, height: H * scale }}>
          <div className="scene" style={{ transform: `scale(${scale})` }}>
            {this.renderFrame()}
            <div className="screen">
              {/* مختصات داخلی همان مختصات طرح اصلی است */}
              <div style={at(-41, -37, W, H)}>
                <div className="lower" style={{ transform: `translateY(${expanded ? 56 : 0}px)` }}>
                  {this.renderContacts()}
                  {this.renderTransactions()}
                </div>
                <div className="hero" style={at(41, 37, 332, expanded ? 370 : 314)}><span /><span /></div>
                <button className="chevron" aria-label="Expand balance" aria-expanded={expanded} onClick={() => this.setState({ expanded: !expanded })}
                  style={at(169, 350, 76, 20, { transform: `translateY(${expanded ? 56 : 0}px)` })}>
                  <svg width="76" height="20" viewBox="0 0 76 20"><path fill="#c3de2c" d="M0 0C16 0 18 19 38 19S60 0 76 0Z" /></svg>
                  <span style={{ transform: `rotate(${expanded ? 180 : 0}deg)` }}><Icon name="down" size={18} color="#10150a" /></span>
                </button>
                {this.renderHeader()}
                {this.renderBalance()}
                {this.renderNav()}
                {this.renderStatus()}
                {this.renderSheet()}
                {toast && <div key={toast} className="toast">{toast}</div>}
              </div>
            </div>
          </div>
        </div>
      </main>
    );
  }
}

const CSS = `
.stage{min-height:100dvh;display:grid;place-items:center;overflow:hidden;background:linear-gradient(180deg,#d9e9a9 0%,#b7c873 35%,#82913f 65%,#48541d 100%);font-family:'Outfit Variable',system-ui,sans-serif}
.scene{width:${W}px;height:${H}px;position:relative;transform-origin:0 0;direction:ltr;text-align:left;user-select:none;-webkit-font-smoothing:antialiased}
.scene button{border:0;padding:0;background:none;font:inherit;color:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
.scene button:focus-visible{outline:2px solid #7d9a00;outline-offset:2px}
.scene img{width:100%;height:100%;object-fit:cover;display:block}
.scene em{font-style:normal}
.screen{position:absolute;left:41px;top:37px;width:332px;height:722px;border-radius:50px;overflow:hidden;background:#0d1602;isolation:isolate}
.hero{background:linear-gradient(160deg,#a9c51f 0%,#bdda22 45%,#c6e030 75%,#d5ee55 100%);border-radius:0 0 30px 30px;overflow:hidden;transition:height .5s cubic-bezier(.3,1.3,.5,1)}
.hero span{position:absolute;width:220px;height:220px;border-radius:50%;background:radial-gradient(#efff8a80,transparent 70%);top:-60px;right:-60px;animation:float 7s ease-in-out infinite alternate}
.hero span+span{top:160px;left:-110px;right:auto;animation-delay:-3s}
.card{border-radius:25px;background:#dff26f;transition:height .5s cubic-bezier(.3,1.3,.5,1);overflow:hidden}
.card:after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 35%,#ffffff80 50%,transparent 65%);transform:translateX(-100%);animation:shine 6s 1.4s ease-in-out infinite}
.lower{position:absolute;inset:0;transition:transform .5s cubic-bezier(.3,1.3,.5,1)}
.chevron{position:absolute;transition:transform .5s cubic-bezier(.3,1.3,.5,1)}
.chevron svg{position:absolute;left:0;top:0}
.chevron>span{position:absolute;left:29px;top:-1px;width:18px;height:18px;display:flex;transition:transform .4s}
.chevron:hover>span svg{animation:bob .7s infinite}
.island{border-radius:20px;background:#030402}
.island i{position:absolute;right:11px;top:9px;width:11px;height:11px;border-radius:50%;background:radial-gradient(circle,#1b2a55 25%,#070a16 60%)}
.scene .dark-btn{display:grid;place-items:center;border-radius:11px;background:#1b1f0c}
.press{transition:transform .2s,filter .2s}
.press:hover{filter:brightness(1.12);transform:translateY(-1px)}
.press:active{transform:scale(.9)}
.dot{position:absolute;top:8px;right:9px;width:5px;height:5px;border-radius:50%;background:#ff5449;animation:pulse 1.6s infinite}
.wiggle{display:flex;transform-origin:50% 10%;animation:wiggle 4s 1.5s infinite}
.dots{display:flex;gap:2.5px;align-items:center;justify-content:center}
.dots i{width:2.8px;height:2.8px;border-radius:50%;background:#10150a}
.action{display:flex;flex-direction:column;align-items:center}
.action>span{transition:transform .25s cubic-bezier(.3,1.8,.5,1),box-shadow .25s}
.action:hover>span{transform:translateY(-3px);box-shadow:0 7px 12px #4a5a0055}
.action:active>span{transform:scale(.88)}
.action:hover svg{animation:bob .6s}
.action em{font-size:10.5px;font-weight:500;line-height:13px;margin-top:5px;color:#11160a}
.scene h2{margin:0;font-size:11.8px;font-weight:600;color:#fff;line-height:15px;white-space:nowrap}
.scene button.view{display:flex;align-items:center;justify-content:center;gap:3px;border:1px solid #66733f;border-radius:12px;font-size:10px;color:#fff;white-space:nowrap}
.scene button.view:hover{background:#dff26f22}
.strip{display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;touch-action:pan-x;cursor:grab}
.strip::-webkit-scrollbar{display:none}
.scene button.add{position:relative;flex:0 0 43px;height:45px}
.add svg{display:block}
.add span{position:absolute;inset:0;display:grid;place-items:center;transition:transform .3s}
.add:hover span{transform:rotate(90deg)}
.scene button.chip{flex:0 0 85.5px;height:45px;border-radius:11px;background:#152104;display:flex;align-items:center;justify-content:space-between;padding:0 9px 0 7px}
.chip img,.initial{width:30px!important;height:30px!important;border-radius:50%;pointer-events:none}
.initial{display:grid;place-items:center;background:#dff26f;color:#152104;font-weight:600}
.fade{background:linear-gradient(90deg,transparent,#0d1602ee);pointer-events:none}
.scene .tx{display:flex;align-items:center;width:100%;height:33px;margin-bottom:19px;text-align:left}
.scene button.tx{transition:transform .2s}
.scene button.tx:hover{transform:translateX(3px)}
.tx-icon{width:33px;height:33px;flex-shrink:0;border-radius:10px;background:#152104;display:grid;place-items:center}
.line1{display:block;font-size:10.8px;line-height:15px;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.line2{display:block;font-size:9.8px;line-height:15px;color:#a3ab8e;white-space:nowrap}
.scene button.nav{display:flex;flex-direction:column;align-items:center;color:#6c7a2c;transition:color .25s}
.nav>span{display:flex;height:21px}
.scene button.nav.on{color:#0c1002}
.nav.on>span{animation:bounce .5s}
.scene button.nav:hover{color:#0c1002}
.nav em{font-size:10px;line-height:13px;margin-top:3px}
.scene button.fab{display:grid;place-items:center;border-radius:50%;background:radial-gradient(circle at 30% 25%,#8b9d27,#475209 50%,#1c2402 100%);box-shadow:0 7px 14px #3a460066;transition:transform .3s cubic-bezier(.3,1.8,.5,1)}
.fab:hover{transform:scale(1.08)}
.fab:active{transform:scale(.9)}
.fab:before{content:"";position:absolute;inset:0;border-radius:50%;border:1.5px solid #8ca30e;animation:wave 2.4s 1.5s infinite;pointer-events:none}
.overlay{position:absolute;left:41px;top:37px;width:332px;height:722px;background:#000a;z-index:5;display:flex;align-items:flex-end;animation:fadeIn .25s}
.sheet{width:100%;max-height:600px;display:flex;flex-direction:column;border-radius:30px;background:#141f05;color:#fff;padding:10px 20px 22px;box-sizing:border-box;animation:sheet .4s cubic-bezier(.2,1,.3,1)}
.grab{width:40px;height:4px;border-radius:4px;background:#4d5a2a;margin:0 auto 12px;flex-shrink:0}
.sheet header{display:flex;justify-content:space-between;font-size:15px;margin-bottom:14px}
.sheet-body{overflow-y:auto;min-height:0;scrollbar-width:none}
.pills{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}
.scene .pills button{padding:4px 13px;border-radius:20px;border:1px solid #66733f;font-size:11px}
.scene .pills button.on{background:#dff26f;color:#11160a;border-color:#dff26f}
.amount{text-align:center;font-size:38px;font-weight:600;margin-top:12px}
.amount i{display:inline-block;width:2px;height:30px;margin-left:3px;background:#dff26f;animation:blink 1s steps(1) infinite}
.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:14px 0}
.scene .keys button{height:38px;border-radius:12px;background:#213006;font-size:17px;transition:transform .12s,background .2s}
.scene .keys button:active{transform:scale(.92);background:#3b5208}
.scene button.cta{display:block;width:100%;height:42px;border-radius:14px;background:#dff26f;color:#11160a;font-weight:600;font-size:13px}
.sheet input{width:100%;box-sizing:border-box;height:42px;border-radius:14px;border:1px solid #66733f;background:transparent;color:#fff;padding:0 14px;margin-bottom:12px;font:inherit;font-size:13px;outline:none}
.sheet input:focus{border-color:#dff26f}
.scene button.row{display:flex;justify-content:space-between;align-items:center;width:100%;padding:13px 14px;margin-bottom:8px;border-radius:14px;background:#213006;font-size:12px}
.row small{color:#b9c49b;font-size:10px}
.scan{position:absolute;left:41px;top:37px;width:332px;height:722px;z-index:5;background:#060a01f5;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:40px;color:#fff;animation:fadeIn .3s}
.finder{position:relative;width:210px;height:210px;border-radius:28px;border:2px solid #dff26f}
.finder i{position:absolute;left:14px;right:14px;height:2px;background:#dff26f;box-shadow:0 0 18px 4px #dff26f88;animation:scan 1.6s ease-in-out infinite alternate}
.scene .scan button.cta{width:160px}
.toast{position:absolute;z-index:6;left:87px;width:240px;top:81px;padding:11px 8px;border-radius:16px;background:#11160a;color:#e9fb8c;font-size:11.5px;text-align:center;box-shadow:0 10px 24px #0007;animation:toast 2.2s both}
.anim-down{animation:down .7s cubic-bezier(.2,1,.3,1) both}
.anim-card{animation:card .8s .08s cubic-bezier(.3,1.3,.5,1) backwards}
.anim-up{animation:up .7s cubic-bezier(.2,1,.3,1) backwards}
.anim-pop{animation:pop .55s cubic-bezier(.3,1.7,.5,1) backwards}
.anim-slide{animation:slide .6s cubic-bezier(.2,1,.3,1) backwards}
.anim-nav{animation:nav .8s .3s cubic-bezier(.3,1.2,.5,1) backwards}
@keyframes down{from{opacity:0;transform:translateY(-18px)}}
@keyframes card{from{opacity:0;transform:translateY(30px) scale(.92)}}
@keyframes up{from{opacity:0;transform:translateY(22px)}}
@keyframes pop{from{opacity:0;transform:scale(.3)}}
@keyframes slide{from{opacity:0;transform:translateX(34px)}}
@keyframes nav{from{transform:translateY(110px)}}
@keyframes float{to{transform:translate(-40px,50px) scale(1.2)}}
@keyframes shine{0%{transform:translateX(-100%)}30%,100%{transform:translateX(100%)}}
@keyframes bob{50%{transform:translateY(3px)}}
@keyframes bounce{40%{transform:translateY(-6px) scale(1.15)}}
@keyframes pulse{0%{box-shadow:0 0 0 0 #ff544999}100%{box-shadow:0 0 0 6px #ff544900}}
@keyframes wiggle{0%,16%,100%{transform:rotate(0)}3%,9%{transform:rotate(14deg)}6%,12%{transform:rotate(-14deg)}}
@keyframes wave{0%{transform:scale(1);opacity:.9}80%,100%{transform:scale(1.4);opacity:0}}
@keyframes fadeIn{from{opacity:0}}
@keyframes sheet{from{transform:translateY(100%)}}
@keyframes blink{50%{opacity:0}}
@keyframes scan{from{top:18px}to{top:188px}}
@keyframes toast{0%{opacity:0;transform:translateY(-20px)}12%,85%{opacity:1;transform:none}100%{opacity:0;transform:translateY(-12px)}}
@keyframes flip{from{opacity:0;filter:blur(6px)}}
.flip{animation:flip .4s}
@media (prefers-reduced-motion:reduce){.scene *,.scene *:before,.scene *:after{animation-duration:.01ms!important;animation-iteration-count:1!important;animation-delay:0s!important}}
`;
