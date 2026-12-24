# -*- coding: utf-8 -*-
"""
گزارش جامع درس مبانی سیستم‌های دینامیکی
فصل‌های چهارم، پنجم و ششم کتاب + نکات و مثال‌های جزوهٔ دست‌نویس درس
خروجی: گزارش_سیستم_های_دینامیکی.pdf  (A4، راست‌چین، فونت وزیرمتن)

نکتهٔ فنی راست‌چین: متن فارسی ابتدا با arabic_reshaper شکل‌دهی و با
python-bidi به ترتیب دیداری برمی‌گردد؛ سپس شکستن خط‌ها به‌صورت دستی
انجام می‌شود و خط‌ها با <br/> به پاراگراف داده می‌شوند. (شکستن خودکار
پاراگراف در ReportLab ترتیب خط‌ها را برعکس می‌کرد.)
"""
import os, io, math
from xml.sax.saxutils import escape as _xml_escape
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, Image, PageBreak,
                                KeepTogether, NextPageTemplate)
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import arabic_reshaper
from bidi.algorithm import get_display

# ------------------------------------------------------------------- fonts
pdfmetrics.registerFont(TTFont('Vazir', 'fonts/Vazirmatn-Regular.ttf'))
pdfmetrics.registerFont(TTFont('VazirB', 'fonts/Vazirmatn-Bold.ttf'))
pdfmetrics.registerFont(TTFont('VazirM', 'fonts/Vazirmatn-Medium.ttf'))
pdfmetrics.registerFont(TTFont('VazirXB', 'fonts/Vazirmatn-ExtraBold.ttf'))
pdfmetrics.registerFontFamily('Vazir', normal='Vazir', bold='VazirB',
                              italic='Vazir', boldItalic='VazirB')
# فونت پشتیبان برای نویسه‌های یونانی/ریاضی که در وزیرمتن نیستند (λ τ Δ φ ← → ...)
try:
    import matplotlib as _mpl
    _dj = os.path.join(_mpl.get_data_path(), 'fonts', 'ttf')
    pdfmetrics.registerFont(TTFont('DejaVu', os.path.join(_dj, 'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont('DejaVuB', os.path.join(_dj, 'DejaVuSans-Bold.ttf')))
except Exception:
    pass
_MISSING_FB = set('̇ΓΔΣαβδεθλμξπτφωᵗḢṙẋ⁰⁻⁽⁾₀₁₂₃ₙ←→∇∈∘⊆')
def fb(line, style=None):
    """جایگزینی نویسه‌های غایب در وزیرمتن با تگ فونت DejaVu در خروجی Paragraph."""
    e = esc(line)
    bold = style is not None and ('B' in getattr(style, 'fontName', ''))
    fname = 'DejaVuB' if bold else 'DejaVu'
    for c in _MISSING_FB:
        if c in e:
            e = e.replace(c, '<font name="%s">%s</font>' % (fname, c))
    return e

def S(t):
    """شکل‌دهی حروف فارسی + ترتیب دیداری (bidi) برای متن‌های فارسی/ترکیبی."""
    return get_display(arabic_reshaper.reshape(str(t)))

def esc(t):
    return _xml_escape(str(t))

# ------------------------------------------------------------- matplotlib
for _fn in ('Vazirmatn-Regular.ttf', 'Vazirmatn-Bold.ttf',
            'Vazirmatn-Medium.ttf', 'Vazirmatn-ExtraBold.ttf'):
    try:
        fm.fontManager.addfont(os.path.join('fonts', _fn))
    except Exception:
        pass
plt.rcParams['font.family'] = ['Vazirmatn', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ----------------------------------------------------------------- palette
PRIMARY   = HexColor('#0d4f7c')
PRIMARY_D = HexColor('#083a5c')
ACCENT    = HexColor('#0e7c66')
GOLD      = HexColor('#c1912a')
FG        = HexColor('#1f2733')
GREY      = HexColor('#5d6a78')
DEF_BG    = HexColor('#e9f1f9');  DEF_BAR  = HexColor('#0d4f7c')
THM_BG    = HexColor('#fbeef0');  THM_BAR  = HexColor('#b23a48')
EX_BG     = HexColor('#e8f6f0');  EX_BAR   = HexColor('#0e7c66')
NOTE_BG   = HexColor('#fff6e3');  NOTE_BAR = HexColor('#c1912a')
JOZ_BG    = HexColor('#f1eaf8');  JOZ_BAR  = HexColor('#6c3fb5')
LIGHT_BG  = HexColor('#f4f7fa')
RULE_CLR  = HexColor('#c9d6e2')

PAGE_W, PAGE_H = A4
MARGIN = 1.45 * cm
CONTENT_W = PAGE_W - 2 * MARGIN          # 17 cm
FRAME_TOP = PAGE_H - 1.65 * cm
FRAME_BOT = 1.3 * cm

# ------------------------------------------------------------------ styles
def _st(name, **kw):
    base = dict(fontName='Vazir', fontSize=10.2, leading=15.7, textColor=FG,
                alignment=TA_RIGHT, wordWrap='LTR', spaceBefore=0, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

st_body   = _st('body', alignment=TA_RIGHT)
st_body_j = _st('body_j', alignment=TA_JUSTIFY)
st_h1     = _st('h1', fontName='VazirXB', fontSize=15, leading=23, textColor=white)
st_h2     = _st('h2', fontName='VazirB', fontSize=12.5, leading=17.5, textColor=PRIMARY_D,
                spaceBefore=5, spaceAfter=2)
st_h3     = _st('h3', fontName='VazirB', fontSize=11.5, leading=19, textColor=ACCENT,
                spaceBefore=5, spaceAfter=1.5)
st_cap    = _st('cap', fontSize=9, leading=13, alignment=TA_CENTER, textColor=GREY)
st_boxlab = _st('boxlab', fontName='VazirB', fontSize=10.8, leading=17, textColor=PRIMARY_D)
st_box    = _st('box', fontSize=10, leading=15.5)
st_toc_l  = _st('toc_l', fontName='VazirB', fontSize=11, leading=20, textColor=PRIMARY_D)
st_toc    = _st('toc', fontSize=10.5, leading=16)
st_toc_pn = _st('toc_pn', fontSize=10.5, leading=16, alignment=TA_LEFT, textColor=GREY)
st_cell   = _st('cell', fontSize=10, leading=13.5)
st_cell_b = _st('cell_b', fontName='VazirB', fontSize=10, leading=13.5, textColor=white)
st_cell_r = _st('cell_r', fontName='VazirB', fontSize=10, leading=13.5, textColor=PRIMARY_D)
st_eqnum  = _st('eqnum', fontSize=10, leading=16, alignment=TA_LEFT, textColor=GREY)
st_title  = _st('title', fontName='VazirXB', fontSize=21, leading=32, alignment=TA_CENTER,
                textColor=PRIMARY_D)
st_sub    = _st('sub', fontSize=13, leading=24, alignment=TA_CENTER)
st_sub_b  = _st('sub_b', fontName='VazirB', fontSize=14, leading=26, alignment=TA_CENTER)
st_lab    = _st('lab', fontName='VazirB', fontSize=11, leading=20, alignment=TA_CENTER,
                textColor=PRIMARY)

# ------------------------------------------------------------ text helpers
def wrap_lines(text, font, size, width):
    """شکستن دستی متن به خط‌های دیداری (هر خط <= width).

    رشتهٔ دیداری (پس از bidi) با انتهای پاراگراف آغاز می‌شود؛ پس خط‌ها
    باید از انتهای فهرست توکن‌های دیداری بسته شوند و سپس ترتیب خط‌ها
    برگردانده شود تا خط اولِ پاراگراف، نخستین خط خروجی باشد."""
    width = width - 5 * mm            # حاشیهٔ اطمینان برای محاسبهٔ عرض ReportLab
    toks = S(text).split()          # توکن‌ها به ترتیب دیداریِ کل پاراگراف
    chunks = []
    i = len(toks)
    while i > 0:
        j = i
        while j > 0:
            trial = ' '.join(toks[j - 1:i])
            if pdfmetrics.stringWidth(trial, font, size) <= width or j == i:
                j -= 1
            else:
                break
        chunks.append(' '.join(toks[j:i]))
        i = j
    return chunks  # نخستین قطعه = خط اول پاراگراف

def _para(text, style, width):
    lines = wrap_lines(text, style.fontName, style.fontSize, width)
    return Paragraph('<br/>'.join(fb(l, style) for l in lines), style)

def _bullet_para(text, style, width):
    lines = wrap_lines(text, style.fontName, style.fontSize, width - 16)
    parts = []
    for i, l in enumerate(lines):
        parts.append(('•&nbsp;&nbsp;&nbsp;' + fb(l, style)) if i == 0 else fb(l, style))
    return Paragraph('<br/>'.join(parts), style)

class Heading(Paragraph):
    def __init__(self, text, style, level, width):
        self._level = level
        self._text = text
        body = '<br/>'.join(fb(l, style) for l in wrap_lines(text, style.fontName, style.fontSize, width))
        super().__init__(body, style)

# ------------------------------------------------------------ formula imgs
def _mpl_img(draw_fn, w_in, h_in):
    fig = plt.figure(figsize=(w_in, h_in))
    draw_fn(fig)
    fig.patch.set_alpha(0)
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=240, bbox_inches='tight', transparent=True)
    plt.close(fig); buf.seek(0)
    return buf

def _buf_to_image(buf, maxw_cm):
    ir = ImageReader(buf); buf.seek(0)
    pxw, pxh = ir.getSize()
    nat_w = pxw / 240.0 * 2.54; nat_h = pxh / 240.0 * 2.54
    scale = min(1.0, maxw_cm / nat_w) if nat_w > 0 else 1.0
    img = Image(buf, width=nat_w * scale * cm, height=nat_h * scale * cm)
    img.hAlign = 'CENTER'
    return img

def Fm(latex, fs=15, maxw_cm=15.0):
    buf = _mpl_img(lambda f: f.text(0.5, 0.5, '$' + latex + '$', ha='center',
                                    va='center', fontsize=fs), 9, 1.3)
    return _buf_to_image(buf, maxw_cm)

def MatImg(rows, fs=15, brack='[]'):
    """ماتریس با کروشهٔ واقعی: rows = فهرستی از فهرست رشته‌های LaTeX."""
    nr, nc = len(rows), len(rows[0])
    _maxlen = max(len(str(e)) for row in rows for e in row)
    cw, ch = max(1.05, 0.14 * _maxlen), 0.72
    W, H = nc * cw + 0.55, nr * ch + 0.45

    def draw(fig):
        ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
        ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal')
        for i, row in enumerate(rows):
            y = H - 0.22 - ch * (i + 0.5)
            for j, e in enumerate(row):
                ax.text(0.28 + cw * (j + 0.5), y, '$' + e + '$', ha='center',
                        va='center', fontsize=fs)
        # brackets
        x0, x1, yb, yt = 0.14, W - 0.14, 0.10, H - 0.10
        s = 0.16
        if brack == '[]':
            for x, d in ((x0, 1), (x1, -1)):
                ax.plot([x + d * s, x, x, x + d * s], [yt, yt, yb, yb], 'k-', lw=1.4)
        elif brack == '()':
            for x, d in ((x0, 1), (x1, -1)):
                ax.plot([x + d * s, x, x, x + d * s], [yt, yt, yb, yb], 'k-', lw=1.4)
        else:
            ax.plot([x0, x1], [yb, yb], 'k-', lw=1.2); ax.plot([x0, x1], [yt, yt], 'k-', lw=1.2)
    buf = _mpl_img(draw, W * 0.62, H * 0.62)
    return _buf_to_image(buf, 9.0)

def MatRow(prefix_latex, rows, suffix_latex=None, fs=15):
    cells = []
    if prefix_latex:
        cells.append(Fm(prefix_latex, fs=fs, maxw_cm=8.0))
    cells.append(MatImg(rows, fs=fs))
    if suffix_latex:
        cells.append(Fm(suffix_latex, fs=fs, maxw_cm=10.0))
    t = Table([cells], colWidths=[None] * len(cells))
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 4),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                           ('TOPPADDING', (0, 0), (-1, -1), 2),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    t.hAlign = 'CENTER'
    return t

# ---------------------------------------------------------------- figures
def rk4(f, x0, T):
    xs = [np.array(x0, float)]; x = np.array(x0, float)
    for i in range(1, len(T)):
        h = T[i] - T[i - 1]
        k1 = f(x); k2 = f(x + 0.5 * h * k1); k3 = f(x + 0.5 * h * k2); k4 = f(x + h * k3)
        x = x + h / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        xs.append(x.copy())
    return np.array(xs)

ASSETS = '_assets2'
os.makedirs(ASSETS, exist_ok=True)

def _save(fig, name, dpi=190):
    fig.savefig(os.path.join(ASSETS, name), dpi=dpi, bbox_inches='tight')
    plt.close(fig)

def fig_time_series():
    t = np.linspace(0, 2.2, 400)
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.4))
    axes[0].plot(t, np.exp(t), color='#b23a48', lw=2)
    axes[0].set_title(r'رشد نمایی: $\dot{x}=x$', fontsize=11)
    axes[1].plot(t, np.exp(-t), color='#0e7c66', lw=2)
    axes[1].set_title(r'میرایی: $\dot{x}=-x$', fontsize=11)
    tt = np.linspace(0, 0.92, 300)
    axes[2].plot(tt, 1.0 / (1 - tt), color='#6c3fb5', lw=2)
    axes[2].axvline(1.0, color='#999999', ls='--', lw=1)
    axes[2].set_title(r'انفجار در زمان محدود: $\dot{x}=x^2$', fontsize=11)
    axes[2].set_xlim(0, 1.15); axes[2].set_ylim(0, 12)
    for ax in axes:
        ax.grid(alpha=0.3); ax.set_xlabel('t', fontsize=10)
    axes[0].set_ylabel('x(t)', fontsize=10)
    fig.tight_layout(); _save(fig, 'time_series.png')

def fig_phase_lines():
    systems = [
        (r'$\dot{x}=x(1-x)$', [0, 1], lambda x: x * (1 - x),
         '۰ نقطهٔ دافع، ۱ نقطهٔ جاذب (رشد جمعیت)'),
        (r'$\dot{x}=x(1-x)(2-x)$', [0, 1, 2], lambda x: x * (1 - x) * (2 - x),
         '۰ دافع، ۱ جاذب، ۲ دافع'),
        (r'$\dot{x}=x^2$', [0], lambda x: x ** 2,
         'نقطهٔ گذار (نیمه‌پایدار): علامت عوض نمی‌شود'),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.2))
    for ax, (ttl, fps, f, note) in zip(axes, systems):
        xs = np.linspace(-2.6, 3.4, 600); vs = f(xs)
        ax.axhline(0, color='#888888', lw=1)
        for x0 in np.linspace(-2.4, 3.2, 15):
            y0 = f(np.array([x0]))[0]
            if abs(y0) < 1e-9: continue
            d = 0.28 if y0 > 0 else -0.28
            ax.annotate('', xy=(x0 + d, 0), xytext=(x0, 0),
                        arrowprops=dict(arrowstyle='->', color='#0d4f7c', lw=2))
        for fp in fps:
            ax.plot(fp, 0, '*', color='#b23a48', ms=17, mec='k', mew=0.6, zorder=5)
            ax.text(fp, 0.55, 'نقطهٔ ساکن', ha='center', fontsize=9, color='#b23a48')
        ax.set_xlim(-2.7, 3.5); ax.set_ylim(-1.1, 1.1)
        ax.set_yticks([]); ax.set_title(ttl, fontsize=11, fontweight='bold')
        ax.text(0.4, -0.95, note, ha='center', fontsize=9.5, color='#333333')
        for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    fig.tight_layout(); _save(fig, 'phase_lines.png')

def fig_oscillator():
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3))
    for ax, (A, ttl) in zip(axes, [(np.array([[0., -1], [1, 0]]), 'x′=−y , y′=x (مرکز)'),
                                   (np.array([[0., 1], [-1, 0]]), 'x′=y , y′=−x (مرکز، جهت عکس)')]):
        X, Y = np.meshgrid(np.linspace(-2.4, 2.4, 24), np.linspace(-2.4, 2.4, 24))
        U = A[0, 0] * X + A[0, 1] * Y; V = A[1, 0] * X + A[1, 1] * Y
        ax.streamplot(X, Y, U, V, color=np.hypot(U, V) + 0.1, cmap='viridis',
                      density=1.05, linewidth=0.9)
        for r in (0.7, 1.3, 2.0):
            th = np.linspace(0, 2 * np.pi, 200)
            ax.plot(r * np.cos(th), r * np.sin(th), 'k-', lw=1.1, alpha=0.75)
        ax.plot(0, 0, 'ko', ms=5)
        ax.set_xlim(-2.4, 2.4); ax.set_ylim(-2.4, 2.4); ax.set_aspect('equal')
        ax.set_title(ttl, fontsize=11); ax.set_xlabel('$x_1$'); ax.set_ylabel('$x_2$')
    fig.tight_layout(); _save(fig, 'oscillator.png')

def fig_grid_portraits():
    specs = [
        (np.diag([-2.0, -1.0]), 'گره پایدار (چشمهٔ وارون)', 'sink'),
        (np.diag([2.0, 1.0]), 'گره ناپایدار (چشمه)', 'source'),
        (np.diag([2.0, -1.0]), 'نقطهٔ زین‌اسبی', 'saddle'),
        (np.array([[-0.5, -1.], [1, -0.5]]), 'مارپیچ پایدار (کانون)', 'spiral in'),
        (np.array([[0.5, -1.], [1, 0.5]]), 'مارپیچ ناپایدار (کانون)', 'spiral out'),
        (np.array([[0., -1], [1, 0]]), 'مرکز', 'center'),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(12, 7.6))
    for ax, (A, ttl, _k) in zip(axes.flat, specs):
        X, Y = np.meshgrid(np.linspace(-2.5, 2.5, 22), np.linspace(-2.5, 2.5, 22))
        U = A[0, 0] * X + A[0, 1] * Y; V = A[1, 0] * X + A[1, 1] * Y
        ax.streamplot(X, Y, U, V, color=np.hypot(U, V) + 0.1, cmap='viridis',
                      density=1.0, linewidth=0.85)
        ax.plot(0, 0, 'ko', ms=4)
        ax.axhline(0, color='#999', lw=0.5); ax.axvline(0, color='#999', lw=0.5)
        ax.set_xlim(-2.5, 2.5); ax.set_ylim(-2.5, 2.5)
        ax.set_title(ttl, fontsize=11)
    fig.tight_layout(); _save(fig, 'grid_portraits.png')

def fig_classification_chart():
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    tau = np.linspace(-3.4, 3.4, 500); par = tau ** 2 / 4.0
    ax.fill_between(tau, -2.2, 0, color='#f3c2c2', alpha=0.85)
    ax.fill_between(tau, 0, np.minimum(par, 6), color='#bde3c8', alpha=0.9)
    ax.fill_between(tau, np.minimum(par, 6), 6, color='#bcd4f2', alpha=0.9)
    ax.plot(tau, par, 'k--', lw=1.4)
    ax.axhline(0, color='k', lw=1.1); ax.axvline(0, color='k', lw=0.7)
    ax.set_xlim(-3.4, 3.4); ax.set_ylim(-2.2, 6)
    ax.set_xlabel(r'ردّ ماتریس: $\tau=\mathrm{tr}(A)$', fontsize=12)
    ax.set_ylabel(r'دترمینان: $\Delta=\det(A)$', fontsize=12)
    ax.text(0, 5.3, 'مرکز', ha='center', fontsize=11)
    ax.text(2.45, 4.9, 'مارپیچ ناپایدار', ha='center', fontsize=10)
    ax.text(-2.45, 4.9, 'مارپیچ پایدار', ha='center', fontsize=10)
    ax.text(2.5, 1.5, 'گره ناپایدار', ha='center', fontsize=10)
    ax.text(-2.5, 1.5, 'گره پایدار', ha='center', fontsize=10)
    ax.text(0, -1.1, 'نقطهٔ زین‌اسبی', ha='center', fontsize=11)
    ax.set_title(r'دسته‌بندی سیستم‌های خطی ساده بر حسب $(\tau,\Delta)$', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'classification.png')

def fig_spiral_B():
    B = np.array([[2., 1], [-2, 4]])
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    X, Y = np.meshgrid(np.linspace(-2.6, 2.6, 26), np.linspace(-2.6, 2.6, 26))
    ax.streamplot(X, Y, B[0, 0] * X + B[0, 1] * Y, B[1, 0] * X + B[1, 1] * Y,
                  color=np.hypot(B[0, 0] * X + B[0, 1] * Y, B[1, 0] * X + B[1, 1] * Y) + 0.1,
                  cmap='plasma', density=1.1, linewidth=0.85)
    f = lambda z: B @ z
    for p0 in [(1.6, 0.2), (0.3, -1.7), (-1.4, -0.6), (0.8, 1.5)]:
        xs = rk4(f, p0, np.linspace(0, -1.6, 350))
        ax.plot(xs[:, 0], xs[:, 1], 'w-', lw=1.6)
        ax.plot(xs[:, 0], xs[:, 1], 'k-', lw=0.8)
        ax.plot(p0[0], p0[1], 'ko', ms=4)
    ax.plot(0, 0, 'ro', ms=6, mec='k')
    ax.axhline(0, color='#999', lw=0.5); ax.axvline(0, color='#999', lw=0.5)
    ax.set_xlim(-2.6, 2.6); ax.set_ylim(-2.6, 2.6)
    ax.set_xlabel('$x_1$'); ax.set_ylabel('$x_2$')
    ax.set_title(r'مثال جزوه: مارپیچ ناپایدار $\lambda=3\pm i$', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'spiral_B.png')

def fig_node_A():
    A = np.array([[2., -7], [3, -8]])
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    X, Y = np.meshgrid(np.linspace(-3, 3, 26), np.linspace(-3, 3, 26))
    ax.streamplot(X, Y, A[0, 0] * X + A[0, 1] * Y, A[1, 0] * X + A[1, 1] * Y,
                  color=np.hypot(A[0, 0] * X + A[0, 1] * Y, A[1, 0] * X + A[1, 1] * Y) + 0.1,
                  cmap='viridis', density=1.1, linewidth=0.85)
    for slope, lbl in [(1.0, r'$\lambda=-5$'), (3 / 7, r'$\lambda=-1$')]:
        xs = np.linspace(-3, 3, 50)
        ax.plot(xs, slope * xs, 'r--', lw=1.5)
        ax.text(2.2, slope * 2.2 + 0.18, lbl, color='#b23a48', fontsize=11, fontweight='bold')
    f = lambda z: A @ z
    for p0 in [(2.0, 1.6), (-1.8, 2.2), (0.5, -2.4), (-2.4, -1.2)]:
        xs = rk4(f, p0, np.linspace(0, 2.2, 350))
        ax.plot(xs[:, 0], xs[:, 1], 'w-', lw=1.7); ax.plot(xs[:, 0], xs[:, 1], 'k-', lw=0.85)
        ax.plot(p0[0], p0[1], 'ko', ms=4)
    ax.plot(0, 0, 'ro', ms=6, mec='k')
    ax.axhline(0, color='#999', lw=0.5); ax.axvline(0, color='#999', lw=0.5)
    ax.set_xlim(-3, 3); ax.set_ylim(-3, 3)
    ax.set_xlabel('$x_1$'); ax.set_ylabel('$x_2$')
    ax.set_title(r'مثال جزوه: گره پایدار با $\lambda_1=-1$ و $\lambda_2=-5$', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'node_A.png')

def fig_nullclines():
    # Lotka-Volterra: x' = x(1-y) ; y' = y(x-1)  -- nullclines x=1 and y=1
    def f(z): return np.array([z[0] * (1 - z[1]), z[1] * (z[0] - 1)])
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    X, Y = np.meshgrid(np.linspace(0.05, 2.6, 34), np.linspace(0.05, 2.6, 34))
    ax.streamplot(X, Y, X * (1 - Y), Y * (X - 1), color=np.hypot(X * (1 - Y), Y * (X - 1)) + 0.05,
                  cmap='YlGnBu', density=1.15, linewidth=0.85)
    ax.axhline(1.0, color='#b23a48', lw=2.6)
    ax.axvline(1.0, color='#0d4f7c', lw=2.6)
    for p0 in [(0.5, 1.6), (2.0, 1.7), (1.8, 0.5), (0.4, 0.55), (2.2, 1.1)]:
        tr = rk4(f, p0, np.linspace(0, 14, 900))
        ax.plot(tr[:, 0], tr[:, 1], 'k-', lw=1.05, alpha=0.8)
        ax.plot(p0[0], p0[1], 'ko', ms=4)
    ax.plot(1, 1, 'o', color='#b23a48', ms=8, mec='k', mew=1.0)
    ax.text(1.12, 1.10, 'تعادل (۱،۱)', fontsize=11, fontweight='bold', color='#b23a48')
    ax.text(2.05, 0.82, 'هم‌شیب افقی: y=۱', color='#b23a48', fontsize=10.5, fontweight='bold')
    ax.text(1.06, 2.32, 'هم‌شیب عمودی: x=۱', color='#0d4f7c', fontsize=10.5, fontweight='bold')
    ax.set_xlim(0, 2.6); ax.set_ylim(0, 2.6)
    ax.set_xlabel('x (شکار)'); ax.set_ylabel('y (شکارچی)')
    ax.set_title(r'هم‌شیب‌ها: $\dot{x}=x(1-y),\ \dot{y}=y(x-1)$ (شکار و شکارچی)', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'nullclines.png')

def fig_double_well():
    def f(z): return np.array([z[1], z[0] - z[0] ** 3])
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    X, Y = np.meshgrid(np.linspace(-2, 2, 30), np.linspace(-2, 2, 30))
    ax.streamplot(X, Y, Y, X - X ** 3, color=np.hypot(Y, X - X ** 3) + 0.1,
                  cmap='coolwarm', density=1.1, linewidth=0.85)
    for p0 in [(0.3, 0.5), (1.4, 0.4), (-1.3, -0.5), (0.9, -0.9), (-0.8, 0.9)]:
        for sgn in (1, -1):
            tr = rk4(f, p0, np.linspace(0, sgn * 5, 450))
            ax.plot(tr[:, 0], tr[:, 1], 'g-', lw=1.1)
    for fp, lab in [((0, 0), 'زین'), ((1, 0), 'مرکز'), ((-1, 0), 'مرکز')]:
        ax.plot(fp[0], fp[1], 'ko', ms=6)
        ax.text(fp[0], fp[1] + 0.22, lab, ha='center', fontsize=11, fontweight='bold')
    ax.axhline(0, color='#999', lw=0.5); ax.axvline(0, color='#999', lw=0.5)
    ax.set_xlim(-2, 2); ax.set_ylim(-2, 2)
    ax.set_xlabel('x'); ax.set_ylabel('y')
    ax.set_title(r'خطی‌سازی و رفتار موضعی: $\dot{x}=y,\ \dot{y}=x-x^3$', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'double_well.png')

def fig_limit_cycle():
    def f(z):
        x, y = z; r2 = x * x + y * y
        return np.array([x - y - x * r2, x + y - y * r2])
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    X, Y = np.meshgrid(np.linspace(-1.9, 1.9, 30), np.linspace(-1.9, 1.9, 30))
    U = X - Y - X * (X ** 2 + Y ** 2); V = X + Y - Y * (X ** 2 + Y ** 2)
    ax.streamplot(X, Y, U, V, color=np.hypot(U, V) + 0.1, cmap='plasma', density=1.1, linewidth=0.85)
    for p0 in [(0.25, 0), (0.6, 0.3), (1.5, 0), (0, 1.45), (-1.3, 0.4)]:
        tr = rk4(f, p0, np.linspace(0, 11, 700))
        ax.plot(tr[:, 0], tr[:, 1], 'b-', lw=1.25)
        ax.plot(p0[0], p0[1], 'ko', ms=4)
    circ = plt.Circle((0, 0), 1, fill=False, color='red', lw=2, ls='--')
    ax.add_patch(circ)
    ax.text(0.75, 0.88, 'دور حدی پایدار r=۱', color='#b23a48', fontsize=11, fontweight='bold')
    ax.plot(0, 0, 'ko', ms=6)
    ax.axhline(0, color='#999', lw=0.5); ax.axvline(0, color='#999', lw=0.5)
    ax.set_xlim(-1.9, 1.9); ax.set_ylim(-1.9, 1.9); ax.set_aspect('equal')
    ax.set_xlabel('x'); ax.set_ylabel('y')
    ax.set_title('دور حدی از دیدگاه پوانکاره–بندیکسون', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'limit_cycle.png')

def fig_pendulum():
    def f(z): return np.array([z[1], -np.sin(z[0])])
    fig, ax = plt.subplots(figsize=(6.6, 4.9))
    X, Y = np.meshgrid(np.linspace(-np.pi, np.pi, 34), np.linspace(-3, 3, 26))
    ax.streamplot(X, Y, Y, -np.sin(X), color=np.hypot(Y, -np.sin(X)) + 0.1,
                  cmap='autumn', density=1.05, linewidth=0.8)
    xx = np.linspace(-np.pi, np.pi, 240); yy = np.linspace(-3, 3, 240)
    XX, YY = np.meshgrid(xx, yy)
    ax.contour(XX, YY, 0.5 * YY ** 2 - np.cos(XX), levels=[-0.9, -0.4, 0.2, 0.9, 1.6, 2.4],
               colors='k', linestyles=':', alpha=0.65, linewidths=0.9)
    for fp in [(-np.pi, 0), (0, 0), (np.pi, 0)]:
        ax.plot(fp[0], fp[1], 'ko', ms=6)
    ax.text(0, 0.35, 'تعادل پایدار', ha='center', fontsize=10, fontweight='bold')
    ax.text(-np.pi + 0.75, 0.35, 'زین', ha='center', fontsize=10, fontweight='bold')
    ax.set_xlim(-np.pi, np.pi); ax.set_ylim(-3, 3)
    ax.set_xlabel('x'); ax.set_ylabel('y')
    ax.set_title(r'آونگ همیلتونی: $H=\frac{y^2}{2}-\cos x$', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'pendulum.png')

def fig_lyapunov():
    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    def f(z): return np.array([z[1], -z[0] - z[1]])
    X, Y = np.meshgrid(np.linspace(-2.2, 2.2, 28), np.linspace(-2.2, 2.2, 28))
    ax.streamplot(X, Y, Y, -X - Y, color=np.hypot(Y, -X - Y) + 0.1, cmap='viridis',
                  density=1.05, linewidth=0.85)
    for R in (0.7, 1.2, 1.8):
        th = np.linspace(0, 2 * np.pi, 200)
        ax.plot(R * np.cos(th), R * np.sin(th), 'r--', lw=1.5)
    ax.text(1.25, 1.15, 'V=x²+y²=ثابت', color='#b23a48', fontsize=10.5, fontweight='bold')
    for p0 in [(1.8, 0.3), (-1.5, 1.2), (0.6, -1.9)]:
        tr = rk4(f, p0, np.linspace(0, 8, 600))
        ax.plot(tr[:, 0], tr[:, 1], 'm-', lw=1.3)
        ax.plot(p0[0], p0[1], 'ko', ms=4)
    ax.plot(0, 0, 'ko', ms=6)
    ax.axhline(0, color='#999', lw=0.5); ax.axvline(0, color='#999', lw=0.5)
    ax.set_xlim(-2.2, 2.2); ax.set_ylim(-2.2, 2.2)
    ax.set_xlabel('x'); ax.set_ylabel('y')
    ax.set_title('تابع لیاپانوف نوسانگر میرا و مسیرهای مارپیچی', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'lyapunov.png')

def fig_poincare():
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    th = np.linspace(0, 9 * 2 * np.pi, 900)
    r = 1.7 - 1.35 * (1 - np.exp(-th / 14.0))
    ax.plot(r * np.cos(th), r * np.sin(th), 'b-', lw=1.6)
    circ = plt.Circle((0, 0), 1, fill=False, color='red', lw=2, ls='--')
    ax.add_patch(circ)
    ax.plot([-2, 2], [0, 0], color='#0e7c66', lw=2.4)
    # crossings on +x axis
    cross = []
    for k in range(0, 9):
        t0 = 2 * np.pi * k
        rr = 1.7 - 1.35 * (1 - np.exp(-t0 / 14.0))
        cross.append(rr)
        ax.plot(rr, 0, 'o', color='#0e7c66', ms=6, mec='k', mew=0.7, zorder=5)
    ax.text(1.28, 0.22, r'مقطع $\Sigma$', color='#0e7c66', fontsize=12, fontweight='bold')
    ax.text(0.72, 0.8, 'دور حدی', color='#b23a48', fontsize=11, fontweight='bold')
    ax.text(-1.95, 1.65, 'مدار از بیرون به دور حدی نزدیک می‌شود', fontsize=10.5)
    ax.plot(0, 0, 'ko', ms=5)
    ax.set_xlim(-2, 2); ax.set_ylim(-2, 2); ax.set_aspect('equal')
    ax.set_xlabel('x'); ax.set_ylabel('y')
    ax.set_title(r'نگاشت پوانکاره: برخوردهای متوالی مدار با مقطع $\Sigma$', fontsize=12, fontweight='bold')
    fig.tight_layout(); _save(fig, 'poincare.png')

def fig_shear():
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    gx, gy = np.meshgrid(np.linspace(-1.5, 1.5, 7), np.linspace(0, 2, 5))
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    E = np.array([[1., 1], [0, 1]])   # e^{[[0,1],[0,0]] * 1}
    moved = pts @ E.T
    axes[0].plot(pts[:, 0], pts[:, 1], 'o', color='#0d4f7c', ms=4)
    for c in [(-1.5, 0), (1.5, 0), (1.5, 2), (-1.5, 2)]:
        pass
    sq = np.array([[-1.5, 0], [1.5, 0], [1.5, 2], [-1.5, 2], [-1.5, 0]])
    axes[0].plot(sq[:, 0], sq[:, 1], 'k-', lw=1.4)
    moved_sq = sq @ E.T
    axes[1].plot(moved[:, 0], moved[:, 1], 'o', color='#6c3fb5', ms=4)
    axes[1].plot(moved_sq[:, 0], moved_sq[:, 1], 'k-', lw=1.4)
    for ax, ttl in zip(axes, ['وضعیت اولیه t=۰', 'پس از زمان t=۱ : برش (shear)']):
        ax.set_xlim(-2.2, 4.2); ax.set_ylim(-0.4, 2.6); ax.set_aspect('equal')
        ax.grid(alpha=0.3); ax.set_title(ttl, fontsize=11, fontweight='bold')
        ax.set_xlabel('$x_1$'); ax.set_ylabel('$x_2$')
    fig.tight_layout(); _save(fig, 'shear.png')

def make_figures():
    fig_time_series(); fig_phase_lines(); fig_oscillator(); fig_grid_portraits()
    fig_classification_chart(); fig_spiral_B(); fig_node_A(); fig_nullclines()
    fig_double_well(); fig_limit_cycle(); fig_pendulum(); fig_lyapunov()
    fig_poincare(); fig_shear()


# ------------------------------------------------------------- story helpers
STORY = []
TOC_ENTRIES = []          # (level, text)  level 0 = فصل, 1 = بخش
PAGE_MAP = {}             # text -> page (از دور اول ساخت)

FA_DIGITS = '۰۱۲۳۴۵۶۷۸۹'
def fa_num(n):
    return ''.join(FA_DIGITS[int(c)] if c.isdigit() else c for c in str(n))

def TSP(h=2):
    STORY.append(Spacer(1, h * mm))

def PB():
    STORY.append(PageBreak())

_BOX_STYLE = {
    'def':  (DEF_BG, DEF_BAR, PRIMARY_D),
    'thm':  (THM_BG, THM_BAR, HexColor('#8e2434')),
    'ex':   (EX_BG, EX_BAR, HexColor('#0a5c4a')),
    'note': (NOTE_BG, NOTE_BAR, HexColor('#8a6408')),
    'joz':  (JOZ_BG, JOZ_BAR, HexColor('#4b2a85')),
}
_box_lab_styles = {}
def _box_lab_style(kind, color):
    if kind not in _box_lab_styles:
        _box_lab_styles[kind] = _st('boxlab_' + kind, fontName='VazirB', fontSize=10.8,
                                    leading=17, textColor=color)
    return _box_lab_styles[kind]

def _box_items(items, width, lab_style):
    inner = []
    for it in items:
        if isinstance(it, tuple) and it and it[0] == 'F':
            inner.append(Fm(it[1], fs=12, maxw_cm=min(13, width / cm - 1.5)))
            inner.append(Spacer(1, 1.0 * mm))
        elif isinstance(it, tuple) and it and it[0] == 'M':
            if len(it) > 3 and isinstance(it[3], list):
                _cells = []
                if it[1]: _cells.append(Fm(it[1], fs=12, maxw_cm=8.0))
                _cells.append(MatImg(it[2], fs=12))
                _cells.append(Fm(r'\times', fs=12, maxw_cm=2.0))
                _cells.append(MatImg(it[3], fs=12, brack='()'))
                _t = Table([_cells], colWidths=[None] * len(_cells))
                _t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                                        ('LEFTPADDING', (0, 0), (-1, -1), 3),
                                        ('RIGHTPADDING', (0, 0), (-1, -1), 3)]))
                _t.hAlign = 'CENTER'
                inner.append(_t)
            else:
                inner.append(MatRow(it[1], it[2], it[3] if len(it) > 3 else None, fs=12))
            inner.append(Spacer(1, 1.0 * mm))
        else:
            inner.append(_para(str(it), st_box, width))
            inner.append(Spacer(1, 0.9 * mm))
    return inner

def Box(kind, label, items, indent_right=0):
    bg, bar, lab_clr = _BOX_STYLE[kind]
    w = CONTENT_W - indent_right
    inner = [_para(label, _box_lab_style(kind, lab_clr), w - 20)]
    inner.append(Spacer(1, 1 * mm))
    inner.extend(_box_items(items, w - 20, _box_lab_style(kind, lab_clr)))
    t = Table([[inner]], colWidths=[w])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('LINEAFTER', (0, 0), (0, 0), 4, bar),
        ('BOX', (0, 0), (-1, -1), 0.5, HexColor('#c3cfdb')),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    t.hAlign = 'RIGHT'
    STORY.append(t); TSP(1)

def Def(title, *items):  Box('def', 'تعریف: ' + title, list(items))
def Thm(title, *items):  Box('thm', 'قضیه: ' + title, list(items))
def Ex(title, *items):   Box('ex', 'مثال: ' + title, list(items))
def Note(*items):        Box('note', 'نکته', list(items))
def Jazve(title, *items): Box('joz', 'از جزوهٔ درس — ' + title, list(items))

def P(text):
    STORY.append(_para(text, st_body, CONTENT_W)); TSP(0.9)

def Pcen(text, style=None):
    STORY.append(_para(text, style or st_cap, CONTENT_W)); TSP(2)

def B(items_text):
    STORY.append(_bullet_para(items_text, st_body, CONTENT_W)); TSP(0.8)

def NUM(n, text):
    lines = wrap_lines(text, st_body.fontName, st_body.fontSize, CONTENT_W - 20)
    parts = []
    for i, l in enumerate(lines):
        parts.append((fa_num(n) + '‌.&nbsp;&nbsp;&nbsp;' + fb(l, st_body)) if i == 0 else fb(l, st_body))
    STORY.append(Paragraph('<br/>'.join(parts), st_body)); TSP(0.8)

def H_chapter(text):
    TOC_ENTRIES.append((0, text))
    inner = _para(text, st_h1, CONTENT_W - 20)
    t = Table([[inner]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PRIMARY_D),
        ('LINEBELOW', (0, 0), (-1, -1), 2.5, GOLD),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    t.hAlign = 'RIGHT'
    t._toc_text = text; t._toc_level = 0
    STORY.append(t); TSP(2)

def H2(text):
    TOC_ENTRIES.append((1, text))
    STORY.append(Heading(text, st_h2, 1, CONTENT_W)); TSP(1)

def H3(text):
    STORY.append(Heading(text, st_h3, 2, CONTENT_W)); TSP(0.8)

def _eq_row(flowables, num):
    center_tbl = Table([flowables], colWidths=[None] * len(flowables))
    center_tbl.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                                    ('LEFTPADDING', (0, 0), (-1, -1), 3),
                                    ('RIGHTPADDING', (0, 0), (-1, -1), 3),
                                    ('TOPPADDING', (0, 0), (-1, -1), 1),
                                    ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
    center_tbl.hAlign = 'CENTER'
    if num:
        nump = Paragraph(esc(S(num)), st_eqnum)
        t = Table([[nump, center_tbl]], colWidths=[1.8 * cm, CONTENT_W - 1.8 * cm])
        t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                               ('LEFTPADDING', (0, 0), (-1, -1), 2),
                               ('RIGHTPADDING', (0, 0), (-1, -1), 2),
                               ('TOPPADDING', (0, 0), (-1, -1), 2),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
        t.hAlign = 'CENTER'
        return t
    return center_tbl

def F(latex, num=None):
    STORY.append(_eq_row([Fm(latex, fs=12, maxw_cm=13.5)], num)); TSP(1.15)

def M(prefix, rows, suffix=None, num=None, fs=12, rows2=None, brack2='()'):
    if rows2 is not None:
        cells = []
        if prefix: cells.append(Fm(prefix, fs=fs, maxw_cm=8.0))
        cells.append(MatImg(rows, fs=fs))
        cells.append(Fm(r'\times', fs=fs, maxw_cm=2.0))
        cells.append(MatImg(rows2, fs=fs, brack=brack2))
        _t = Table([cells], colWidths=[None] * len(cells))
        _t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                                ('LEFTPADDING', (0, 0), (-1, -1), 3),
                                ('RIGHTPADDING', (0, 0), (-1, -1), 3)]))
        _t.hAlign = 'CENTER'
        STORY.append(_eq_row([_t], num)); TSP(1.15); return
    STORY.append(_eq_row([MatRow(prefix, rows, suffix, fs=fs)], num)); TSP(1.15)

def Fig_(fname, caption, width_cm=13):
    from PIL import Image as PILImage
    path = os.path.join(ASSETS, fname)
    with PILImage.open(path) as im:
        iw, ih = im.size
    w = width_cm * cm; h = w * ih / iw
    img = Image(path, width=w, height=h); img.hAlign = 'CENTER'
    cap = _para(caption, st_cap, CONTENT_W - 1 * cm)
    STORY.append(KeepTogether([img, Spacer(1, 1.5 * mm), cap])); TSP(2)

st_cell_c = _st('cell_c', fontSize=10, leading=13.5, alignment=TA_CENTER)
st_cell_cr = _st('cell_cr', fontSize=10.5, leading=17, alignment=TA_RIGHT)
st_cell_b_c = _st('cell_b_c', fontName='VazirB', fontSize=10, leading=15,
                  alignment=TA_CENTER, textColor=white)
st_cell_b_r = _st('cell_b_r', fontName='VazirB', fontSize=10, leading=15,
                  alignment=TA_RIGHT, textColor=white)

def DataTable(headers, rows, col_ws_cm, header_align='right', aligns=None):
    """headers/rows به ترتیب منطقی فارسی (اولین ستون = راست‌ترین ستون دیداری)."""
    total = sum(col_ws_cm) * cm
    phys_ws = [w * cm for w in reversed(col_ws_cm)]
    hs = st_cell_b_r if header_align == 'right' else st_cell_b_c
    hlist = list(reversed(headers))
    data = [[_para(h, hs, phys_ws[j] - 12) for j, h in enumerate(hlist)]]
    if aligns is None:
        aligns = [header_align] * len(headers)
    phys_aligns = list(reversed(aligns))
    for r in rows:
        prow = []
        for j, cell in enumerate(reversed(r)):
            sty = st_cell_cr if phys_aligns[j] == 'right' else st_cell_c
            if isinstance(cell, tuple) and cell and cell[0] == 'bold':
                sty = st_cell_r if phys_aligns[j] == 'right' else st_cell_c
                prow.append(_para(str(cell[1]), sty, phys_ws[j] - 12))
            elif hasattr(cell, 'wrap'):   # flowable (تصویر فرمول)
                prow.append(cell)
            else:
                prow.append(_para(str(cell), sty, phys_ws[j] - 12))
        data.append(prow)
    t = Table(data, colWidths=phys_ws, repeatRows=1)
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('LINEBELOW', (0, 0), (-1, 0), 1.2, GOLD),
        ('GRID', (0, 0), (-1, -1), 0.5, RULE_CLR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(('BACKGROUND', (0, i), (-1, i), LIGHT_BG))
    t.setStyle(TableStyle(style))
    t.hAlign = 'CENTER'
    STORY.append(t); TSP(3)

def TableTitle(text):
    STORY.append(_para(text, _st('tt_' + str(abs(hash(text)) % 99999), fontName='VazirB',
                                 fontSize=11, leading=19, alignment=TA_CENTER,
                                 textColor=PRIMARY_D), CONTENT_W)); TSP(1.5)

# --------------------------------------------------------------- title page
def title_page():
    TSP(10)
    banner = Table([[_para('به نام خدا', _st('tp1', fontName='VazirXB', fontSize=20, leading=30,
                                            alignment=TA_CENTER, textColor=white), CONTENT_W - 30)]],
                   colWidths=[CONTENT_W * 0.72])
    banner.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), PRIMARY_D),
                                ('TOPPADDING', (0, 0), (-1, -1), 10),
                                ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
                                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                                ('RIGHTPADDING', (0, 0), (-1, -1), 10)]))
    banner.hAlign = 'CENTER'
    STORY.append(banner); TSP(12)
    STORY.append(_para('دانشگاه شهید مدنی آذربایجان', _st('tp2', fontName='VazirB', fontSize=17, leading=28, alignment=TA_CENTER), CONTENT_W)); TSP(2)
    STORY.append(_para('دانشکدهٔ علوم ریاضی', _st('tp3', fontSize=14, leading=24, alignment=TA_CENTER), CONTENT_W)); TSP(8)
    rule = Table([['']], colWidths=[CONTENT_W * 0.45])
    rule.setStyle(TableStyle([('LINEBELOW', (0, 0), (-1, -1), 2, GOLD),
                              ('TOPPADDING', (0, 0), (-1, -1), 2),
                              ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    rule.hAlign = 'CENTER'
    STORY.append(rule); TSP(10)
    STORY.append(_para('پروژهٔ درس مبانی سیستم‌های دینامیکی', st_title, CONTENT_W)); TSP(12)
    STORY.append(_para('عنوان پروژه', _st('tp4', fontName='VazirB', fontSize=12, leading=20, alignment=TA_CENTER, textColor=GREY), CONTENT_W)); TSP(2)
    STORY.append(_para('بررسی جامع درس مبانی سیستم‌های دینامیکی', _st('tp5', fontName='VazirB', fontSize=15, leading=26, alignment=TA_CENTER), CONTENT_W)); TSP(2)
    STORY.append(_para('فصل‌های چهارم، پنجم و ششم کتاب و جزوهٔ درس، همراه با مثال‌های حل‌شده',
                       _st('tp6', fontSize=11, leading=20, alignment=TA_CENTER, textColor=GREY), CONTENT_W)); TSP(14)
    # info box: physical columns [value | label]  (label rightmost)
    lab_st = _st('tp_lab', fontName='VazirB', fontSize=11.5, leading=20, textColor=PRIMARY_D)
    val_st = _st('tp_val', fontSize=12, leading=20)
    lab_st_c = _st('tp_lab_c', fontName='VazirB', fontSize=11.5, leading=20, alignment=TA_CENTER, textColor=PRIMARY_D)
    rows = [
        ('جناب آقای دکتر حقیقت‌دوست', 'استاد گرامی'),
        ('نادیا خاندار — دانشجوی کارشناسی ریاضیات و کاربردها', 'تهیه‌کننده'),
        ('نیمسال اول سال تحصیلی ۱۴۰۵–۱۴۰۶', 'سال تحصیلی'),
    ]
    data = [[_para(v, val_st, CONTENT_W * 0.62 - 14), _para(l, lab_st_c, CONTENT_W * 0.38 - 14)] for v, l in rows]
    t = Table(data, colWidths=[CONTENT_W * 0.62, CONTENT_W * 0.38])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT_BG),
        ('BOX', (0, 0), (-1, -1), 0.7, RULE_CLR),
        ('LINEBELOW', (0, 0), (-1, -2), 0.5, RULE_CLR),
        ('LINEBEFORE', (1, 0), (1, -1), 0.5, RULE_CLR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    t.hAlign = 'CENTER'
    STORY.append(t); TSP(12)
    STORY.append(_para('برگرفته از جزوهٔ درس مبانی سیستم‌های دینامیکی و فصل‌های چهارم تا ششم کتاب «نظریهٔ معادلات دیفرانسیل و سیستم‌های دینامیکی»',
                       _st('tp7', fontSize=10.5, leading=19, alignment=TA_CENTER, textColor=GREY), CONTENT_W))
    PB()

# ---------------------------------------------------------------------- TOC
def toc_table(entries, toc_pages):
    """entries: [(level,text)] کامل (شامل فصل‌ها). toc_pages: dict یا None."""
    st_t1 = _st('toc1x', fontName='VazirB', fontSize=10.5, leading=14.5, textColor=PRIMARY_D)
    st_t2 = _st('toc2x', fontSize=10, leading=13.5, rightIndent=18)
    pn_st = _st('tocpnx', fontSize=10, leading=13.5, alignment=TA_LEFT, textColor=GREY)
    col_title, col_page = CONTENT_W * 0.84, CONTENT_W * 0.16
    data = []
    for lvl, text in entries:
        if lvl == 0 and text == 'فهرست مطالب':
            continue
        pg = ''
        if toc_pages and text in toc_pages:
            pg = fa_num(toc_pages[text])
        sty = st_t1 if lvl == 0 else st_t2
        title_p = _para(text, sty, col_title - 10)
        pn_p = Paragraph(esc(S(pg)) if pg else '', pn_st)
        data.append([pn_p, '', title_p])   # physical: [شماره صفحه | نقطه‌چین | عنوان]
    t = Table(data, colWidths=[col_page, CONTENT_W * 0.0 + 0.01 * cm, col_title])
    # در ReportLab ستون‌های با عرض صفر مجاز نیست؛ نقطه‌چین با LINEBELOW روی ستون عنوان اعمال می‌شود
    sty = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
           ('LEFTPADDING', (0, 0), (-1, -1), 3),
           ('RIGHTPADDING', (0, 0), (-1, -1), 3),
           ('TOPPADDING', (0, 0), (-1, -1), 1.1),
           ('BOTTOMPADDING', (0, 0), (-1, -1), 1.1),
           ('LINEBELOW', (2, 0), (2, -1), 0.4, HexColor('#d7e0ea'))]
    t.setStyle(TableStyle(sty))
    t.hAlign = 'CENTER'
    return t


# =================================================================== STORY
def _heading0(text):
    TOC_ENTRIES.append((0, text))
    STORY.append(Heading(text, st_h2, 0, CONTENT_W)); TSP(1.2)

def build_story(toc_pages=None):
    STORY.clear(); TOC_ENTRIES.clear()
    # ---------------------------------------------------------- صفحهٔ عنوان
    title_page()
    # ------------------------------------------------------------- پیش‌گفتار
    _heading0('پیش‌گفتار')
    P('مبانی سیستم‌های دینامیکی رفتار کیفی همهٔ جواب‌های یک معادلهٔ دیفرانسیل را در کنار هم مطالعه می‌کند: جواب‌ها از کجا آغاز می‌شوند، به کجا میل می‌کنند و آیا به یک نقطهٔ تعادل نزدیک می‌شوند یا از آن دور می‌گردند؟ همین نگاه هندسی، این درس را به ابزاری برای فیزیک، زیست‌شناسی، اقتصاد و مهندسی تبدیل می‌کند؛ جایی که اغلب جواب بسته وجود ندارد، اما پاسخ کیفی سؤال‌های مهم کاملاً در دسترس است.')
    P('این گزارش بر دو منبع استوار است: کتاب «نظریهٔ معادلات دیفرانسیل و سیستم‌های دینامیکی» (فصل‌های چهارم تا ششم) و جزوهٔ دست‌نویس درس. مثال‌ها و نکته‌های جزوه عیناً وارد متن شده و با باکس‌های بنفش «از جزوهٔ درس» مشخص شده‌اند و محاسبات نمادینشان بازبینی شده است.')
    H2('چکیده')
    P('فصل چهارم زبان هندسی درس را می‌سازد: سیستم دینامیکی، فضای فاز، خودگردانی و انتقال زمانی، انواع نقاط ساکن یک‌بعدی و دوبعدی، تعریف‌های پایداری و نگاشت شار. فصل پنجم سیستم‌های خطی را برحسب ردّ و دترمینان دسته‌بندی می‌کند (گره، زین‌اسبی، مارپیچ، مرکز) و نمای ماتریسی را با مثال‌های جزوه محاسبه می‌نماید. فصل ششم پلی میان خطی و غیرخطی است: خطی‌سازی و قضیهٔ هرتمن–گروبمن، توابع لیاپانوف و اصل لاسال، انتگرال‌های اولیه و سیستم‌های همیلتونی، دورهای حدی، نگاشت پوانکاره و نظریهٔ پوانکاره–بندیکسون. در پایان، یک نقشهٔ راه پنج‌مرحله‌ای برای تحلیل هر سیستم دوبعدی ارائه می‌شود.')
    H2('نمادها و قراردادها')
    TableTitle('جدول ۱: نمادهای به‌کاررفته در گزارش')
    DataTable(
        ['نماد', 'معنا'],
        [
            ['x(t) ∈ Rⁿ', 'وضعیت سیستم در زمان t؛ بردار حالت در فضای فاز'],
            ["x'  (یا ẋ)", 'مشتق زمانی؛ در فرمول‌های نمایشی با نقطه روی x نوشته شده است'],
            ['f(x)  ,  X(x)', 'میدان برداری؛ سرعت حرکت در نقطهٔ x'],
            ['D ⊆ Rⁿ', 'فضای باز (ناحیهٔ تعریف سیستم) که معمولاً یک مجموعهٔ باز است'],
            ['x*', 'نقطهٔ ثابت (ساکن، ایستا یا تعادل): جایی که f(x*) = ۰'],
            ['φ_t(x₀)', 'نگاشت شار (وضعیت): نقطهٔ x₀ پس از زمان t'],
            ['A  ,  λ  ,  u', 'به‌ترتیب ماتریس سیستم، مقدار ویژه و بردار ویژه'],
            ['τ = tr(A)  ,  Δ = det(A)', 'ردّ و دترمینان ماتریس A'],
            ['e^(At)', 'نمای ماتریسی؛ عملگر وضعیت سیستم خطی x\' = Ax'],
        ],
        [5.2, 11.8], aligns=['center', 'right'])
    toc_insert_at = len(STORY)
    PB()

    # ============================================================ فصل چهارم
    H_chapter('فصل چهارم: سیستم‌های دینامیکی')
    P('فصل چهارم کتاب دروازهٔ ورود به نظریهٔ سیستم‌های دینامیکی است: معادلهٔ دیفرانسیل یک میدان برداری در فضای هندسی است و جواب‌ها منحنی‌هایی در جهت بردارهاش هستند. جزوهٔ درس نیز از همین نقطه آغاز می‌شود و تا سیستم‌های دوبعدی و مفهوم شار پیش می‌رود.')

    H2('۴-۱ سیستم دینامیکی چیست؟')
    P('سیستم دینامیکی سامانه‌ای است که وضعیت آن با زمان تغییر می‌کند. اگر زمان پیوسته باشد، وضعیت در هر لحظهٔ حقیقی t تعریف می‌شود و اگر گسسته باشد، فقط در زمان‌های صحیح ظاهر می‌گردد. وضعیت با بردار x(t) در فضای Rⁿ نمایش داده می‌شود که هر مؤلفهٔ آن یک کمیت حالت (مانند جمعیت، دما یا سرعت) است:')
    F(r"x(t)\in\mathbb{R}^{n},\qquad t\in\mathbb{R},\qquad t\in\mathbb{N}", '(۴-۱)')
    Jazve('تعریف‌ها در جزوه', 'در جزوه آمده است: داینامیک گسسته وقتی است که t∈N و داینامیک پیوسته وقتی است که t∈R. پدیده‌ای که با زمان تغییر می‌کند یک سیستم دینامیکی است و وضعیت آن در هر لحظه برداری x(t)∈Rⁿ است.')
    P('معادلهٔ حاکم، وضعیت را تابعی از وضعیت و زمان مشخص می‌کند و دو حالت کلی دارد:')
    P('(۱) سیستم غیرخودگردان، وقتی تابع f هم به وضعیت و هم به زمان وابسته است:')
    F(r"\dot{x}=f(x,t)", '(۴-۲)')
    P('(۲) سیستم خودگردان، وقتی وابستگی به زمان حذف می‌شود:')
    F(r"\dot{x}=f(x)", '(۴-۳)')
    Def('سیستم خودگردان و غیرخودگردان',
        'اگر تابع f به زمان وابستگی صریح نداشته باشد، سیستم خودگردان (autonomous) نامیده می‌شود؛ یعنی قانون حرکت فقط به وضعیت فعلی بستگی دارد، نه به ساعت. در غیر این صورت سیستم غیرخودگردان است و تصویر فازش به زمان وابسته می‌ماند.')
    P('سیستم روی یک فضای باز D تعریف می‌شود؛ یعنی ناحیه‌ای از Rⁿ که در آن تابع f معتبر است. در جزوه، فضای باز با نوشتن همهٔ زوج‌های (وضعیت، سرعت) همان ناحیه مشخص می‌شود که نمایش هندسی آن یک زیرمجموعه از فضای فاز است:')
    F(r"D\subseteq\mathbb{R}^{n},\qquad \{(x,f(x))\ :\ x\in D\}", '(۴-۴)')
    Jazve('گام صفر پیش از هر تحلیلی',
        'در جزوه تأکید شده است که پیش از هر محاسبه‌ای دو کار انجام شود: نخست فضای باز مشخص گردد (دامنهٔ D و تابع f(x) روی آن) و دوم نقطه‌های ساکن یا ایستا، یعنی تعادل‌ها، از حل f(x)=۰ به دست آیند. بسیاری از خطاهای امتحانی از جا انداختن همین دو گام‌اند.')

    H2('۴-۲ سیستم‌های خودگردان: خاصیت انتقال زمانی')
    P('برای سیستم خودگردان، اگر x(t) یک جواب باشد، جواب جابه‌جاشده در زمان نیز جواب است؛ کافی است ساعت را به اندازهٔ یک ثابت c جلو ببریم. دلیلش ساده است: قانون حرکت به زمان وابسته نیست، گذشته و آیندهٔ یک مدار از نظر قوانین یکسان‌اند.')
    F(r"\eta(t)=\xi(t+c)\ \Longrightarrow\ \dot{\eta}(t)=X(\xi(t+c))=X(\eta(t))", '(۴-۵)')
    P('پیام هندسی این خاصیت آن است که منحنی‌های جواب روی نوارهای زمانی در جهت محور t افراز می‌شوند؛ یعنی فضای فاز x(t) به لایه‌هایی تقسیم می‌گردد که هر لایه تصویر همان منحنی جواب در یک برش زمانی دیگر است. کتاب این ایده را با انتقال منحنی‌ها در راستای محور زمان نشان می‌دهد.')
    Note('بر اساس قضیهٔ وجود و یکتایی جواب، اگر X و مشتق‌های جزئی آن پیوسته باشند از هر نقطهٔ D دقیقاً یک منحنی جواب می‌گذرد. نتیجهٔ مهم: دو مدار متمایز هرگز یکدیگر را قطع نمی‌کنند.')

    H2('۴-۳ سه مثال بنیادی جزوه: رشد، میرایی و انفجار در زمان محدود')
    Jazve('سه جواب صریح',
        'سه مثال یک‌بعدیِ آغاز جزوه سه رفتار بنیادی را نشان می‌دهند: رشد نمایی x′=x با جواب Neᵗ (مبدأ دافع)، میرایی x′=−x با جواب Ne^(−t) (مبدأ جاذب)، و انفجار در زمان محدود x′=x² با جواب N/(۱−tN) که در t=۱/N منفجر می‌شود و دیگر همهٔ زمان‌ها تعریف ندارد.')
    Fig_('time_series.png', 'شکل ۴-۱: سه رفتار بنیادی در سیستم‌های یک‌بعدی جزوه — رشد نمایی (x′=x)، میرایی (x′=−x) و انفجار در زمان محدود (x′=x²) که در t=۱ منفجر می‌شود.', 8.5)
    P('درس این سه مثال: در یک بعد سرنوشت جواب‌ها از جهت پیکان‌ها روی محور خوانده می‌شود، بی‌نیاز از حل معادله؛ همین ایده در بخش بعد روش خط فاز است.')

    H2('۴-۴ نقطه‌های ساکن یک‌بعدی و انواع آن‌ها')
    P('نقطه‌ای که در آن سرعت صفر است نقطهٔ ساکن نام دارد؛ سیستم برای همیشه در آن می‌ماند. نوع این نقطه با علامت f در دو سوی آن تعیین می‌شود:')
    Def('نقطهٔ ساکن (تعادل)',
        'نقطهٔ x* نقطهٔ ساکن یا تعادل سیستم x′=f(x) است هرگاه f(x*)=۰.')
    DataTable(
        ['نوع نقطهٔ ساکن', 'علامت f در چپِ x* / راستِ x*', 'رفتار جواب‌های نزدیک'],
        [
            ['جاذب (پایدار مجانبی)', '−  /  +', 'نزدیک‌شدن از هر دو طرف'],
            ['دافع (ناپایدار)', '+  /  −', 'دورشدن از هر دو طرف'],
            ['گذار (نیمه‌پایدار)', '+ / +  یا  − / −', 'نزدیک از یک سو و دور از سوی دیگر'],
            ['خنثی', 'f ≡ ۰ در همسایگی', 'هر نقطهٔ همسایگی تعادل است'],
        ],
        [4.2, 5.4, 7.4], aligns=['right', 'center', 'right'])
    Fig_('phase_lines.png', 'شکل ۴-۲: خط فاز سه سیستم جزوه. ستاره‌ها نقطه‌های ساکن‌اند و پیکان‌ها جهت حرکت روی محور را نشان می‌دهند؛ در پنل سوم نقطهٔ گذار دیده می‌شود که علامت جهت در دو سمت آن عوض نمی‌شود.', 9)
    Ex('مدل لجستیک رشد جمعیت',
        'معادلهٔ جزوه x′=x(۱−x) را در نظر بگیرید. نقطه‌های تعادل از x(۱−x)=۰ به دست می‌آیند: x*=۰ و x*=۱. جدول علامت چنین می‌دهد: برای x<۰ داریم f<۰ و برای ۰<x<۱ داریم f>۰؛ پس نقطهٔ ۰ دافع و نقطهٔ ۱ جاذب است. تفسیر جمعیتی: جمعیت کوچک رشد و جمعیت بزرگ‌تر از ظرفیت ۱ کاهش می‌یابد و در هر دو حالت به ظرفیت حمل ۱ می‌رسد.')
    Ex('سه نقطهٔ تعادل: x′ = x(1−x)(2−x)',
        'در مثال بعدی جزوه، کافی است علامت حاصل‌ضرب را در چهار بازهٔ جداشده با نقطه‌های ۰، ۱ و ۲ بخوانیم: در بازهٔ (−∞,۰) علامت منفی، در (۰,۱) مثبت، در (۱,۲) منفی و در (۲,∞) مثبت است. در نتیجه روی محور: نقطهٔ ۰ دافع، نقطهٔ ۱ جاذب و نقطهٔ ۲ دافع است. این مثال نشان می‌دهد که روش «جدول علامت + خط فاز» برای هر چندجمله‌ای یک‌بعدی، رفتار همهٔ جواب‌ها را معلوم می‌کند.')
    Jazve('هم‌ارزی کیفی دو سیستم',
        'جزوه نکتهٔ ظریف زیر را یادآوری می‌کند: دو سیستم یک‌بعدی وقتی «هم‌ارز کیفی» دانسته می‌شوند که تعداد نقطه‌های تعادلشان برابر باشد و نوع نقطه‌های تعادل با حفظ ترتیب روی محور یکی باشد؛ در غیر این صورت هم‌ارز نیستند. برای نمونه، سیستم‌های x′=x و x′=x−a فقط با یک انتقال (جابه‌جایی محور به اندازهٔ a) به هم تبدیل می‌شوند، پس از نظر کیفی یک رفتار دارند و تنها مکان نقطهٔ تعادل عوض شده است. همین ایده در مثال تقارنی x′=½(x²−۱) با تعادل‌های ‎−۱ (دافع) و ۱ (جاذب) نیز دیده می‌شود.')

    H2('۴-۵ سیستم دوبعدی خودگردان و خم‌های جواب')
    P('اکنون به صفحه می‌رویم؛ یعنی وضعیت با دو مؤلفهٔ x₁ و x₂ توصیف می‌شود. سیستم دوبعدی خودگردان به‌صورت یک بردار دوتایی از توابع نوشته می‌شود:')
    F(r"\dot{x}=X(x),\qquad x=(x_1,x_2)\in\mathbb{R}^{2},\qquad \dot{x}_1=X_1(x_1,x_2),\quad \dot{x}_2=X_2(x_1,x_2)", '(۴-۷)')
    P('اگر جواب را (x₁(t),x₂(t)) بنویسیم، منحنی (f(t),g(t)) در صفحه همان مسیر حرکت است. نقطهٔ تقاطعی یا تعادل صفحه نقطه‌ای است که هر دو سرعت صفرند، و خم‌های جواب با حذف پارامتر زمان از تقسیم دو معادله به دست می‌آیند:')
    F(r"\frac{dx_2}{dx_1}=\frac{X_2(x_1,x_2)}{X_1(x_1,x_2)}", '(۴-۸)')
    NUM(1, 'نقطه‌های تعادل را بیابید: حل همزمان X₁(x,y)=۰ و X₂(x,y)=۰.')
    NUM(2, 'هم‌شیب‌ها را رسم کنید: منحنی‌های X₁=۰ و X₂=۰ صفحه را به ناحیه‌هایی تقسیم می‌کنند که درون هر یک، علامت هر مؤلفه ثابت است.')
    NUM(3, 'در هر ناحیه جهت حرکت را مشخص کنید: علامت (X₁,X₂) ربع جهت سرعت را معلوم می‌کند؛ پیکان‌ها را در نقاط شبکه‌ای همان ناحیه بکشید (میدان جهت).')
    NUM(4, 'مدارها را بدون قطع‌کردن رسم کنید: از هر نقطه یک مدار می‌گذرد و با هم‌شیب‌ها مماس یا متقاطع است. خط‌های جداکننده (separatrices) مدارهای مرزی میان نواحی متفاوت‌اند.')
    Ex('نوسانگر: x₁′ = x₂ و x₂′ = −x₁',
        'در جزوه، این سیستم به‌عنوان نخستین مثال دوبعدی آمده است. خم جواب از dx₂/dx₁=−x₁/x₂ به دست می‌آید و پس از انتگرال‌گیری x₁²+x₂²=C² می‌شود؛ پس مدارها دایره‌هایی‌اند و مبدأ یک مرکز است. جواب عمومی x₁(t)=Ncos t+Msin t و x₂(t)=−Nsin t+Mcos t نشان می‌دهد حرکت تناوبی با دورهٔ ۲π است. همین سیستم در فصل پنجم با ماتریس چرخشی برمی‌گردد.')

    H2('۴-۶ انواع نقاط ثابت در صفحه و تعریف‌های پایداری')
    Def('انواع نقاط ثابت در صفحه',
        'گره: مدارها مماس‌وار وارد و خارج می‌شوند. نقطهٔ زین‌اسبی: مدارها در برخی جهت‌ها نزدیک و در جهت‌های دیگر دور می‌شوند. کانون یا مارپیچ: مدارها حول نقطه می‌چرخند و هم‌زمان نزدیک یا دور می‌شوند. مرکز: مدارهای بسته حول نقطه می‌چرخند و فاصله ثابت می‌ماند. نقطهٔ حدی: مدار نزدیک شونده به یک مدار بسته.')
    Def('پایداری لیاپانوف، مجانبی و جاذب‌بودن',
        'نقطهٔ ثابت x* پایدار (به معنای لیاپانوف) است اگر هر جوابی که در فاصلهٔ کافی نزدیک آغاز شود، برای همهٔ زمان‌های آینده در نزدیکی x* بماند. پایدار مجانبی است اگر جواب‌های نزدیک در زمان بی‌نهایت به x* میل کنند. جاذب است اگر جواب‌های یک همسایگی به x* میل کنند، هرچند شاید نقطه ناپایدار باشد (مانند نقطهٔ نیمه‌پایدار).')
    Note('پایداری با پایداری مجانبی یکی نیست: مرکزِ نوسانگر هماهنگ پایدار است اما جاذب نیست، زیرا مدار نزدیک، دور آن می‌چرخد و هرگز به آن میل نمی‌کند. همچنین نقطهٔ نیمه‌پایدارِ x′=x² در مبدأ ناپایدار است، هرچند جواب‌های سمت چپ به آن نزدیک می‌شوند؛ چون جواب‌های سمت راست فرار می‌کنند.')

    H2('۴-۷ رسم تصویر فاز در صفحه با محاسبه و هم‌شیب‌ها')
    P('تصویر فاز، نقاشی همهٔ مدارها در صفحه است. هم‌شیب‌ها (nullclines) همان خط‌های صفرِ مؤلفه‌های میدان‌اند و صفحه را به ناحیه‌هایی با جهت یکسان تقسیم می‌کنند. در مدل شکار و شکارچی جزوه-مانند زیر:')
    F(r"\dot{x}=x(1-y),\qquad \dot{y}=y(x-1)", '(۴-۹)')
    Fig_('nullclines.png', 'شکل ۴-۳: رسم تصویر فاز با هم‌شیب‌ها در مدل شکار و شکارچی. خط قرمز هم‌شیب افقی y=۱ و خط آبی هم‌شیب عمودی x=۱ است؛ چهار ناحیهٔ حاصل، جهت میدان را تعیین می‌کنند و مدارهای بسته دور تعادل (۱, 8.5) می‌چرخند.', 12)
    Ex('خواندن شکل ۴-۳',
        'در ناحیهٔ بالای خط قرمز (y>۱) جمعیت شکار در حال کاهش است، چون x′(۱−y)<۰؛ در ناحیهٔ راست خط آبی (x>۱) شکارچی در حال رشد است، چون y′(x−۱)>۰. با دنبال‌کردن جهت میدان در چهار ناحیه، مدارهای بسته و چرخهٔ تناوبی شکار و شکارچی به دست می‌آید؛ یعنی بدون حل هیچ معادله‌ای، رفتار تناوبی بلندمدت مدل آشکار شده است. توجه: هم‌شیب جای مؤلفهٔ صفر سرعت است، ولی خط جداکننده مدار مرزی میان دو رفتار متفاوت است.')

    H2('۴-۸ شار و وضعیت')
    P('نگاشت شار همهٔ جواب‌ها را یکجا بیان می‌کند: نقطهٔ آغاز x₀ پس از زمان t کجا قرار می‌گیرد؟')
    Def('نگاشت شار (وضعیت)',
        'نگاشت φ_t(x₀)=x(t) که در آن x(t) جوابی است با مقدار آغازین x(۰)=x₀، نگاشت شار یا وضعیت نامیده می‌شود. در سیستم خودگردان، φ_t برای هر t یک نگاشت از فضای فاز به خودِ آن است و همهٔ جواب‌ها را با یک خانوادهٔ نگاشت توصیف می‌کند.')
    F(r"\varphi_t(x_0)=x(t),\qquad \varphi_0=\mathrm{id},\qquad \varphi_{t+s}=\varphi_t\circ\varphi_s", '(۴-۱۰)')
    Thm('خاصیت نیم‌گروهی شار',
        'برای سیستم خودگردان، شار خاصیت نیم‌گروهی دارد: φ_(t+s)(x₀)=φ_t(φ_s(x₀)). یعنی طی‌کردن زمان s و سپس t همان طی‌کردن یکجای s+t است. این خاصیت، بیان دقیقِ انتقال زمانی بخش ۴-۲ در زبان نگاشت‌هاست.')
    Ex('شار نوسانگر، یک دوران است',
        'برای نوسانگر x₁′=x₂ و x₂′=−x₁ داریم:')
    F(r"\varphi_t(x_1,x_2)=(x_1\cos t+x_2\sin t,\ -x_1\sin t+x_2\cos t)")
    P('یعنی شار، دوران حول مبدأ به اندازهٔ t است؛ هر نقطه روی دایرهٔ شعاع ثابت می‌ماند و با سرعت زاویه‌ای یک می‌چرخد. فرض پنهان همهٔ این بحث یکتایی جواب است: اگر تابع ناپیوستگی داشته باشد ممکن است از یک نقطه چند جواب بگذرد و شار یک‌ارزشی نباشد؛ ازاین‌رو در سراسر کتاب پیوستگی و لیپ‌شیتس‌بودن f فرض می‌شود.')
    H3('تمرین‌های فصل چهارم')
    P('تمرین ۴-۱: برای x′=x(۱−x)² خط فاز را رسم و نوع تعادل‌های ۰ و ۱ را تعیین کنید؛ همین کار برای x′=−x(x−۲)(x+۱). تمرین ۴-۲: خم‌های جواب x₁′=x₂ و x₂′=−۴x₁ را بدون زمان بیابید و توضیح دهید چرا مدارها بیضی‌اند نه دایره؛ جواب عمومی را نیز بنویسید.')
    P('خلاصهٔ فصل چهارم: (۱) سیستم روی فضای باز D با قانون x′=f(x) یا x′=f(x,t) توصیف می‌شود. (۲) خودگردان‌بودن یعنی انتقال زمانی جواب‌ها و ناتقاطع‌بودن مدارها. (۳) روش دوگامی جزوه: فضای باز، سپس تعادل‌ها از f(x)=۰. (۴) در یک بعد، جدول علامت نوع تعادل را معلوم می‌کند. (۵) در صفحه، هم‌شیب‌ها و خم جواب ابزار رسم تصویر فاز است. (۶) شار φ_t همهٔ جواب‌ها را یکجا بیان می‌کند.')

    # ============================================================ فصل پنجم
    H_chapter('فصل پنجم: سیستم‌های خطی')
    P('در فصل پنجم، تصویر فاز سیستم خطی دوبعدی فقط به ردّ و دترمینان ماتریس بستگی دارد و همهٔ حالت‌ها فهرست‌پذیرند؛ جزوهٔ درس همین فصل را با مثال‌های عددی مفصل پوشش می‌دهد.')

    H2('۵-۱ سیستم خطی متعارف و مقدار ویژهٔ یک ماتریس')
    P('سیستم خطی دوبعدی با یک ماتریس ثابت ۲×۲ توصیف می‌شود:')
    M(r"\dot{x}=Ax,\qquad A=", [['a', 'b'], ['c', 'd']])
    P('ماتریس A هر بردار وضعیت x را به بردار سرعت Ax می‌برد. پرسش محوری این است: آیا بردار ناصفری هست که ماتریس فقط جهت آن را نگه دارد و فقط اندازه‌اش را بکشد؟ پاسخ، تعریف مقدار ویژه است:')
    Jazve('تعریف مقدار ویژه و بردار ویژه (فصل ۵ جزوه)',
        'عدد حقیقی (یا مختلط) λ مقدار ویژهٔ ماتریس A است و بردار ناصفر u بردار ویژهٔ متناظر است، هرگاه Au=λu. در جزوه این‌طور ترسیم شده است: بردار u تحت اثر A در همان راستا می‌ماند و بازوی AO با ضریب λ کشیده می‌شود؛ پس λ ضریب کشش در راستای u است.')
    F(r"Au=\lambda u,\qquad u\neq 0\qquad\Longrightarrow\qquad (A-\lambda I)u=0", '(۵-۱)')
    P('دستگاه (A−λI)u=۰ برای u ناصفر فقط وقتی جواب نابدیهی دارد که دترمینان ضرایب صفر باشد؛ این شرط، چندجمله‌ای مشخصه را می‌سازد:')
    F(r"\lambda^{2}-(a+d)\lambda+(ad-bc)=0,\qquad \tau=a+d=\mathrm{tr}(A),\quad \Delta=ad-bc=\det(A)", '(۵-۲)')
    P('پس مقدارهای ویژه ریشه‌های چندجمله‌ای مشخصه‌اند و علامت ممیّز τ²−۴Δ سرنوشت آن‌ها را تعیین می‌کند: مثبت یعنی هر دو حقیقی و متمایز، صفر یعنی برابر، منفی یعنی یک زوج مختلط مزدوج α±iβ. ردّ τ جمع مقدارهای ویژه و Δ حاصل‌ضرب آن‌ها است و نقشهٔ دسته‌بندی بخش ۵-۴ را می‌سازند. (در جزوه یک‌بار (ab−bc) آمده؛ شکل درست (ad−bc)=det(A) است.)')

    H2('۵-۲ مثال جزوه: یک ماتریس قطری‌پذیر')
    Ex('ماتریس A = [[۱,−۱],[۰,۲]]',
        'سیستم را در نظر بگیرید:',
        ('M', r"A=", [['1', '-1'], ['0', '2']]),
        'چندجمله‌ای مشخصه از det(A−λI)=۰ به دست می‌آید:',
        ('F', r"\lambda^{2}-3\lambda+2=(\lambda-1)(\lambda-2)=0\ \Rightarrow\ \lambda_1=1,\ \lambda_2=2"),
        'مقدارهای ویژه متمایزند، پس دو بردار ویژهٔ مستقل داریم. برای λ₁=۱: دستگاه (A−1I)u=۰ می‌دهد u₂=۰ و می‌توان u₁=(۱,۰) گرفت. برای λ₂=۲: از (A−2I)u=۰ داریم u₁=−u₂ و بردار ویژه u₂=(۱,−۱) به دست می‌آید. ماتریس انتقال و فرم قطری J چنین‌اند:',
        ('M', r"P=", [['1', '1'], ['0', '-1']]),
        'و فرم قطری J=diag(1,2) است؛ یعنی با تغییر مختصات دو مؤلفه جدا می‌شوند. با نماد جزوه J=P⁻¹AP، در مختصات جدید y=P⁻¹x سیستم به y′=Jy تبدیل می‌شود. چون هر دو مقدار ویژه مثبت‌اند، مبدأ گره ناپایدار (چشمه) است و در راستای بردارهای ویژه خطوط راست‌اند.')
    P('همین مثال را برای نمای ماتریسی نیز می‌توان بست؛ حاصلش e^(At)=P·diag(eᵗ,e²ᵗ)·P⁻¹ است که در ادامهٔ فصل (بخش ۵-۶) به‌صورت ماتریسی نوشته می‌شود. درس این مثال ساده آن است که قطری‌سازی، سیستم دوبعدی یکپارچه را به دو سیستم یک‌بعدی مستقل تبدیل می‌کند و هر مؤلفه با توان e^(λt) رشد یا میرایی دارد.')

    H2('۵-۳ مثال جزوه: مقادیر ویژهٔ مختلط و مارپیچ ناپایدار')
    Ex('ماتریس B = [[۲,۱],[−۲,۴]]',
        'جزوه برای حالت مقادیر ویژهٔ مختلط ماتریس B را معرفی می‌کند:',
        ('M', r"B=", [['2', '1'], ['-2', '4']]),
        'ردّ و دترمینان: τ=۶ و Δ=۲·۴−(۱)(−۲)=۱۰. چندجمله‌ای مشخصه λ²−۶λ+۱۰=۰ است و ممیّز ۳۶−۴۰=−۴ منفی می‌شود؛ پس:',
        ('F', r"\lambda=\frac{6\pm\sqrt{-4}}{2}=3\pm i"),
        'چون قسمت حقیقی مثبت است، مبدأ کانون ناپایدار است و مدارها مارپیچ‌وار از مبدأ دور می‌شوند (شکل ۵-۱).')
    Fig_('spiral_B.png', 'شکل ۵-۱: مثال جزوه با مقادیر ویژهٔ ۳±i — مدارها مارپیچ‌وار از مبدأ دور می‌شوند (کانون ناپایدار).', 7.5)

    H2('۵-۴ دسته‌بندی سیستم‌های خطی ساده در صفحه')
    P('سیستم x′=Ax در صفحه را ساده می‌گوییم هرگاه det(A)≠۰، یعنی مبدأ تنها نقطهٔ ثابت باشد. آنگاه نوع مبدأ فقط به مقادیر ویژه — و در عمل فقط به ردّ τ و دترمینان Δ — بستگی دارد:')
    Jazve('پنج حالت مقادیر ویژه در جزوه',
        'جزوه حالت‌ها را چنین فهرست می‌کند: (۱) دو مقدار ویژهٔ حقیقی متمایز، (۲) دو مقدار ویژهٔ حقیقی برابر، (۳) یک جفت مختلط مزدوج، (۴) یک مقدار ویژهٔ صفر، (۵) دو مقدار ویژهٔ صفر. حالت‌های (۴) و (۵) سیستم غیرساده‌اند و در بخش ۵-۵ بررسی می‌شوند.')
    DataTable(
        ['مقادیر ویژه', '(τ , Δ)', 'نوع نقطهٔ ثابت', 'پایداری مبدأ'],
        [
            ['λ₁,λ₂ > ۰ حقیقی متمایز', 'Δ>۰ ، τ>۰ ، τ²>۴Δ', 'گره ناپایدار', 'ناپایدار'],
            ['λ₁,λ₂ < ۰ حقیقی متمایز', 'Δ>۰ ، τ<۰ ، τ²>۴Δ', 'گره پایدار', 'پایدار مجانبی'],
            ['λ₁λ₂ < ۰', 'Δ<۰', 'زین‌اسبی', 'ناپایدار'],
            ['α±iβ ، α>۰', 'τ²<۴Δ ، τ>۰', 'مارپیچ ناپایدار (کانون)', 'ناپایدار'],
            ['α±iβ ، α<۰', 'τ²<۴Δ ، τ<۰', 'مارپیچ پایدار (کانون)', 'پایدار مجانبی'],
            ['±iβ', 'τ=۰ ، Δ>۰', 'مرکز', 'پایدار'],
        ],
        [4.6, 4.8, 4.4, 3.2], aligns=['center', 'center', 'right', 'center'])
    P('شش تصویر فاز متعارف (گره، زین، مارپیچ و مرکز) در کتاب کنار هم رسم شده‌اند. الگوی خواندن نمودار: علامت Δ گره یا زین را جدا می‌کند، برای Δ>۰ مقدار τ جهت پایداری را تعیین می‌نماید، روی سهمی τ²=۴Δ مقدارهای ویژه برابرند و روی محور τ=۰ مرکز حاصل می‌شود.')
    Thm('دسته‌بندی کتاب (بخش ۵-۳-۲)',
        'برای سیستم سادهٔ دوبعدی: اگر Δ<۰ مبدأ زین‌اسبی است؛ اگر Δ>۰ و τ²>۴Δ مبدأ گره است (پایدار اگر τ<۰ و ناپایدار اگر τ>۰)؛ اگر Δ>۰ و τ²<۴Δ مبدأ مارپیچ است (پایدار مجانبی اگر τ<۰ و ناپایدار اگر τ>۰)؛ و اگر τ=۰ و Δ>۰ مبدأ مرکز است. مرز τ²=۴Δ حالت مقدار ویژهٔ برابر (تکراری) است که در بخش ۵-۵ بررسی می‌شود.')

    H2('۵-۵ سیستم‌های متعارف ساده و غیرساده')
    P('اگر det(A)=۰ باشد، سیستم غیرساده است: چندجمله‌ای مشخصه یک ریشهٔ صفر دارد و یا بی‌نهایت نقطهٔ ثابت (یک خط تعادل) وجود دارد، یا هیچ نقطهٔ ثابتی نیست. در این حالت تصویر فاز به‌ازای هر مقدار ویژهٔ ناصفر دیگر تعیین می‌شود:')
    Jazve('ساده در برابر غیرساده',
        'در جزوه: det(A)≠۰ یعنی سیستم ساده و مبدأ تنها نقطهٔ تعادل است؛ det(A)=۰ یعنی سیستم غیرساده. برای نمونه اگر A=[[۰,۰],[۰,−۱]] باشد هر نقطهٔ محور x₁ تعادل است و مدارها روی خطوط عمودی به محور x₁ میل می‌کنند.')
    Ex('یک سیستم غیرساده: A = [[۱,۱],[۱,۱]]',
        'اینجا τ=۲ و Δ=۲−۲=۰، پس مقدارهای ویژه ۲ و ۰ هستند. خط x₁+x₂=۰ تماماً از نقطه‌های تعادل است چون A روی جهت (۱,−۱) صفر می‌شود، و مدارها خط‌های موازی با جهت (۱,۱) هستند که به خط تعادل نزدیک یا از آن دور می‌شوند. این رفتار در هیچ‌یک از چهار نوع سیستم ساده وجود ندارد و دقیقاً مرز چهار حالت را نشان می‌دهد.')
    Ex('گره ناتعارف کتاب: مقدار ویژهٔ تکراری ژوردن',
        'کتاب برای حالت λ₁=λ₂=−۲ و ماتریس غیرقطری‌پذیر سیستم x₁′=−۲x₁ و x₂′=−۲x₁−۲x₂ را رسم می‌کند. جواب‌ها x₁=C₁e^(−۲ᵗ) و x₂=(C₂−C₁t)e^(−۲ᵗ) هستند؛ همهٔ مدارها مماس بر محور x₁ به مبدأ میل می‌کنند. به این گره، گره ناتعارف (improper node) می‌گویند و با گره ستاره‌ای ماتریس قطری −۲I که در آن همهٔ مدارها خط راست‌اند، فرق دارد. درس مهم: مقدار ویژهٔ تکراری به‌تنهایی کافی نیست؛ قطری‌پذیری هم در تصویر فاز دیده می‌شود.')

    H2('۵-۶ عملگر وضعیت و نمای ماتریسی')
    P('برای سیستم خطی، شار را می‌توان صریح نوشت. نگاشت φ_t(x)=e^(At)x را عملگر وضعیت می‌نامند؛ چون وضعیت آغازین x را پس از زمان t می‌دهد. نمای ماتریسی e^(At) با همان سری نمایی اسکالر تعریف می‌شود که در جزوه به‌صورت تابع نمایی روی ماتریس‌های n×n معرفی شده است:')
    F(r"\varphi_t(x)=e^{At}x,\qquad e^{A}=\sum_{k=0}^{\infty}\frac{A^{k}}{k!}=I+A+\frac{A^{2}}{2!}+\frac{A^{3}}{3!}+\cdots", '(۵-۳)')
    P('خواص پایه‌ای که در جزوه آمده‌اند عبارت‌اند از: e⁰=I و مشتق در لحظهٔ صفر برابری (d/dt)e^(At)|_(t=۰)=A، و خاصیت گروهی e^(A(s+t))=e^(As)e^(At). اما یک هشدار مهم نیز هست که جزوه با علامت ≠ زیر آن خط کشیده است: در حالت کلی e^(A+B)≠e^Ae^B. برابری فقط وقتی تضمین می‌شود که دو ماتریس جابه‌جا شوند، یعنی AB=BA:')
    F(r"e^{A+B}\neq e^{A}e^{B},\qquad AB=BA\ \Longrightarrow\ e^{A+B}=e^{A}e^{B}", '(۵-۴)')
    Thm('نمای ماتریس قطری',
        'اگر J=diag(λ₁,λ₂) قطری باشد، چون توان‌های J نیز قطری‌اند، سری نمایی مؤلفه‌به‌مؤلفه جمع می‌شود و e^(Jt)=diag(e^(λ₁t),e^(λ₂t)) به دست می‌آید. از این‌رو برای ماتریس قطری‌پذیر A=PJP⁻¹ داریم e^(At)=P·e^(Jt)·P⁻¹ و شار به شکل φ_t(x)=e^(At)x=P·e^(Jt)·P⁻¹x است.')
    P('برای مثال، در جزوه با A=diag(۱,−۲) داریم e^(At)=diag(eᵗ,e^(−۲ᵗ)): مؤلفهٔ اول رشد و مؤلفهٔ دوم میرایی دارد و تصویر فاز یک زین‌اسبی است. همین مشاهده مبنای فرمول کلی قطری‌سازی در بخش بعد است.')

    H2('۵-۷ محاسبهٔ نمای ماتریسی با قطری‌سازی: مثال کامل جزوه')
    P('تمرین نهایی جزوه ماتریس زیر است. روش چهارگامهٔ استاندارد را روی آن اجرا می‌کنیم: مقدار ویژه، بردار ویژه، قطری‌سازی، و در پایان نمای ماتریسی.')
    Ex('ماتریس A = [[۲,−۷],[۳,−۸]]',
        'چندجمله‌ای مشخصه:',
        ('F', r"\det(A-\lambda I)=\lambda^{2}+6\lambda+5=0\ \Rightarrow\ \lambda_1=-5,\ \lambda_2=-1"),
        'برای λ₁=−۵ دستگاه (A+5I)u=۰ می‌دهد u=(۱,۱) و برای λ₂=−۱ دستگاه (A+I)u=۰ می‌دهد u₂=(۳/۷)u₁، یعنی u=(۱,۳/۷). پس ماتریس انتقال و وارونش چنین‌اند:',
        ('M', r"P=", [['1', '1'], ['1', '3/7']]),
        ('M', r"P^{-1}=", [['-3/4', '7/4'], ['7/4', '-7/4']]),
        'و فرم قطری J=diag(−۵,−۱) است. با فرمول بخش ۵-۶:',
        ('F', r"e^{At}=P\,\mathrm{diag}(e^{-5t},e^{-t})\,P^{-1}"),
        'و پس از ضرب صریح ماتریس‌ها:',
        ('M', r"e^{At}=", [['(7e^{-t}-3e^{-5t})/4', '7(e^{-5t}-e^{-t})/4'], ['3(e^{-t}-e^{-5t})/4', '(7e^{-5t}-3e^{-t})/4']]),
        'کنترل: در t=۰ برابر I و مشتق در صفر برابر A=[[۲,−۷],[۳,−۸]] است. چون هر دو مقدار ویژه منفی‌اند، مبدأ گره پایدار مجانبی است و مدارها در راستای بردار ویژهٔ کندتر (λ=−۱) به مبدأ مماس می‌شوند.')
    Jazve('هشدار محاسباتی جزوه',
        'در جزوه برای همین تمرین تأکید شده است که e^(A+B)≠e^Ae^B مگر آنکه AB=BA؛ و چندجمله‌ای مشخصهٔ درست λ²−(a+d)λ+(ad−bc)=۰ است و در توان‌های متوالی باید مراقب علامت‌ها بود.')

    H2('۵-۸ بلوک ژوردن، برش و فرم‌های متعارف e^(Jt)')
    P('اگر مقدار ویژهٔ تکراری λ₀ بردار ویژهٔ مستقل کافی نداشته باشد، ماتریس قطری‌پذیر نیست و فرم متعارف آن بلوک ژوردن است. نمای بلوک ژوردن جملهٔ t·e^(λ₀t) دارد که سرچشمهٔ رفتارهای برشی و مماس‌وار فصل قبل است:')
    Jazve('بلوک ژوردن در جزوه',
        'جزوه حالت J=[[λ₀,۱],[۰,λ₀]] را با توان‌های متوالی حل می‌کند: هر توان Jᵏ روی قطر اصلی λ₀ᵏ و بالای قطر kλ₀^(k−۱) دارد؛ با جایگذاری در سری نمایی، e^(Jt)=e^(λ₀t)[[۱,t],[۰,۱]] به دست می‌آید. همین جملهٔ t است که رشد چندجمله‌ای موقت ایجاد می‌کند، هرچند e^(λ₀t) در بلندمدت غلبه دارد.')
    P('فرم بلوک ژوردن و نمای متناظر آن:')
    M(r"J=", [['\\lambda_0', '1'], ['0', '\\lambda_0']], r"\Longrightarrow\ e^{Jt}=")
    M(r"e^{Jt}=e^{\lambda_0 t}", [['1', 't'], ['0', '1']])
    Ex('برش (shear) در جزوه',
        'حالت خاص λ₀=۰ همان ماتریس برش N=[[۰,۱],[۰,۰]] است و e^(Nt)=[[۱,t],[۰,۱]]؛ شار یک مربع را به متوازی‌الاضلاع تبدیل می‌کند: نقطهٔ (x₁,x₂) پس از زمان t به (x₁+tx₂,x₂) می‌رود. این مثال ساده نشان می‌دهد که چرا در مقدار ویژهٔ تکراری، رفتار می‌تواند چندجمله‌ای در زمان باشد نه فقط نمایی.')
    P('چهار فرم متعارف ساده و نمای متناظرشان در جدول زیر خلاصه می‌شود؛ با قطری‌سازی یا تبدیل ژوردن، نمای هر ماتریس قطری‌پذیر از همین جدول‌ها ساخته می‌شود:')
    DataTable(
        ['فرم متعارف J', 'e^(Jt)', 'نام حالت'],
        [
            ['diag(λ₁,λ₂) ، λ₁≠λ₂', 'diag(e^(λ₁t), e^(λ₂t))', 'گره / زین (مقادیر ویژهٔ متمایز)'],
            ['[[λ₀,۱],[۰,λ₀]]', 'e^(λ₀t) [[۱,t],[۰,۱]]', 'بلوک ژوردن (مقدار ویژهٔ تکراری)'],
            ['[[α,−β],[β,α]]', 'e^(αt) [[cosβt,−sinβt],[sinβt,cosβt]]', 'چرخش + کشش (مقادیر ویژهٔ مختلط)'],
            ['[[۰,۱],[۰,۰]]', '[[۱,t],[۰,۱]]', 'برش خالص'],
        ],
        [5.2, 6.8, 5.0], aligns=['center', 'center', 'right'])
    P('برای B در بخش ۵-۳، α=۳ و β=۱ است؛ شار ترکیبی از بزرگ‌شدن e^(۳t) و چرخش با سرعت ۱ است، دقیقاً همان مارپیچ رو به بیرون شکل ۵-۱.')

    H2('۵-۹ تبدیل معادلهٔ مرتبهٔ n به سیستم مرتبهٔ اول')
    P('هر معادلهٔ دیفرانسیل مرتبهٔ n را می‌توان با معرفی متغیرهای حالت به یک سیستم مرتبهٔ اول تبدیل کرد؛ نقطهٔ شروع همهٔ نظریهٔ فصل‌های قبل. ایده این است که مشتق‌های متوالی خودشان متغیر حالت شوند:')
    Jazve('صورت سیستم در جزوه',
        'جزوه تبدیل را چنین می‌نویسد: متغیرهای حالت x₁=x، x₂=x′، …، xₙ=x^(n−۱)؛ آنگاه x₁′=x₂، …، x_(n−1)′=xₙ و آخرین معادله از خودِ معادله به دست می‌آید؛ پس معادلهٔ مرتبهٔ n به دستگاه مرتبهٔ اول تبدیل می‌شود.')
    Ex('مثال جزوه: x″−x′+۲x=۳',
        'با x₁=x و x₂=x′ داریم سیستم x₁′=x₂ و x₂′=−۲x₁+x₂+۳. ماتریس سیستم A=[[۰,۱],[−۲,۱]] و بردار ثابت (۰,۳) است؛ نقطهٔ ثابت با حل −۲x₁+x₂+۳=۰ و x₂=۰ به دست می‌آید: (۳/۲,۰). چون معادله ناهمگن است، جواب عمومی برابر جواب خصوصی ثابت به‌علاوهٔ جواب همگن خواهد بود.')
    H3('تمرین‌های فصل پنجم')
    P('تمرین ۵-۱: برای A=[[۱,−۱],[۰,۲]] بخش ۵-۲، e^(At) را صریح حساب کنید و در t=۰ و مشتقش در صفر کنترل نمایید. تمرین ۵-۲: نوع مبدأ را برای A=[[۰,−۱],[۱,۰]] و A=[[۰,۱],[−۴,۰]] تعیین کنید و فرق دورهٔ تناوب دو مرکز را توضیح دهید.')
    P('خلاصهٔ فصل پنجم: (۱) مقدار ویژه ریشهٔ det(A−λI)=۰ و بردار ویژه جهت ناوردای A است. (۲) ردّ و دترمینان، نوع سیستم ساده را کامل تعیین می‌کنند (جدول ۳). (۳) det(A)=۰ یعنی غیرساده و خط تعادل یا نبود تعادل. (۴) عملگر وضعیت φ_t(x)=e^(At)x است و e^(A+B)=e^Ae^B فقط با AB=BA برقرار است. (۵) با قطری‌سازی e^(At)=P·e^(Jt)·P⁻¹ و با بلوک ژوردن جملهٔ t·e^(λ₀t) ظاهر می‌شود. (۶) هر معادلهٔ مرتبهٔ n با متغیرهای حالت به سیستم مرتبهٔ اول تبدیل می‌گردد.')

    # ============================================================ فصل ششم
    H_chapter('فصل ششم: سیستم‌های غیرخطی در صفحه')
    P('فصل ششم ابزارهای رفتار کلی سیستم‌های غیرخطی را می‌آورد؛ وقتی خطی‌سازی کافی نیست، توابع لیاپانوف، انتگرال‌های اولیه، همیلتونی‌ها، دورهای حدی و نگاشت پوانکاره ابزار اصلی‌اند.')

    H2('۶-۱ رفتار موضعی و خطی‌سازی در یک نقطهٔ ثابت')
    P('در نزدیکی یک نقطهٔ ثابت x*، سیستم غیرخطی x′=f(x) را می‌توان با بخش خطی آن تقریب زد. اگر J=Df(x*) ماتریس ژاکوبی در x* باشد، دستگاه خطی‌شده u′=Ju است و نوع مبدأ از روی مقادیر ویژهٔ J خوانده می‌شود:')
    M(r"J=Df(x^*)=\left[\frac{\partial f_i}{\partial x_j}\right]_{x^*}= ", [['\\frac{\\partial f_1}{\\partial x_1}', '\\frac{\\partial f_1}{\\partial x_2}'], ['\\frac{\\partial f_2}{\\partial x_1}', '\\frac{\\partial f_2}{\\partial x_2}']])
    Thm('قضیهٔ هرتمن–گروبمن (بیان ساده)',
        'اگر هیچ‌یک از مقدارهای ویژهٔ J روی محور موهومی نباشد (نقطهٔ ثابت هذلولوی)، آنگاه سیستم غیرخطی در یک همسایگی x* از نظر کیفی با دستگاه خطی‌شده y′=Jy هم‌ارز است: نوع نقطهٔ ثابت (گره، زین، مارپیچ) برای هر دو یکی است. اگر مقداری ویژه روی محور موهومی باشد (حالت مرکز خطی)، خطی‌سازی به‌تنهایی کافی نیست و ابزارهای لیاپانوف و انتگرال اولیه لازم می‌شوند.')
    Ex('مثال کامل: x′=y و y′=x−x³',
        'نقطه‌های ثابت (۰,۰) و (±۱,۰) هستند. در مبدأ J=[[۰,۱],[۱,۰]] و مقادیر ویژه ±۱ است: زین‌اسبی. در (±۱,۰) داریم J=[[۰,۱],[−۲,۰]] و مقادیر ویژه ±i√۲: مرکز خطی. اما این سیستم یک انتگرال اولیه دارد:')
    F(r"H(x,y)=\frac{y^{2}}{2}-\frac{x^{2}}{2}+\frac{x^{4}}{4}")
    P('پس مدارها روی ترازهای H می‌نشینند و نقاط (±۱,۰) مرکز واقعی‌اند؛ مدارهای درون تراز H=۰ بسته و مدارهای بیرون آن باز و رو به بی‌نهایت‌اند. خطی‌سازی نوع موضعی را داد، ولی رفتار کلی دور از مبدأ را انتگرال اولیه معلوم کرد (شکل ۶-۱).')
    Fig_('double_well.png', 'شکل ۶-۱: خطی‌سازی و رفتار موضعی سیستم x′=y و y′=x−x³. مبدأ زین‌اسبی و نقاط (±۱, 8) مرکزند؛ مدارهای سبز مسیرهای نمونه‌اند.', 11)
    P('خطی‌سازی فقط رفتار موضعی را معلوم می‌کند؛ سرنوشت مدارهای دور (بی‌نهایت، دور حدی یا چرخه) ابزارهای بخش‌های بعد را می‌طلبد.')

    H2('۶-۲ بررسی پایداری با توابع لیاپانوف')
    P('پایداری نقطهٔ ثابت غیرهذلولوی با خطی‌سازی تعیین نمی‌شود؛ روش عملی کتاب یافتن تابع لیاپانوف است: تابعی که در نقطهٔ ثابت کمینه باشد و در امتداد هر مدار کاهش یابد، پس مدارها نمی‌توانند دور شوند.')
    Def('تابع لیاپانوف',
        'تابع دوبار مشتق‌پذیر V(x) با V(x*)=۰ و V(x*)>۰ برای x≠x* در همسایگی نقطهٔ ثابت را تابع لیاپانوف می‌گوییم اگر مشتق آن در امتداد مدارها، یعنی V̇=∇V·f، همواره نامثبت باشد. اگر V̇ در همهٔ نقاط غیر از x* منفی باشد، تابع لیاپانوف سخت (strict) نامیده می‌شود.')
    F(r"\dot{V}=\nabla V(x)\cdot f(x),\qquad V>0\ (x\neq x^*),\qquad \dot{V}\leq 0", '(۶-۲)')
    Thm('قضیهٔ لیاپانوف',
        'اگر تابع لیاپانوف با V̇≤۰ وجود داشته باشد، نقطهٔ ثابت پایدار است. اگر افزون‌بر آن V̇<۰ برای همهٔ x≠x* باشد (منفیِ معین)، نقطهٔ ثابت پایدار مجانبی است؛ یعنی جواب‌های نزدیک نه‌تنها نزدیک می‌مانند بلکه در زمان بی‌نهایت به نقطهٔ ثابت میل می‌کنند.')
    Thm('اصل تغییرناپذیری لاسال',
        'اگر V≤۰ باشد، هر جواب کراندار به بزرگ‌ترین مجموعهٔ تغییرناپذیری درون {V̇=۰} میل می‌کند. پس اگر روی {V̇=۰} تنها مدار ماندگار نقطهٔ ثابت باشد، پایداری مجانبی نتیجه می‌شود؛ حتی وقتی V̇ اکیداً منفی نیست.')
    Ex('مثال کتاب: x₁′=−x₁³ و x₂′=−x₂³',
        'با V=x₁²+x₂² داریم V̇=−۲x₁⁴−۲x₂⁴<۰ برای هر (x₁,x₂)≠۰؛ پس مبدأ پایدار مجانبی است. نکتهٔ مهم: خطی‌سازی اینجا ماتریس صفر می‌دهد و هیچ اطلاعاتی نمی‌دهد، ولی لیاپانوف مسئله را کامل حل می‌کند.')
    Ex('نوسانگر میرا با اصل لاسال: x′=y و y′=−x−y',
        'با V=½(x²+y²) داریم V̇=−y²≤۰. روی مجموعهٔ y=۰ تنها مدار ماندگار مبدأ است (چون y′=−x روی آن)، پس به اصل لاسال مبدأ پایدار مجانبی است؛ هرچند V̇ روی محور x صفر می‌شود و قضیهٔ سخت مستقیم اعمال نمی‌شود.')

    H2('۶-۳ نقاط معمولی و انتگرال‌های اولیه')
    P('نقطه‌ای که در آن میدان برداری صفر نیست نقطهٔ معمولی است و در آنجا قضیهٔ تابع ضمنی یک منحنی جواب یکتا می‌دهد. انتگرال اولیه ابزاری است که همهٔ مدارها را بدون حل، روی یک منحنی نگه می‌دارد:')
    Def('انتگرال اولیه',
        'تابعی مانند H(x) که در امتداد هر مدار ثابت می‌ماند (∇H·f=۰) انتگرال اولیهٔ سیستم نامیده می‌شود. آنگاه هر مدار درون یک منحنی تراز H=const قرار دارد و شکل مدارها از روی منحنی‌های تراز خوانده می‌شود.')
    F(r"\nabla H(x)\cdot f(x)=0,\qquad H(x(t))\equiv\mathrm{const}", '(۶-۳)')
    Ex('انتگرال اولیهٔ نوسانگر',
        'برای x₁′=x₂ و x₂′=−x₁ تابع H=½(x₁²+x₂²) انتگرال اولیه است (مشتقش در امتداد مدار x₁x₂−x₂x₁=۰)؛ پس مدارها دایره‌های H=const هستند، بی‌آنکه معادله حل شود.')

    H2('۶-۴ سیستم‌های همیلتونی')
    P('سیستم همیلتونی حالت خاصی است که در آن میدان برداری از یک تابع انرژی H ساخته می‌شود و مدارها دقیقاً منحنی‌های تراز آن‌اند؛ پس هیچ دور حدی و هیچ مارپیچی وجود ندارد:')
    Thm('پایستاری انرژی در سیستم همیلتونی',
        'در سیستم همیلتونی x′=∂H/∂y و y′=−∂H/∂x، تابع H در امتداد هر مدار ثابت می‌ماند. نتیجه‌ها: مدارها روی منحنی‌های تراز H هستند؛ دور حدی وجود ندارد (مدارهای مجاور در ترازهای دیگرند)؛ تعادل در کمینه/بیشینهٔ موضعی H مرکز پایدار و در نقطهٔ زینی آن زین‌اسبی است.')
    F(r"\dot{x}=\frac{\partial H}{\partial y},\qquad \dot{y}=-\frac{\partial H}{\partial x},\qquad \dot{H}=0", '(۶-۴)')
    Ex('آونگ ساده',
        'برای آونگ θ″+sinθ=۰ با y=θ′ داریم H=½y²+(۱−cosθ) و سیستم همیلتونی است. مبدأ مرکز پایدار (نوسان‌های کوچک) و نقاط (±π,۰) زین‌اسبی‌اند؛ تراز انرژی جداکننده میان نوسان و چرخش کامل است (شکل ۶-۲).')
    Fig_('pendulum.png', 'شکل ۶-۲: سیستم همیلتونی آونگ. منحنی‌های نقطه‌چین، ترازهای H‌اند و همان مدارها هستند؛ تعادل پایدار در مرکز و زین‌اسبی‌ها در دو کناره قرار دارند.', 8.5)

    H2('۶-۵ نقاط حدی و دورهای حدی')
    P('مدار بسته‌ای که خود یک مدار است و هیچ مدار دیگری با آن برخورد ندارد، دور حدی نامیده می‌شود. دور حدی پایدار است اگر مدارهای نزدیک به آن میل کنند و ناپایدار اگر از آن دور شوند:')
    Def('دور حدی (limit cycle)',
        'مدار بستهٔ γ یک دور حدی است اگر در هر همسایگی γ مدار بستهٔ دیگری نباشد. پایدار است اگر جواب‌های یک همسایگی در زمان بی‌نهایت به γ میل کنند؛ نیمه‌پایدار است اگر از یک سو جاذب و از سوی دیگر دافع باشد.')
    Fig_('limit_cycle.png', 'شکل ۶-۳: دور حدی پایدار در r=۱ برای سیستم قطبی r′=r(۱−r²) و θ′=۱. مدارهای داخل رو به بیرون و مدارهای بیرون رو به درون، به دایرهٔ قرمز میل می‌کنند.', 8)
    Ex('سیستم قطبی با دور حدی صریح',
        'در قطبی r′=r(۱−r²) و θ′=۱، دایرهٔ r=۱ جواب تناوبی با دورهٔ ۲π است. برای r<۱ داریم r′>۰ و برای r>۱ داریم r′<۰؛ پس دور حدی واحد پایدار است و با u=r⁻² هر مدار نمایی به r=۱ نزدیک می‌شود (u−۱=(u₀−۱)e^(−۲ᵗ)).')

    H2('۶-۶ نگاشت پوانکاره')
    P('مطالعهٔ دور حدی در صفحه دوبعدی است، ولی با یک مقطع عرضی می‌توان آن را به یک نگاشت یک‌بعدی تبدیل کرد. نیم‌خط یا منحنی‌ای که یک‌بار از مدار عبور کند مقطع پوانکاره است:')
    Def('نگاشت پوانکاره',
        'مقطع Σ یک منحنی (یا نیم‌خط) است که مدار در نقطه‌ای از آن به‌صورت عرضی قطع می‌شود. نگاشت پوانکاره P:Σ→Σ نقطهٔ آغاز را به نقطهٔ بازگشت بعدی روی همان مقطع می‌برد. نقطهٔ ثابت P دقیقاً متناظر با یک مدار بسته است و پایداری دور حدی با پایداری نقطهٔ ثابت P تعیین می‌شود.')
    Ex('نگاشت پوانکارهٔ سیستم قطبی بخش قبل',
        'مقطع را نیم‌محور مثبت بگیرید (θ=۰). زمان بازگشت T=۲π است و با u=r⁻² داریم:')
    F(r"r_{n+1}=\left[1+\left(r_n^{-2}-1\right)e^{-4\pi}\right]^{-1/2}")
    P('نقطهٔ ثابت این نگاشت r=۱ است و چون ضریب e^(−۴π) بسیار کوچک است، تکرارها سریع به ۱ میل می‌کنند؛ یعنی دور حدی پایدار است. همین محاسبهٔ یک‌بعدی، جای تحلیل دوبعدیِ سخت را برای پایداری دور حدی می‌گیرد.')

    H2('۶-۷ نظریهٔ پوانکاره–بندیکسون و معیار بن‌دیخسون')
    Thm('قضیهٔ پوانکاره–بندیکسون',
        'ناحیه‌ای فشرده و کراندار در صفحه در نظر بگیرید که مدارها روی مرز آن وارد ناحیه می‌شوند و از آن خارج نمی‌شوند (ناحیهٔ به‌دام‌انداز) و درون آن هیچ نقطهٔ ثابتی وجود ندارد. آنگاه دست‌کم یک مدار بسته (دور حدی) در آن ناحیه وجود دارد. این قضیه ابزار اثبات وجود نوسان‌های خودپایدار (ضربان قلب، نوسان شیمیایی، ون در پل) بدون حل صریح است.')
    Ex('کاربرد کیفی: نوسان در سیستم ون در پل',
        'برای معادلهٔ x″−μ(۱−x²)x′+x=۰ ، در صفحهٔ فاز یک حلقهٔ به‌دام‌انداز بیرونی می‌توان یافت که مدارها از بیرون واردش می‌شوند و از آن خارج نمی‌گردند، و حلقهٔ کوچکی دور مبدأ یافت که مدارها از آن رو به بیرون می‌گریزند؛ پس در حلقهٔ میان دو منحنی هیچ تعادلی نیست و قضیه وجود یک دور حدی را تضمین می‌کند.')
    Def('معیار بن‌دیخسون (عدم وجود دور حدی)',
        'اگر در یک ناحیهٔ ساده‌همبند در صفحه، واگرایی میدان div f=∂f₁/∂x+∂f₂/∂y در همهٔ نقاط هم‌علامت و ناصفر باشد، سیستم در آن ناحیه هیچ مدار بسته‌ای ندارد. دلیلش قضیهٔ گرین است: انتگرال واگرایی روی درون یک مدار بسته باید صفر باشد.')
    F(r"\nabla\cdot f=\frac{\partial f_1}{\partial x}+\frac{\partial f_2}{\partial y}", '(۶-۵)')
    Ex('کاربرد معیار',
        'برای سیستم x′=−y−x(x²+y²) و y′=x−y(x²+y²) داریم div f=−۴(x²+y²) که به‌جز در مبدأ همه‌جا منفی است. هر دور حدی باید مبدأ را دربر گیرد و انتگرال واگرایی روی درون آن منفیِ ناصفر می‌شود؛ پس این سیستم هیچ دور حدی ندارد، هرچند خطی‌سازی مبدأ رفتار مارپیچی نشان می‌دهد. در عمل هر دو قضیه جفت می‌شوند: پوانکاره–بندیکسون وجود را ثابت می‌کند و بن‌دیخسون نبود را.')
    H3('تمرین‌های فصل ششم')
    P('تمرین ۶-۱: برای x′=x−y−x(x²+y²) و y′=x+y−y(x²+y²) دور حدی r=۱ را با روش قطبی بخش ۶-۵ بیابید و پایداری‌اش را با نگاشت پوانکاره بررسی کنید. تمرین ۶-۲: با V=x²+y² پایداری مبدأ را برای x′=−x+y² و y′=−y بررسی و با خطی‌سازی مقایسه نمایید.')
    P('خلاصهٔ فصل ششم: (۱) خطی‌سازی با ژاکوبی، رفتار موضعی نقاط ثابت هذلولوی را معلوم می‌کند (هرتمن–گروبمن). (۲) در نقاط غیرهذلولوی، توابع لیاپانوف و اصل لاسال پایداری را ثابت می‌کنند. (۳) انتگرال اولیه و سیستم همیلتونی یعنی حرکت روی سطوح تراز و نبود دور حدی. (۴) دور حدی مدار بستهٔ منزویِ جاذب است و نگاشت پوانکاره مطالعه‌اش را یک‌بعدی می‌کند. (۵) پوانکاره–بندیکسون وجود و بن‌دیخسون عدمِ دور حدی را تضمین می‌کنند.')

    # ================================================ نتیجه‌گیری و نقشهٔ راه
    H_chapter('نتیجه‌گیری: نقشهٔ راه تحلیل یک سیستم')
    P('پیام واحد سه فصل: برای فهم رفتار سیستم لازم نیست جواب صریح را بدانیم؛ هندسهٔ فضای فاز، نوع نقطه‌های ثابت و سرنوشت مدارهای دور کافی است. فصل چهارم زبان هندسی (فضای فاز، مدار، شار)، فصل پنجم الفبای سیستم خطی (مقادیر ویژه ← نوع نقطهٔ ثابت) و فصل ششم ابزار رفتار کلی غیرخطی (لیاپانوف، دور حدی، پوانکاره) را ساختند.')
    TableTitle('جدول ۵: نقشهٔ راه پنج‌مرحله‌ای تحلیل یک سیستم دوبعدی')
    DataTable(
        ['مرحله', 'کار', 'ابزار'],
        [
            ['۱', 'مشخص‌کردن فضای باز و قانون حرکت', 'ناحیهٔ D و تابع f(x) (گام جزوه)'],
            ['۲', 'یافتن همهٔ نقطه‌های ثابت و تعادل', 'حل f₁(x,y)=۰ و f₂(x,y)=۰'],
            ['۳', 'تعیین نوع موضعی هر نقطهٔ ثابت', 'ماتریس ژاکوبی J و مقادیر ویژه؛ جدول (τ,Δ)'],
            ['۴', 'حالت‌های مرزی (مقدار ویژه روی محور موهومی)', 'تابع لیاپانوف، انتگرال اولیه، جدول علامت'],
            ['۵', 'رفتار کلی و بلندمدت مدارها', 'هم‌شیب‌ها، شار، دور حدی، پوانکاره–بندیکسون'],
        ],
        [1.6, 7.2, 8.2], aligns=['center', 'right', 'right'])
    Ex('مثال جامع با نقشهٔ راه: x′=y و y′=x−x³',
        'مرحلهٔ ۱: فضای باز کل صفحه و قانون حرکت معلوم است. مرحلهٔ ۲: نقطه‌های ثابت (۰,۰) و (±۱,۰). مرحلهٔ ۳: ژاکوبی در مبدأ مقادیر ویژهٔ ±۱ دارد (زین)، و در (±۱,۰) مقادیر ویژهٔ ±i√۲ (مرکز خطی). مرحلهٔ ۴ با انتگرال اولیهٔ H=½y²−½x²+¼x⁴: مدارها روی ترازهای H می‌نشینند، پس (±۱,۰) مرکز واقعی‌اند. مرحلهٔ ۵: تراز H=۰ جداکننده است؛ درونش مدارها بسته و بیرونش باز و رو به بی‌نهایت‌اند؛ کل رفتار بدون حل صریح معادله به دست آمد.')

    # ================================================================ ضمیمه
    H_chapter('ضمیمه: جدول‌ها و فرمول‌های پرکاربرد')
    H2('الف) جدول خلاصهٔ دسته‌بندی خطی')
    DataTable(
        ['مقادیر ویژه', '(τ, Δ)', 'نوع', 'پایداری'],
        [
            ['λ₁,λ₂>۰', 'Δ>۰ ، τ>۰ ، τ²>۴Δ', 'گره ناپایدار', 'ناپایدار'],
            ['λ₁,λ₂<۰', 'Δ>۰ ، τ<۰ ، τ²>۴Δ', 'گره پایدار', 'مجانبی'],
            ['λ₁λ₂<۰', 'Δ<۰', 'زین‌اسبی', 'ناپایدار'],
            ['α±iβ ، α>۰', 'τ²<۴Δ ، τ>۰', 'مارپیچ ناپایدار', 'ناپایدار'],
            ['α±iβ ، α<۰', 'τ²<۴Δ ، τ<۰', 'مارپیچ پایدار', 'مجانبی'],
            ['±iβ', 'τ=۰ ، Δ>۰', 'مرکز', 'پایدار'],
        ],
        [4.2, 4.6, 4.2, 4.0], aligns=['center', 'center', 'right', 'center'])
    H2('ج) مثال‌های جزوه در یک نگاه')
    DataTable(
        ['موضوع جزوه', 'مثال', 'نتیجهٔ کلیدی'],
        [
            ['رشد نمایی', "x' = x , x(۰)=N", 'x(t)=Neᵗ ؛ مبدأ دافع'],
            ['میرایی', "x' = −x , x(۰)=N", 'x(t)=Ne⁻ᵗ<N ؛ مبدأ جاذب'],
            ['انفجار محدود', "x' = x²", 'x(t)=N/(۱−tN) ؛ انفجار در t=۱/N'],
            ['لجستیک جمعیت', "x' = x(۱−x)", '۰ دافع، ۱ جاذب (ظرفیت حمل)'],
            ['سه تعادل', "x' = x(۱−x)(۲−x)", '۰ دافع، ۱ جاذب، ۲ دافع'],
            ['نوسانگر دوبعدی', "x₁'=x₂ , x₂'=−x₁", 'مدارهای دایره‌ای؛ مرکز'],
            ['قطری‌پذیر', 'A=[[۱,−۱],[۰,۲]]', 'λ=۱,۲ ؛ گره ناپایدار، J قطری'],
            ['مختلط', 'B=[[۲,۱],[−۲,۴]]', 'λ=۳±i ؛ مارپیچ ناپایدار'],
            ['نمای ماتریسی', 'A=[[۲,−۷],[۳,−۸]]', 'λ=−۱,−۵ ؛ e^(At) در بخش ۵-۷'],
            ['ژوردن و برش', '[[۰,۱],[۰,۰]]', 'e^(Nt)=[[۱,t],[۰,۱]] ؛ برش'],
        ],
        [3.8, 5.2, 8.0], aligns=['right', 'center', 'right'])
    P('همهٔ مثال‌های جدول بالا در متن با حل کامل آمده‌اند و باکس‌های بنفش «از جزوهٔ درس» محل دقیق هر مثال در جزوه را مشخص می‌کنند.')

    _heading0('منابع و مراجع')
    B('کتاب «نظریهٔ معادلات دیفرانسیل و سیستم‌های دینامیکی» — دکتر حسین خیری، وحید دامن‌افشان و مهسا مقدم. فصل چهارم: سیستم‌های دینامیکی؛ فصل پنجم: سیستم‌های خطی؛ فصل ششم: سیستم‌های غیرخطی در صفحه.')
    B('جزوهٔ دست‌نویس درس مبانی سیستم‌های دینامیکی (۱۸ صفحه، اسکن‌شده) — مبنای باکس‌های بنفش «از جزوهٔ درس» و مثال‌های عددی فصل پنجم.')
    B('S. Strogatz, Nonlinear Dynamics and Chaos — مرجع تکمیلی استاندارد برای دورهای حدی، نگاشت پوانکاره و مثال‌های کاربردی (مدل شکار و شکارچی، آونگ و ون در پل).')

    # درج فهرست مطالب در محل نگه‌داشته‌شده (پس از پیش‌گفتار)
    entries_snapshot = list(TOC_ENTRIES)
    toc_flow = [Heading('فهرست مطالب', st_h2, 0, CONTENT_W), Spacer(1, 4 * mm),
                toc_table(entries_snapshot, toc_pages)]
    for fl in reversed(toc_flow):
        STORY.insert(toc_insert_at, fl)
    return STORY

# --------------------------------------------------------------- سند و خروجی

class ReportDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if hasattr(flowable, '_toc_text'):
            PAGE_MAP[flowable._toc_text] = self.page
        elif isinstance(flowable, Heading):
            PAGE_MAP[flowable._text] = self.page

def on_page(canvas, doc):
    canvas.saveState()
    if doc.page == 1:
        canvas.setStrokeColor(GOLD); canvas.setLineWidth(1.4)
        canvas.rect(1.15 * cm, 1.15 * cm, PAGE_W - 2.3 * cm, PAGE_H - 2.3 * cm, stroke=1, fill=0)
        canvas.setStrokeColor(PRIMARY); canvas.setLineWidth(0.5)
        canvas.rect(1.38 * cm, 1.38 * cm, PAGE_W - 2.76 * cm, PAGE_H - 2.76 * cm, stroke=1, fill=0)
    else:
        canvas.setStrokeColor(RULE_CLR); canvas.setLineWidth(0.6)
        canvas.line(MARGIN, PAGE_H - 1.55 * cm, PAGE_W - MARGIN, PAGE_H - 1.55 * cm)
        canvas.setFont('Vazir', 8.5); canvas.setFillColor(GREY)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 1.32 * cm,
                               S('مبانی سیستم‌های دینامیکی — نادیا خاندار'))
        canvas.setStrokeColor(RULE_CLR)
        canvas.line(MARGIN, 1.55 * cm, PAGE_W - MARGIN, 1.55 * cm)
        canvas.setFont('Vazir', 9)
        canvas.drawCentredString(PAGE_W / 2, 1.05 * cm, S(fa_num(doc.page)))
    canvas.restoreState()

def build_pdf(output, toc_pages=None):
    PAGE_MAP.clear()
    story = build_story(toc_pages)
    doc = ReportDoc(output, pagesize=A4, leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0,
                    title='بررسی جامع درس مبانی سیستم‌های دینامیکی',
                    author='نادیا خاندار',
                    subject='فصل‌های چهارم، پنجم و ششم کتاب و جزوهٔ درس مبانی سیستم‌های دینامیکی',
                    creator='گزارش پروژهٔ درس مبانی سیستم‌های دینامیکی — دانشگاه شهید مدنی آذربایجان')
    frame = Frame(MARGIN, FRAME_BOT, CONTENT_W, FRAME_TOP - FRAME_BOT,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id='all', frames=[frame], onPage=on_page)])
    doc.build(story)
    return dict(PAGE_MAP)

if __name__ == '__main__':
    make_figures()
    OUT = 'گزارش_سیستم_های_دینامیکی.pdf'
    pm1 = build_pdf(OUT, None)
    print('PASS1 headings mapped:', len(pm1))
    pm2 = build_pdf(OUT, pm1)
    print('PASS2 headings mapped:', len(pm2))
    import pymupdf
    d = pymupdf.open(OUT)
    print('PAGES:', len(d))
    print('BUILD DONE ->', OUT)

