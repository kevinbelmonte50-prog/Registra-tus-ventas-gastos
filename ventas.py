import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font as tkfont
import json, os, csv, shutil
from datetime import datetime, date, timedelta
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import defaultdict

# ─── DATOS ────────────────────────────────────────────────────────────────────
DATA_FILE   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ventas_data.json")
BACKUP_DIR  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")

def cargar_datos():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"ventas":[], "stock":[], "gastos":[], "meta_mensual":0}

def guardar_datos(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

def hacer_backup():
    if not os.path.exists(DATA_FILE): return
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(BACKUP_DIR, f"ventas_backup_{stamp}.json")
    shutil.copy2(DATA_FILE, dst)
    # Conservar solo los últimos 10 backups
    baks = sorted(os.listdir(BACKUP_DIR))
    for old in baks[:-10]:
        try: os.remove(os.path.join(BACKUP_DIR, old))
        except: pass

datos = cargar_datos()
for k in ("meta_mensual","gastos","stock","ventas"):
    if k not in datos: datos[k] = 0 if k == "meta_mensual" else []
hacer_backup()

# ─── PALETA ───────────────────────────────────────────────────────────────────
BG_DEEP   = "#0A0A0F"
BG_MAIN   = "#0F0F18"
BG_PANEL  = "#13131E"
SIDEBAR   = "#0D0D16"
CARD_BG   = "#16162A"
CARD_HL   = "#1C1C32"
CARD_ACT  = "#21213A"
INPUT_BG  = "#1A1A2E"
BORDER    = "#252540"
BORDER_LT = "#2E2E55"
GOLD      = "#F5A623"
GOLD_LT   = "#FFB84D"
GOLD_DIM  = "#8A5D10"
EMERALD   = "#00D4AA"
EMERALD_D = "#009977"
CRIMSON   = "#FF4757"
LAVENDER  = "#A78BFA"
SKY       = "#38BDF8"
TEXT_PRI  = "#F0F0FF"
TEXT_SEC  = "#9090B0"
TEXT_DIM  = "#555575"
WHITE     = "#FFFFFF"

# ═════════════════════════════════════════════════════════════════════════════
class VentasApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("VentasPro")
        self.geometry("1260x780")
        self.minsize(1080, 680)
        self.configure(bg=BG_DEEP)
        self.resizable(True, True)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"1260x780+{(sw-1260)//2}+{(sh-780)//2}")
        self._current_page = None
        self._pages = {}
        self._nav_btns = {}
        self._toast_after = None
        self._setup_fonts()
        self._setup_styles()
        self._build_chrome()
        self._build_all_pages()
        self._nav_to("resumen")

    # ── Fuentes ───────────────────────────────────────────────────────────────
    def _setup_fonts(self):
        self.f_display = tkfont.Font(family="Segoe UI", size=28, weight="bold")
        self.f_h1      = tkfont.Font(family="Segoe UI", size=16, weight="bold")
        self.f_h2      = tkfont.Font(family="Segoe UI", size=13, weight="bold")
        self.f_h3      = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.f_body    = tkfont.Font(family="Segoe UI", size=10)
        self.f_small   = tkfont.Font(family="Segoe UI", size=9)
        self.f_tiny    = tkfont.Font(family="Segoe UI", size=8)
        self.f_num     = tkfont.Font(family="Consolas",  size=11, weight="bold")

    # ── Estilos ttk ──────────────────────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", background=CARD_BG, foreground=TEXT_PRI,
                    fieldbackground=CARD_BG, rowheight=34,
                    font=("Segoe UI", 9), borderwidth=0, relief="flat")
        s.configure("Treeview.Heading", background=CARD_HL, foreground=GOLD,
                    font=("Segoe UI", 9, "bold"), relief="flat", borderwidth=0)
        s.map("Treeview",
              background=[("selected", GOLD_DIM)],
              foreground=[("selected", GOLD_LT)])
        s.configure("Vertical.TScrollbar", background=CARD_HL,
                    troughcolor=CARD_BG, arrowcolor=TEXT_DIM, borderwidth=0, width=8)
        s.configure("TCombobox", fieldbackground=INPUT_BG, background=INPUT_BG,
                    foreground=TEXT_PRI, selectbackground=CARD_ACT,
                    arrowcolor=GOLD, borderwidth=0)
        s.map("TCombobox", fieldbackground=[("readonly", INPUT_BG)],
              foreground=[("readonly", TEXT_PRI)])
        self.option_add("*TCombobox*Listbox.background", CARD_ACT)
        self.option_add("*TCombobox*Listbox.foreground", TEXT_PRI)
        self.option_add("*TCombobox*Listbox.selectBackground", GOLD_DIM)
        self.option_add("*TCombobox*Listbox.selectForeground", WHITE)

    # ── Chrome: sidebar + contenido ──────────────────────────────────────────
    def _build_chrome(self):
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=228)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        lf = tk.Frame(self.sidebar, bg=SIDEBAR, height=96)
        lf.pack(fill="x"); lf.pack_propagate(False)
        cv = tk.Canvas(lf, bg=SIDEBAR, highlightthickness=0, width=228, height=96)
        cv.pack(fill="both")
        cv.create_rectangle(0, 0, 228, 96, fill=SIDEBAR, outline="")
        cv.create_rectangle(0, 88, 228, 96, fill=GOLD_DIM, outline="")
        cv.create_text(24, 34, text="💼", font=("Segoe UI", 24), fill=GOLD, anchor="w")
        cv.create_text(62, 28, text="VentasPro", font=("Segoe UI", 16, "bold"), fill=TEXT_PRI, anchor="w")
        cv.create_text(62, 48, text="Gestión inteligente", font=("Segoe UI", 8), fill=TEXT_DIM, anchor="w")
        cv.create_text(24, 78, text=datetime.now().strftime("%A %d/%m/%Y").capitalize(),
                       font=("Segoe UI", 8), fill=TEXT_DIM, anchor="w")

        tk.Frame(self.sidebar, bg=SIDEBAR, height=8).pack()
        for key, icon, label in [
            ("resumen",   "📊", "Resumen"),
            ("nueva",     "➕", "Nueva Venta"),
            ("historial", "📋", "Historial"),
            ("stock",     "👕", "Stock"),
            ("gastos",    "💸", "Gastos"),
            ("ranking",   "🏆", "Ranking"),
            ("graficos",  "📈", "Gráficos"),
            ("calculadora","🧮","Calculadora"),
        ]:
            self._nav_btn(key, icon, label)

        tk.Frame(self.sidebar, bg=SIDEBAR).pack(fill="both", expand=True)
        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", padx=14)

        # Indicador de backup en el footer
        self.lbl_backup = tk.Label(self.sidebar,
            text=f"💾 Backup: {datetime.now().strftime('%H:%M')}",
            bg=SIDEBAR, fg=TEXT_DIM, font=self.f_tiny)
        self.lbl_backup.pack(pady=(6,2))
        tk.Label(self.sidebar, text="v3.0  •  Todos los datos guardados",
                 bg=SIDEBAR, fg=TEXT_DIM, font=self.f_tiny).pack(pady=(0,8))

        tk.Frame(self, bg=BORDER, width=1).pack(side="left", fill="y")
        self.content = tk.Frame(self, bg=BG_MAIN)
        self.content.pack(side="left", fill="both", expand=True)

        # Toast overlay (notificaciones)
        self.toast_frame = tk.Frame(self, bg=EMERALD, padx=20, pady=10)
        self.toast_lbl   = tk.Label(self.toast_frame, text="", bg=EMERALD,
                                     fg=BG_DEEP, font=self.f_h3)
        self.toast_lbl.pack()

    def _nav_btn(self, key, icon, label):
        f = tk.Frame(self.sidebar, bg=SIDEBAR, cursor="hand2")
        f.pack(fill="x", padx=8, pady=1)
        ind = tk.Frame(f, bg=SIDEBAR, width=3)
        ind.pack(side="left", fill="y")
        inn = tk.Frame(f, bg=SIDEBAR, padx=12, pady=10)
        inn.pack(side="left", fill="x", expand=True)
        li = tk.Label(inn, text=icon, bg=SIDEBAR, fg=TEXT_SEC, font=self.f_body)
        li.pack(side="left", padx=(0,10))
        lt = tk.Label(inn, text=label, bg=SIDEBAR, fg=TEXT_SEC, font=self.f_body)
        lt.pack(side="left")

        def enter(e):
            if self._current_page != key:
                for w in (f, inn, li, lt): w.config(bg=CARD_BG)
                li.config(fg=TEXT_PRI); lt.config(fg=TEXT_PRI)
        def leave(e):
            if self._current_page != key:
                for w in (f, inn, li, lt): w.config(bg=SIDEBAR)
                li.config(fg=TEXT_SEC); lt.config(fg=TEXT_SEC)
        def click(e): self._nav_to(key)
        for w in (f, inn, li, lt, ind):
            w.bind("<Enter>", enter); w.bind("<Leave>", leave); w.bind("<Button-1>", click)
        self._nav_btns[key] = {"frame":f,"inner":inn,"icon":li,"text":lt,"indicator":ind}

    def _nav_to(self, key):
        if self._current_page and self._current_page in self._nav_btns:
            old = self._nav_btns[self._current_page]
            for w in (old["frame"],old["inner"],old["icon"],old["text"]): w.config(bg=SIDEBAR)
            old["icon"].config(fg=TEXT_SEC); old["text"].config(fg=TEXT_SEC)
            old["indicator"].config(bg=SIDEBAR)
        self._current_page = key
        btn = self._nav_btns[key]
        btn["frame"].config(bg=CARD_BG); btn["inner"].config(bg=CARD_BG)
        btn["icon"].config(bg=CARD_BG, fg=GOLD)
        btn["text"].config(bg=CARD_BG, fg=TEXT_PRI)
        btn["indicator"].config(bg=GOLD)
        for page in self._pages.values(): page.pack_forget()
        self._pages[key].pack(fill="both", expand=True)
        # Refrescar ranking y graficos al entrar
        if key == "ranking":   self._refresh_ranking()
        if key == "graficos":  self._draw_charts()

    # ── Toast notification ───────────────────────────────────────────────────
    def toast(self, msg, color=EMERALD):
        if self._toast_after:
            self.after_cancel(self._toast_after)
        self.toast_frame.config(bg=color)
        self.toast_lbl.config(text=msg, bg=color)
        self.toast_frame.place(relx=1.0, rely=0.0, anchor="ne", x=-20, y=20)
        self.toast_frame.lift()
        self._toast_after = self.after(3000, self.toast_frame.place_forget)

    # ── Helpers UI ───────────────────────────────────────────────────────────
    def _page_header(self, parent, title, subtitle=""):
        hdr = tk.Frame(parent, bg=BG_MAIN)
        hdr.pack(fill="x", padx=32, pady=(24,0))
        tk.Label(hdr, text=title, bg=BG_MAIN, fg=TEXT_PRI,
                 font=self.f_h1).pack(side="left", anchor="s")
        tk.Frame(hdr, bg=GOLD, width=3, height=26).pack(side="left", padx=(12,0), anchor="s")
        if subtitle:
            tk.Label(hdr, text=subtitle, bg=BG_MAIN, fg=TEXT_DIM,
                     font=self.f_small).pack(side="left", padx=(10,0), anchor="s")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=32, pady=(10,0))

    def _card(self, parent, **kw):
        outer = tk.Frame(parent, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER_LT)
        outer.pack(**kw)
        inner = tk.Frame(outer, bg=CARD_BG)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        return inner

    def _entry(self, parent, width=20, **kw):
        e = tk.Entry(parent, bg=INPUT_BG, fg=TEXT_PRI, insertbackground=GOLD,
                     relief="flat", font=self.f_body, width=width,
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=GOLD, **kw)
        e.bind("<FocusIn>",  lambda ev: e.config(highlightbackground=GOLD))
        e.bind("<FocusOut>", lambda ev: e.config(highlightbackground=BORDER))
        return e

    def _btn(self, parent, text, command, style="primary", **kw):
        cfgs = {
            "primary": (GOLD,    BG_DEEP,  GOLD_LT,   BG_DEEP),
            "danger":  (CRIMSON, WHITE,    "#CC2233",  WHITE),
            "success": (EMERALD, BG_DEEP,  EMERALD_D,  BG_DEEP),
            "ghost":   (CARD_HL, TEXT_SEC, CARD_ACT,   TEXT_PRI),
            "warn":    (GOLD_DIM,GOLD_LT,  GOLD,       BG_DEEP),
        }
        bg,fg,abg,afg = cfgs.get(style, cfgs["primary"])
        return tk.Button(parent, text=text, command=command,
                         bg=bg, fg=fg, relief="flat", cursor="hand2",
                         activebackground=abg, activeforeground=afg,
                         font=self.f_h3, padx=14, pady=7, **kw)

    def _mktree(self, parent, cols, heights=12, col_widths=None):
        wrap = tk.Frame(parent, bg=BG_PANEL, highlightthickness=1, highlightbackground=BORDER)
        sb   = ttk.Scrollbar(wrap, orient="vertical")
        tree = ttk.Treeview(wrap, columns=cols, show="headings",
                            height=heights, selectmode="browse", yscrollcommand=sb.set)
        sb.config(command=tree.yview)
        for i,col in enumerate(cols):
            w = col_widths[i] if col_widths and i < len(col_widths) else 110
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=w, minwidth=55)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return wrap, tree

    def _stat_card(self, parent, title, icon, color):
        f = tk.Frame(parent, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER_LT)
        f.pack(side="left", fill="both", expand=True, padx=5)
        top = tk.Frame(f, bg=CARD_BG)
        top.pack(fill="x", padx=16, pady=(14,2))
        tk.Label(top, text=title, bg=CARD_BG, fg=TEXT_DIM, font=self.f_small).pack(side="left")
        tk.Label(top, text=icon,  bg=CARD_BG, fg=color,    font=self.f_body ).pack(side="right")
        lv = tk.Label(f, text="$0", bg=CARD_BG, fg=color, font=self.f_display)
        lv.pack(anchor="w", padx=16)
        tk.Frame(f, bg=CARD_BG, height=12).pack(side="bottom")
        tk.Frame(f, bg=color, height=2).pack(fill="x", side="bottom")
        return lv

    def _build_all_pages(self):
        for key in ("resumen","nueva","historial","stock","gastos","ranking","graficos","calculadora"):
            self._pages[key] = tk.Frame(self.content, bg=BG_MAIN)
        self._build_resumen()
        self._build_nueva()
        self._build_historial()
        self._build_stock()
        self._build_gastos()
        self._build_ranking()
        self._build_graficos()
        self._build_calculadora()

    # ══════════════════════════════════════════════════════════════════════════
    # RESUMEN
    # ══════════════════════════════════════════════════════════════════════════
    def _build_resumen(self):
        pg = self._pages["resumen"]
        self._page_header(pg, "Resumen", "Vista general de tu negocio")
        wrap = tk.Frame(pg, bg=BG_MAIN)
        wrap.pack(fill="both", expand=True, padx=32, pady=14)

        # Stat cards
        cr = tk.Frame(wrap, bg=BG_MAIN)
        cr.pack(fill="x", pady=(0,12))
        self.sc = {}
        for title,icon,color,key in [
            ("Ventas totales","🛒",GOLD,    "ventas_n"),
            ("Ingresos",      "💵",EMERALD, "ingresos"),
            ("Ganancia neta", "✨",LAVENDER,"ganancia"),
            ("Gastos del mes","💸",CRIMSON, "gastos"),
        ]:
            self.sc[key] = self._stat_card(cr, title, icon, color)

        # Comparación mes anterior
        comp_c = self._card(wrap, fill="x", pady=(0,10))
        comp_c.config(padx=18, pady=12)
        tk.Label(comp_c, text="📅  Comparación con el mes anterior",
                 bg=CARD_BG, fg=TEXT_PRI, font=self.f_h3).pack(anchor="w", pady=(0,8))
        comp_row = tk.Frame(comp_c, bg=CARD_BG)
        comp_row.pack(fill="x")
        self.comp_labels = {}
        for key, title in [("ventas","Ventas"),("ingresos","Ingresos"),
                            ("ganancia","Ganancia"),("gastos","Gastos")]:
            cf = tk.Frame(comp_row, bg=CARD_HL, padx=14, pady=8)
            cf.pack(side="left", fill="x", expand=True, padx=(0,6))
            tk.Label(cf, text=title, bg=CARD_HL, fg=TEXT_DIM, font=self.f_small).pack(anchor="w")
            lv = tk.Label(cf, text="—", bg=CARD_HL, fg=TEXT_SEC, font=self.f_h3)
            lv.pack(anchor="w")
            self.comp_labels[key] = lv

        # Meta mensual
        mc = self._card(wrap, fill="x", pady=(0,10))
        mc.config(padx=18, pady=12)
        mhdr = tk.Frame(mc, bg=CARD_BG); mhdr.pack(fill="x")
        tk.Label(mhdr, text="🎯  Meta de ganancia mensual",
                 bg=CARD_BG, fg=TEXT_PRI, font=self.f_h3).pack(side="left")
        self.lbl_meta_pct = tk.Label(mhdr, text="0%", bg=CARD_BG, fg=GOLD, font=self.f_h2)
        self.lbl_meta_pct.pack(side="right")
        self.cv_meta = tk.Canvas(mc, bg=CARD_HL, height=10, highlightthickness=0)
        self.cv_meta.pack(fill="x", pady=(8,6))
        mbot = tk.Frame(mc, bg=CARD_BG); mbot.pack(fill="x")
        self.lbl_meta_info = tk.Label(mbot, text="", bg=CARD_BG, fg=TEXT_SEC, font=self.f_small)
        self.lbl_meta_info.pack(side="left")
        minp = tk.Frame(mbot, bg=CARD_BG); minp.pack(side="right")
        tk.Label(minp, text="Meta mensual  $", bg=CARD_BG, fg=TEXT_SEC,
                 font=self.f_small).pack(side="left")
        self.e_meta = self._entry(minp, width=12)
        self.e_meta.pack(side="left", ipady=4, padx=(0,8))
        if datos["meta_mensual"]:
            self.e_meta.insert(0, str(int(datos["meta_mensual"])))
        self._btn(minp, "Guardar", self._guardar_meta, "primary").pack(side="left")

        tk.Label(wrap, text="Últimas ventas del mes", bg=BG_MAIN, fg=TEXT_PRI,
                 font=self.f_h3).pack(anchor="w", pady=(4,6))
        tw, self.tree_res = self._mktree(wrap,
            ("Fecha","Producto","Talle","Venta","Costo","Ganancia"),
            8, [130,160,70,100,100,100])
        tw.pack(fill="both", expand=True)
        self._refresh_resumen()

    def _guardar_meta(self):
        try:
            datos["meta_mensual"] = float(self.e_meta.get().replace(",","."))
            guardar_datos(datos); self._refresh_resumen()
            self.toast("✅ Meta actualizada")
        except ValueError:
            messagebox.showerror("Error","Ingresá un número válido.")

    def _refresh_resumen(self):
        hoy = date.today()
        mes_act = [v for v in datos["ventas"]
                   if self._pf(v["fecha"]).month==hoy.month
                   and self._pf(v["fecha"]).year==hoy.year]
        # Mes anterior
        if hoy.month == 1: mes_ant_m, mes_ant_y = 12, hoy.year-1
        else: mes_ant_m, mes_ant_y = hoy.month-1, hoy.year
        mes_ant = [v for v in datos["ventas"]
                   if self._pf(v["fecha"]).month==mes_ant_m
                   and self._pf(v["fecha"]).year==mes_ant_y]
        gm = [g for g in datos.get("gastos",[])
              if self._pf(g["fecha"]).month==hoy.month
              and self._pf(g["fecha"]).year==hoy.year]
        gm_ant = [g for g in datos.get("gastos",[])
                  if self._pf(g["fecha"]).month==mes_ant_m
                  and self._pf(g["fecha"]).year==mes_ant_y]

        todos = datos["ventas"]
        ing   = sum(v["precio"] for v in todos)
        gan   = sum(v["precio"]-v["costo"] for v in todos)
        gas   = sum(g["monto"] for g in gm)

        self.sc["ventas_n"].config(text=str(len(todos)))
        self.sc["ingresos"].config(text=f"${ing:,.0f}")
        self.sc["ganancia"].config(text=f"${gan:,.0f}", fg=EMERALD if gan>=0 else CRIMSON)
        self.sc["gastos"].config(text=f"${gas:,.0f}")

        # Comparación
        def delta_str(curr, prev, money=True):
            if prev == 0: return "—"
            pct = (curr-prev)/prev*100
            arrow = "▲" if pct>=0 else "▼"
            col = EMERALD if pct>=0 else CRIMSON
            prefix = "$" if money else ""
            return (f"{arrow} {abs(pct):.1f}%", col)

        act_v = len(mes_act); ant_v = len(mes_ant)
        act_i = sum(v["precio"] for v in mes_act); ant_i = sum(v["precio"] for v in mes_ant)
        act_g = sum(v["precio"]-v["costo"] for v in mes_act); ant_g = sum(v["precio"]-v["costo"] for v in mes_ant)
        act_gs = sum(g["monto"] for g in gm); ant_gs = sum(g["monto"] for g in gm_ant)

        for key,(curr,prev) in [("ventas",(act_v,ant_v)),("ingresos",(act_i,ant_i)),
                                  ("ganancia",(act_g,ant_g)),("gastos",(act_gs,ant_gs))]:
            if prev == 0:
                self.comp_labels[key].config(text="Sin datos ant.", fg=TEXT_DIM)
            else:
                pct = (curr-prev)/prev*100
                arrow = "▲" if pct>=0 else "▼"
                color = EMERALD if pct>=0 else CRIMSON
                if key == "gastos": color = CRIMSON if pct>=0 else EMERALD
                self.comp_labels[key].config(
                    text=f"{arrow} {abs(pct):.1f}%  (este mes: {'$' if key!='ventas' else ''}{curr:,.0f})",
                    fg=color)

        # Meta
        gan_mes = sum(v["precio"]-v["costo"] for v in mes_act)
        meta = datos.get("meta_mensual",0)
        pct  = min((gan_mes/meta*100) if meta>0 else 0, 100)
        self.lbl_meta_pct.config(text=f"{pct:.0f}%", fg=EMERALD if pct>=100 else GOLD)
        self.lbl_meta_info.config(text=f"Este mes: ${gan_mes:,.0f}   /   Meta: ${meta:,.0f}")
        self.cv_meta.update_idletasks()
        W = self.cv_meta.winfo_width() or 600
        self.cv_meta.delete("all")
        self.cv_meta.create_rectangle(0,0,W,10,fill=CARD_HL,outline="")
        if pct>0:
            self.cv_meta.create_rectangle(0,0,int(W*pct/100),10,
                                           fill=EMERALD if pct>=100 else GOLD,outline="")
        for r in self.tree_res.get_children(): self.tree_res.delete(r)
        for v in reversed(mes_act[-20:]):
            g = v["precio"]-v["costo"]
            self.tree_res.insert("","end",values=(
                v["fecha"],v["producto"],v["talle"],
                f"${v['precio']:,.0f}",f"${v['costo']:,.0f}",f"${g:,.0f}"
            ), tags=("pos" if g>=0 else "neg",))
        self.tree_res.tag_configure("pos",foreground=EMERALD)
        self.tree_res.tag_configure("neg",foreground=CRIMSON)

    # ══════════════════════════════════════════════════════════════════════════
    # NUEVA VENTA
    # ══════════════════════════════════════════════════════════════════════════
    def _build_nueva(self):
        pg = self._pages["nueva"]
        self._page_header(pg, "Nueva Venta", "Registrá una venta")
        outer = tk.Frame(pg, bg=BG_MAIN)
        outer.pack(fill="both", expand=True)
        card = tk.Frame(outer, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER_LT)
        card.place(relx=0.5, rely=0.52, anchor="center", width=580)
        tk.Frame(card, bg=GOLD, height=3).pack(fill="x")
        inner = tk.Frame(card, bg=CARD_BG, padx=36, pady=26)
        inner.pack(fill="both")
        tk.Label(inner, text="Datos de la venta", bg=CARD_BG, fg=TEXT_PRI,
                 font=self.f_h2).pack(anchor="w", pady=(0,14))
        self.ev = {}
        for lbl, key in [("Producto","producto"),("Talle","talle"),
                          ("Precio de venta ($)","precio"),("Costo proveedor ($)","costo"),
                          ("Notas (opcional)","notas")]:
            tk.Label(inner, text=lbl, bg=CARD_BG, fg=TEXT_SEC,
                     font=self.f_small).pack(anchor="w", pady=(8,3))
            e = self._entry(inner)
            e.pack(fill="x", ipady=9)
            self.ev[key] = e
        for k in ("precio","costo"): self.ev[k].bind("<KeyRelease>", self._preview_gan)
        for k in ("producto","talle"): self.ev[k].bind("<KeyRelease>", self._check_stock_live)
        pf = tk.Frame(inner, bg=INPUT_BG, highlightthickness=1, highlightbackground=BORDER)
        pf.pack(fill="x", pady=(16,0))
        tk.Label(pf, text="Ganancia estimada", bg=INPUT_BG,
                 fg=TEXT_SEC, font=self.f_small).pack(side="left", padx=14, pady=12)
        self.lbl_prev = tk.Label(pf, text="$ 0", bg=INPUT_BG, fg=GOLD, font=self.f_h1)
        self.lbl_prev.pack(side="right", padx=14)
        self.lbl_sw = tk.Label(inner, text="", bg=CARD_BG, font=self.f_small)
        self.lbl_sw.pack(anchor="w", pady=(8,0))
        btn = self._btn(inner, "💾   Guardar Venta", self._guardar_venta, "primary")
        btn.config(pady=12, font=self.f_h2)
        btn.pack(fill="x", pady=(14,0))

    def _preview_gan(self, *_):
        try:
            p = float(self.ev["precio"].get().replace(",",".") or 0)
            c = float(self.ev["costo"].get().replace(",",".") or 0)
            g = p-c
            self.lbl_prev.config(text=f"$ {g:,.0f}", fg=EMERALD if g>=0 else CRIMSON)
        except ValueError:
            self.lbl_prev.config(text="—", fg=TEXT_DIM)

    def _check_stock_live(self, *_):
        prod  = self.ev["producto"].get().strip().lower()
        talle = self.ev["talle"].get().strip().lower()
        for s in datos["stock"]:
            if s["producto"].lower()==prod and s["talle"].lower()==talle:
                c = s["cantidad"]
                if c<=0:   self.lbl_sw.config(text=f"⚠️  Sin stock — {s['producto']} talle {s['talle']}", fg=CRIMSON)
                elif c<=2: self.lbl_sw.config(text=f"⚠️  Solo quedan {c} unidades en stock", fg=GOLD)
                else:      self.lbl_sw.config(text=f"✅  Stock disponible: {c} unidades", fg=EMERALD)
                return
        self.lbl_sw.config(text="")

    def _guardar_venta(self):
        prod  = self.ev["producto"].get().strip()
        talle = self.ev["talle"].get().strip()
        try:
            precio = float(self.ev["precio"].get().replace(",","."))
            costo  = float(self.ev["costo"].get().replace(",","."))
        except ValueError:
            messagebox.showerror("Error","Precio y costo deben ser números."); return
        if not prod or not talle:
            messagebox.showerror("Error","Producto y talle son obligatorios."); return
        stock_msg=""
        for s in datos["stock"]:
            if s["producto"].lower()==prod.lower() and s["talle"].lower()==talle.lower():
                if s["cantidad"]>0:
                    s["cantidad"]-=1
                    stock_msg=f"\nStock → quedan {s['cantidad']} unidades."
                    if s["cantidad"]==0: stock_msg+="\n⚠️ ¡Sin stock!"
                    elif s["cantidad"]<=2: stock_msg+=f"\n⚠️ Stock bajo."
                else: stock_msg="\n⚠️ No había stock registrado."
                break
        datos["ventas"].append({"fecha":datetime.now().strftime("%d/%m/%Y %H:%M"),
                                 "producto":prod,"talle":talle,"precio":precio,
                                 "costo":costo,"notas":self.ev["notas"].get().strip()})
        guardar_datos(datos)
        for e in self.ev.values(): e.delete(0,tk.END)
        self.lbl_prev.config(text="$ 0",fg=GOLD); self.lbl_sw.config(text="")
        self._refresh_resumen(); self._refresh_hist(); self._refresh_stock()
        self.toast(f"✅ Venta guardada — Ganancia: ${precio-costo:,.0f}")
        if stock_msg and ("Sin stock" in stock_msg or "bajo" in stock_msg):
            self.after(3200, lambda: self.toast("⚠️  Revisá el stock", GOLD))

    # ══════════════════════════════════════════════════════════════════════════
    # HISTORIAL  (con doble clic para editar)
    # ══════════════════════════════════════════════════════════════════════════
    def _build_historial(self):
        pg = self._pages["historial"]
        self._page_header(pg, "Historial", "Todas tus ventas  •  doble clic para editar")
        pad = tk.Frame(pg, bg=BG_MAIN)
        pad.pack(fill="both", expand=True, padx=32, pady=14)
        ctrl = tk.Frame(pad, bg=BG_MAIN); ctrl.pack(fill="x", pady=(0,8))
        sf = tk.Frame(ctrl, bg=INPUT_BG, highlightthickness=1, highlightbackground=BORDER)
        sf.pack(side="left")
        tk.Label(sf, text="🔍", bg=INPUT_BG, fg=TEXT_DIM, font=self.f_body).pack(side="left",padx=8)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self._refresh_hist())
        tk.Entry(sf, textvariable=self.search_var, bg=INPUT_BG, fg=TEXT_PRI,
                 insertbackground=GOLD, relief="flat", font=self.f_body, width=20,
                 highlightthickness=0).pack(side="left", ipady=8, padx=(0,8))
        ff = tk.Frame(ctrl, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        ff.pack(side="right")
        for lbl,attr,default in [("Desde","e_desde","01/01/2024"),
                                   ("Hasta","e_hasta",datetime.now().strftime("%d/%m/%Y"))]:
            tk.Label(ff,text=lbl,bg=CARD_BG,fg=TEXT_DIM,font=self.f_small).pack(side="left",padx=(10,3))
            e = tk.Entry(ff,bg=INPUT_BG,fg=TEXT_PRI,insertbackground=GOLD,relief="flat",
                         font=self.f_small,width=10,highlightthickness=1,
                         highlightbackground=BORDER,highlightcolor=GOLD)
            e.pack(side="left",ipady=6,padx=(0,4)); e.insert(0,default)
            setattr(self,attr,e)
        for txt,cmd in [("Filtrar",self._refresh_hist),("Este mes",self._hist_mes),("Todo",self._hist_todo)]:
            self._btn(ff,txt,cmd,"ghost").pack(side="left",padx=4,pady=5,ipadx=2)
        self.lbl_hist_total = tk.Label(pad,text="",bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small)
        self.lbl_hist_total.pack(anchor="w",pady=(0,5))
        tw,self.tree_hist = self._mktree(pad,
            ("Fecha","Producto","Talle","Venta","Costo","Ganancia","Notas"),
            13,[130,155,65,100,100,100,155])
        tw.pack(fill="both",expand=True)
        self.tree_hist.bind("<Double-1>", self._editar_venta_dblclick)
        bot = tk.Frame(pad,bg=BG_MAIN); bot.pack(fill="x",pady=(8,0))
        self._btn(bot,"✏️  Editar",        self._editar_venta_btn, "warn"   ).pack(side="left",padx=(0,6))
        self._btn(bot,"🗑  Eliminar",      self._eliminar_venta,   "danger" ).pack(side="left",padx=(0,6))
        self._btn(bot,"📥  CSV",           self._exportar_csv,     "ghost"  ).pack(side="left",padx=(0,6))
        self._btn(bot,"📊  Excel",         self._exportar_excel,   "ghost"  ).pack(side="left")
        self._refresh_hist()

    def _hist_mes(self):
        hoy=date.today()
        self.e_desde.delete(0,tk.END); self.e_desde.insert(0,f"01/{hoy.month:02d}/{hoy.year}")
        self.e_hasta.delete(0,tk.END); self.e_hasta.insert(0,hoy.strftime("%d/%m/%Y"))
        self._refresh_hist()
    def _hist_todo(self):
        self.e_desde.delete(0,tk.END); self.e_desde.insert(0,"01/01/2000")
        self.e_hasta.delete(0,tk.END); self.e_hasta.insert(0,datetime.now().strftime("%d/%m/%Y"))
        self._refresh_hist()
    def _refresh_hist(self, *_):
        try:
            desde=datetime.strptime(self.e_desde.get().strip(),"%d/%m/%Y").date()
            hasta=datetime.strptime(self.e_hasta.get().strip(),"%d/%m/%Y").date()
        except ValueError: desde,hasta=date(2000,1,1),date.today()
        q=self.search_var.get().lower()
        for r in self.tree_hist.get_children(): self.tree_hist.delete(r)
        ti=tg=n=0
        for idx,v in enumerate(reversed(datos["ventas"])):
            real_idx = len(datos["ventas"])-1-idx
            fd=self._pf(v["fecha"]).date()
            if not (desde<=fd<=hasta): continue
            if q and q not in v["producto"].lower() and q not in v["talle"].lower(): continue
            g=v["precio"]-v["costo"]
            self.tree_hist.insert("","end",iid=str(real_idx),values=(
                v["fecha"],v["producto"],v["talle"],
                f"${v['precio']:,.0f}",f"${v['costo']:,.0f}",
                f"${g:,.0f}",v.get("notas","")),tags=("pos" if g>=0 else "neg",))
            ti+=v["precio"]; tg+=g; n+=1
        self.tree_hist.tag_configure("pos",foreground=EMERALD)
        self.tree_hist.tag_configure("neg",foreground=CRIMSON)
        self.lbl_hist_total.config(
            text=f"{n} ventas   •   Ingresos: ${ti:,.0f}   •   Ganancia: ${tg:,.0f}")

    def _editar_venta_dblclick(self, event):
        sel = self.tree_hist.selection()
        if sel: self._abrir_editor_venta(int(sel[0]))
    def _editar_venta_btn(self):
        sel = self.tree_hist.selection()
        if not sel: messagebox.showinfo("Info","Seleccioná una venta para editar."); return
        self._abrir_editor_venta(int(sel[0]))

    def _abrir_editor_venta(self, idx):
        v = datos["ventas"][idx]
        win = tk.Toplevel(self)
        win.title("✏️ Editar venta")
        win.configure(bg=BG_MAIN)
        win.geometry("460x460")
        win.resizable(False, False)
        win.grab_set()
        sw,sh=win.winfo_screenwidth(),win.winfo_screenheight()
        win.geometry(f"460x460+{(sw-460)//2}+{(sh-460)//2}")

        tk.Frame(win, bg=GOLD, height=3).pack(fill="x")
        inner = tk.Frame(win, bg=BG_MAIN, padx=30, pady=24)
        inner.pack(fill="both", expand=True)
        tk.Label(inner, text="Editar venta", bg=BG_MAIN, fg=TEXT_PRI,
                 font=self.f_h2).pack(anchor="w", pady=(0,14))
        fields = [("Producto","producto"),("Talle","talle"),
                  ("Precio de venta ($)","precio"),("Costo proveedor ($)","costo"),
                  ("Notas","notas")]
        entries = {}
        for lbl,key in fields:
            tk.Label(inner,text=lbl,bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small).pack(anchor="w",pady=(8,3))
            e = self._entry(inner)
            e.pack(fill="x",ipady=8)
            e.insert(0, str(v.get(key,"")))
            entries[key]=e

        def guardar():
            try:
                datos["ventas"][idx].update({
                    "producto": entries["producto"].get().strip(),
                    "talle":    entries["talle"].get().strip(),
                    "precio":   float(entries["precio"].get().replace(",",".")),
                    "costo":    float(entries["costo"].get().replace(",",".")),
                    "notas":    entries["notas"].get().strip(),
                })
                guardar_datos(datos)
                self._refresh_hist(); self._refresh_resumen()
                self.toast("✅ Venta actualizada")
                win.destroy()
            except ValueError:
                messagebox.showerror("Error","Precio y costo deben ser números.",parent=win)

        btn_row = tk.Frame(inner, bg=BG_MAIN)
        btn_row.pack(fill="x", pady=(16,0))
        self._btn(btn_row,"💾  Guardar",guardar,"primary").pack(side="left",padx=(0,8))
        self._btn(btn_row,"Cancelar",win.destroy,"ghost").pack(side="left")

    def _eliminar_venta(self):
        sel=self.tree_hist.selection()
        if not sel: messagebox.showinfo("Info","Seleccioná una venta."); return
        idx = int(sel[0])
        v = datos["ventas"][idx]
        if not messagebox.askyesno("Confirmar",f"¿Eliminar venta?\n{v['producto']} — {v['fecha']}"): return
        datos["ventas"].pop(idx)
        guardar_datos(datos); self._refresh_hist(); self._refresh_resumen()
        self.toast("🗑 Venta eliminada", CRIMSON)

    def _exportar_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("CSV","*.csv")],initialfile=f"ventas_{date.today().strftime('%Y%m%d')}.csv")
        if not path: return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f)
            w.writerow(["Fecha","Producto","Talle","Precio venta","Costo","Ganancia","Notas"])
            for v in datos["ventas"]:
                w.writerow([v["fecha"],v["producto"],v["talle"],v["precio"],v["costo"],
                             v["precio"]-v["costo"],v.get("notas","")])
        self.toast(f"📥 CSV exportado")
    def _exportar_excel(self):
        try:
            import openpyxl
            from openpyxl.styles import Font as XF,PatternFill,Alignment
        except ImportError: messagebox.showerror("Error","Instalá openpyxl:\npip install openpyxl"); return
        path=filedialog.asksaveasfilename(defaultextension=".xlsx",
            filetypes=[("Excel","*.xlsx")],initialfile=f"ventas_{date.today().strftime('%Y%m%d')}.xlsx")
        if not path: return
        wb=openpyxl.Workbook(); ws=wb.active; ws.title="Ventas"
        hdrs=["Fecha","Producto","Talle","Precio venta","Costo","Ganancia","Notas"]
        fill=PatternFill("solid",fgColor="1A1A2E")
        for ci,h in enumerate(hdrs,1):
            cell=ws.cell(1,ci,h); cell.fill=fill
            cell.font=XF(bold=True,color="F5A623")
            cell.alignment=Alignment(horizontal="center")
        for v in datos["ventas"]:
            ws.append([v["fecha"],v["producto"],v["talle"],v["precio"],v["costo"],
                       v["precio"]-v["costo"],v.get("notas","")])
        for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=18
        wb.save(path); self.toast("📊 Excel exportado")

    # ══════════════════════════════════════════════════════════════════════════
    # STOCK
    # ══════════════════════════════════════════════════════════════════════════
    def _build_stock(self):
        pg=self._pages["stock"]
        self._page_header(pg,"Stock","Inventario de productos")
        pad=tk.Frame(pg,bg=BG_MAIN); pad.pack(fill="both",expand=True,padx=32,pady=14)
        fc=self._card(pad,fill="x",pady=(0,12)); fc.config(padx=18,pady=14)
        tk.Label(fc,text="Agregar / actualizar producto",bg=CARD_BG,fg=TEXT_PRI,
                 font=self.f_h3).pack(anchor="w",pady=(0,10))
        row_f=tk.Frame(fc,bg=CARD_BG); row_f.pack(fill="x")
        self.es={}
        for i,lbl in enumerate(["Producto","Talle","Cantidad","Precio costo","Precio venta"]):
            cf=tk.Frame(row_f,bg=CARD_BG)
            cf.pack(side="left",fill="x",expand=True,padx=(0 if i==0 else 8,0))
            tk.Label(cf,text=lbl,bg=CARD_BG,fg=TEXT_DIM,font=self.f_small).pack(anchor="w",pady=(0,4))
            e=self._entry(cf); e.pack(fill="x",ipady=8)
            self.es[lbl.lower().replace(" ","_")]=e
        self._btn(row_f,"➕  Agregar",self._agregar_stock,"primary").pack(side="left",padx=(14,0),anchor="s",pady=1)
        leg=tk.Frame(pad,bg=BG_MAIN); leg.pack(fill="x",pady=(0,5))
        for color,txt in [(GOLD,"Stock bajo (≤2)"),(CRIMSON,"Sin stock"),(EMERALD,"Normal")]:
            tk.Frame(leg,bg=color,width=10,height=10).pack(side="left",padx=(0,4))
            tk.Label(leg,text=txt,bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small).pack(side="left",padx=(0,14))
        tw,self.tree_stock=self._mktree(pad,
            ("Producto","Talle","Cantidad","Precio costo","Precio venta"),12,[200,80,90,130,130])
        tw.pack(fill="both",expand=True)
        self.tree_stock.bind("<Double-1>", self._editar_stock_dblclick)
        bot=tk.Frame(pad,bg=BG_MAIN); bot.pack(fill="x",pady=(8,0))
        self._btn(bot,"✏️  Editar",       self._editar_stock_btn,  "warn"  ).pack(side="left",padx=(0,6))
        self._btn(bot,"🗑  Eliminar",     self._eliminar_stock,    "danger").pack(side="left")
        self._refresh_stock()

    def _agregar_stock(self):
        prod=self.es["producto"].get().strip(); talle=self.es["talle"].get().strip()
        try:
            cant=int(self.es["cantidad"].get())
            pcost=float(self.es["precio_costo"].get().replace(",","."))
            pvta=float(self.es["precio_venta"].get().replace(",","."))
        except ValueError: messagebox.showerror("Error","Cantidad y precios deben ser números."); return
        if not prod or not talle: messagebox.showerror("Error","Producto y talle son obligatorios."); return
        for s in datos["stock"]:
            if s["producto"].lower()==prod.lower() and s["talle"].lower()==talle.lower():
                s.update({"cantidad":cant,"precio_costo":pcost,"precio_venta":pvta})
                guardar_datos(datos); self._refresh_stock()
                for e in self.es.values(): e.delete(0,tk.END)
                self.toast("✅ Stock actualizado"); return
        datos["stock"].append({"producto":prod,"talle":talle,"cantidad":cant,
                                "precio_costo":pcost,"precio_venta":pvta})
        guardar_datos(datos); self._refresh_stock()
        for e in self.es.values(): e.delete(0,tk.END)
        self.toast(f"✅ {prod} talle {talle} agregado al stock")

    def _refresh_stock(self):
        for r in self.tree_stock.get_children(): self.tree_stock.delete(r)
        for idx,s in enumerate(datos["stock"]):
            tag="nostock" if s["cantidad"]==0 else ("low" if s["cantidad"]<=2 else "ok")
            self.tree_stock.insert("","end",iid=str(idx),values=(
                s["producto"],s["talle"],s["cantidad"],
                f"${s['precio_costo']:,.0f}",f"${s['precio_venta']:,.0f}"),tags=(tag,))
        self.tree_stock.tag_configure("ok",      foreground=EMERALD)
        self.tree_stock.tag_configure("low",     foreground=GOLD)
        self.tree_stock.tag_configure("nostock", foreground=CRIMSON)

    def _editar_stock_dblclick(self, event):
        sel = self.tree_stock.selection()
        if sel: self._abrir_editor_stock(int(sel[0]))
    def _editar_stock_btn(self):
        sel = self.tree_stock.selection()
        if not sel: messagebox.showinfo("Info","Seleccioná un producto para editar."); return
        self._abrir_editor_stock(int(sel[0]))

    def _abrir_editor_stock(self, idx):
        s = datos["stock"][idx]
        win = tk.Toplevel(self)
        win.title("✏️ Editar stock")
        win.configure(bg=BG_MAIN)
        win.geometry("400x400")
        win.resizable(False,False)
        win.grab_set()
        sw,sh=win.winfo_screenwidth(),win.winfo_screenheight()
        win.geometry(f"400x400+{(sw-400)//2}+{(sh-400)//2}")
        tk.Frame(win,bg=GOLD,height=3).pack(fill="x")
        inner=tk.Frame(win,bg=BG_MAIN,padx=28,pady=22)
        inner.pack(fill="both",expand=True)
        tk.Label(inner,text="Editar producto en stock",bg=BG_MAIN,fg=TEXT_PRI,
                 font=self.f_h2).pack(anchor="w",pady=(0,12))
        fields=[("Producto","producto"),("Talle","talle"),("Cantidad","cantidad"),
                ("Precio costo ($)","precio_costo"),("Precio venta ($)","precio_venta")]
        entries={}
        for lbl,key in fields:
            tk.Label(inner,text=lbl,bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small).pack(anchor="w",pady=(7,3))
            e=self._entry(inner); e.pack(fill="x",ipady=8)
            e.insert(0,str(s.get(key,"")))
            entries[key]=e
        def guardar():
            try:
                datos["stock"][idx].update({
                    "producto":   entries["producto"].get().strip(),
                    "talle":      entries["talle"].get().strip(),
                    "cantidad":   int(entries["cantidad"].get()),
                    "precio_costo": float(entries["precio_costo"].get().replace(",",".")),
                    "precio_venta": float(entries["precio_venta"].get().replace(",",".")),
                })
                guardar_datos(datos); self._refresh_stock()
                self.toast("✅ Stock actualizado"); win.destroy()
            except ValueError:
                messagebox.showerror("Error","Cantidad y precios deben ser números.",parent=win)
        btn_row=tk.Frame(inner,bg=BG_MAIN); btn_row.pack(fill="x",pady=(14,0))
        self._btn(btn_row,"💾  Guardar",guardar,"primary").pack(side="left",padx=(0,8))
        self._btn(btn_row,"Cancelar",win.destroy,"ghost").pack(side="left")

    def _eliminar_stock(self):
        sel=self.tree_stock.selection()
        if not sel: messagebox.showinfo("Info","Seleccioná un producto."); return
        idx=int(sel[0])
        s=datos["stock"][idx]
        if not messagebox.askyesno("Confirmar",f"¿Eliminar {s['producto']} talle {s['talle']}?"): return
        datos["stock"].pop(idx)
        guardar_datos(datos); self._refresh_stock()
        self.toast("🗑 Producto eliminado del stock", CRIMSON)

    # ══════════════════════════════════════════════════════════════════════════
    # GASTOS  (con edición)
    # ══════════════════════════════════════════════════════════════════════════
    def _build_gastos(self):
        pg=self._pages["gastos"]
        self._page_header(pg,"Gastos","Registrá y analizá tus gastos  •  doble clic para editar")
        pad=tk.Frame(pg,bg=BG_MAIN); pad.pack(fill="both",expand=True,padx=32,pady=14)
        gcards=tk.Frame(pad,bg=BG_MAIN); gcards.pack(fill="x",pady=(0,12))
        self.gc={}
        for title,icon,color,key in [
            ("Total este mes","📅",CRIMSON,"total"),
            ("Comida","🍔",GOLD,"comida"),
            ("Ropa","👗",LAVENDER,"ropa"),
            ("Otros","📦",SKY,"otros")]:
            self.gc[key]=self._stat_card(gcards,title,icon,color)
        fc=self._card(pad,fill="x",pady=(0,12)); fc.config(padx=18,pady=14)
        tk.Label(fc,text="Registrar nuevo gasto",bg=CARD_BG,fg=TEXT_PRI,
                 font=self.f_h3).pack(anchor="w",pady=(0,10))
        row_f=tk.Frame(fc,bg=CARD_BG); row_f.pack(fill="x")
        self.eg={}
        for i,(lbl,key,w) in enumerate([("Descripción","descripcion",22),
                                         ("Monto ($)","monto",12),("Notas","notas_g",16)]):
            cf=tk.Frame(row_f,bg=CARD_BG)
            cf.pack(side="left",fill="x",expand=True,padx=(0 if i==0 else 8,0))
            tk.Label(cf,text=lbl,bg=CARD_BG,fg=TEXT_DIM,font=self.f_small).pack(anchor="w",pady=(0,4))
            e=self._entry(cf,width=w); e.pack(fill="x",ipady=8)
            self.eg[key]=e
        cf2=tk.Frame(row_f,bg=CARD_BG); cf2.pack(side="left",padx=(8,0))
        tk.Label(cf2,text="Categoría",bg=CARD_BG,fg=TEXT_DIM,font=self.f_small).pack(anchor="w",pady=(0,4))
        cat_var=tk.StringVar(value="Comida")
        cb=ttk.Combobox(cf2,textvariable=cat_var,width=14,font=self.f_body,state="normal",
                        values=["Comida","Ropa","Transporte","Servicios",
                                "Entretenimiento","Salud","Educación","Otros"])
        cb.pack(ipady=6); self.eg["categoria"]=cb
        self._btn(row_f,"➕  Agregar",self._guardar_gasto,"primary").pack(side="left",padx=(14,0),anchor="s",pady=1)
        frow=tk.Frame(pad,bg=BG_MAIN); frow.pack(fill="x",pady=(0,6))
        sf=tk.Frame(frow,bg=INPUT_BG,highlightthickness=1,highlightbackground=BORDER)
        sf.pack(side="left")
        tk.Label(sf,text="🔍",bg=INPUT_BG,fg=TEXT_DIM).pack(side="left",padx=8)
        self.gsearch_var=tk.StringVar()
        self.gsearch_var.trace("w",lambda *_: self._refresh_gastos())
        tk.Entry(sf,textvariable=self.gsearch_var,bg=INPUT_BG,fg=TEXT_PRI,
                 insertbackground=GOLD,relief="flat",font=self.f_body,width=18,
                 highlightthickness=0).pack(side="left",ipady=8,padx=(0,8))
        ff=tk.Frame(frow,bg=CARD_BG,highlightthickness=1,highlightbackground=BORDER)
        ff.pack(side="right")
        for lbl,attr,default in [("Desde","eg_desde","01/01/2024"),
                                   ("Hasta","eg_hasta",datetime.now().strftime("%d/%m/%Y"))]:
            tk.Label(ff,text=lbl,bg=CARD_BG,fg=TEXT_DIM,font=self.f_small).pack(side="left",padx=(10,3))
            e=tk.Entry(ff,bg=INPUT_BG,fg=TEXT_PRI,insertbackground=GOLD,
                       relief="flat",font=self.f_small,width=10,
                       highlightthickness=1,highlightbackground=BORDER,highlightcolor=GOLD)
            e.pack(side="left",ipady=6); e.insert(0,default); setattr(self,attr,e)
        for txt,cmd in [("Filtrar",self._refresh_gastos),("Este mes",self._gastos_mes),("Todo",self._gastos_todo)]:
            self._btn(ff,txt,cmd,"ghost").pack(side="left",padx=4,pady=5,ipadx=2)
        self.lbl_gtotal=tk.Label(pad,text="",bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small)
        self.lbl_gtotal.pack(anchor="w",pady=(0,5))
        tw,self.tree_gastos=self._mktree(pad,("Fecha","Descripción","Categoría","Monto","Notas"),
                                          9,[130,220,120,110,200])
        tw.pack(fill="both",expand=True)
        self.tree_gastos.bind("<Double-1>", self._editar_gasto_dblclick)
        bot=tk.Frame(pad,bg=BG_MAIN); bot.pack(fill="x",pady=(8,0))
        self._btn(bot,"✏️  Editar",      self._editar_gasto_btn,   "warn"  ).pack(side="left",padx=(0,6))
        self._btn(bot,"🗑  Eliminar",    self._eliminar_gasto,     "danger").pack(side="left",padx=(0,6))
        self._btn(bot,"📥  CSV",         self._exportar_gastos_csv,"ghost" ).pack(side="left")
        self._refresh_gastos()

    def _guardar_gasto(self):
        desc=self.eg["descripcion"].get().strip()
        cat=self.eg["categoria"].get().strip()
        notas=self.eg["notas_g"].get().strip()
        try: monto=float(self.eg["monto"].get().replace(",","."))
        except ValueError: messagebox.showerror("Error","El monto debe ser un número."); return
        if not desc: messagebox.showerror("Error","La descripción es obligatoria."); return
        datos["gastos"].append({"fecha":datetime.now().strftime("%d/%m/%Y %H:%M"),
                                 "descripcion":desc,"categoria":cat or "Otros",
                                 "monto":monto,"notas":notas})
        guardar_datos(datos)
        self.eg["descripcion"].delete(0,tk.END)
        self.eg["monto"].delete(0,tk.END)
        self.eg["notas_g"].delete(0,tk.END)
        self._refresh_gastos(); self._refresh_resumen()
        self.toast(f"💸 Gasto registrado: ${monto:,.0f}")

    def _gastos_mes(self):
        hoy=date.today()
        self.eg_desde.delete(0,tk.END); self.eg_desde.insert(0,f"01/{hoy.month:02d}/{hoy.year}")
        self.eg_hasta.delete(0,tk.END); self.eg_hasta.insert(0,hoy.strftime("%d/%m/%Y"))
        self._refresh_gastos()
    def _gastos_todo(self):
        self.eg_desde.delete(0,tk.END); self.eg_desde.insert(0,"01/01/2000")
        self.eg_hasta.delete(0,tk.END); self.eg_hasta.insert(0,datetime.now().strftime("%d/%m/%Y"))
        self._refresh_gastos()
    def _refresh_gastos(self, *_):
        try:
            desde=datetime.strptime(self.eg_desde.get().strip(),"%d/%m/%Y").date()
            hasta=datetime.strptime(self.eg_hasta.get().strip(),"%d/%m/%Y").date()
        except ValueError: desde,hasta=date(2000,1,1),date.today()
        q=self.gsearch_var.get().lower()
        for r in self.tree_gastos.get_children(): self.tree_gastos.delete(r)
        total=0
        CAT_C={"Comida":GOLD,"Ropa":LAVENDER,"Transporte":SKY,
               "Servicios":EMERALD,"Entretenimiento":"#FF9F1C",
               "Salud":"#2EC4B6","Educación":"#E71D36","Otros":TEXT_PRI}
        for idx,g in enumerate(reversed(datos.get("gastos",[]))):
            real_idx=len(datos["gastos"])-1-idx
            fd=self._pf(g["fecha"]).date()
            if not (desde<=fd<=hasta): continue
            if q and q not in g["descripcion"].lower() and q not in g["categoria"].lower(): continue
            cat=g.get("categoria","Otros"); tag=cat.lower().replace(" ","_")
            self.tree_gastos.insert("","end",iid=str(real_idx),values=(
                g["fecha"],g["descripcion"],cat,f"${g['monto']:,.0f}",g.get("notas","")),tags=(tag,))
            self.tree_gastos.tag_configure(tag,foreground=CAT_C.get(cat,TEXT_PRI))
            total+=g["monto"]
        self.lbl_gtotal.config(text=f"Total en período: ${total:,.0f}")
        hoy=date.today()
        gm=[g for g in datos.get("gastos",[])
            if self._pf(g["fecha"]).month==hoy.month and self._pf(g["fecha"]).year==hoy.year]
        self.gc["total"].config( text=f"${sum(g['monto'] for g in gm):,.0f}")
        self.gc["comida"].config(text=f"${sum(g['monto'] for g in gm if g['categoria']=='Comida'):,.0f}")
        self.gc["ropa"].config(  text=f"${sum(g['monto'] for g in gm if g['categoria']=='Ropa'):,.0f}")
        self.gc["otros"].config( text=f"${sum(g['monto'] for g in gm if g['categoria'] not in ('Comida','Ropa')):,.0f}")

    def _editar_gasto_dblclick(self, event):
        sel=self.tree_gastos.selection()
        if sel: self._abrir_editor_gasto(int(sel[0]))
    def _editar_gasto_btn(self):
        sel=self.tree_gastos.selection()
        if not sel: messagebox.showinfo("Info","Seleccioná un gasto para editar."); return
        self._abrir_editor_gasto(int(sel[0]))
    def _abrir_editor_gasto(self, idx):
        g=datos["gastos"][idx]
        win=tk.Toplevel(self); win.title("✏️ Editar gasto")
        win.configure(bg=BG_MAIN); win.geometry("420x380")
        win.resizable(False,False); win.grab_set()
        sw,sh=win.winfo_screenwidth(),win.winfo_screenheight()
        win.geometry(f"420x380+{(sw-420)//2}+{(sh-380)//2}")
        tk.Frame(win,bg=GOLD,height=3).pack(fill="x")
        inner=tk.Frame(win,bg=BG_MAIN,padx=28,pady=22); inner.pack(fill="both",expand=True)
        tk.Label(inner,text="Editar gasto",bg=BG_MAIN,fg=TEXT_PRI,font=self.f_h2).pack(anchor="w",pady=(0,12))
        entries={}
        for lbl,key in [("Descripción","descripcion"),("Monto ($)","monto"),("Notas","notas")]:
            tk.Label(inner,text=lbl,bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small).pack(anchor="w",pady=(8,3))
            e=self._entry(inner); e.pack(fill="x",ipady=8); e.insert(0,str(g.get(key,""))); entries[key]=e
        tk.Label(inner,text="Categoría",bg=BG_MAIN,fg=TEXT_SEC,font=self.f_small).pack(anchor="w",pady=(8,3))
        cat_var=tk.StringVar(value=g.get("categoria","Otros"))
        cb=ttk.Combobox(inner,textvariable=cat_var,font=self.f_body,state="normal",
                        values=["Comida","Ropa","Transporte","Servicios",
                                "Entretenimiento","Salud","Educación","Otros"])
        cb.pack(fill="x",ipady=6); entries["categoria"]=cb
        def guardar():
            try:
                datos["gastos"][idx].update({
                    "descripcion": entries["descripcion"].get().strip(),
                    "monto": float(entries["monto"].get().replace(",",".")),
                    "notas": entries["notas"].get().strip(),
                    "categoria": entries["categoria"].get().strip(),
                })
                guardar_datos(datos); self._refresh_gastos(); self._refresh_resumen()
                self.toast("✅ Gasto actualizado"); win.destroy()
            except ValueError:
                messagebox.showerror("Error","El monto debe ser un número.",parent=win)
        btn_row=tk.Frame(inner,bg=BG_MAIN); btn_row.pack(fill="x",pady=(14,0))
        self._btn(btn_row,"💾  Guardar",guardar,"primary").pack(side="left",padx=(0,8))
        self._btn(btn_row,"Cancelar",win.destroy,"ghost").pack(side="left")

    def _eliminar_gasto(self):
        sel=self.tree_gastos.selection()
        if not sel: messagebox.showinfo("Info","Seleccioná un gasto."); return
        idx=int(sel[0]); g=datos["gastos"][idx]
        if not messagebox.askyesno("Confirmar",f"¿Eliminar?\n{g['descripcion']} — {g['fecha']}"): return
        datos["gastos"].pop(idx)
        guardar_datos(datos); self._refresh_gastos(); self._refresh_resumen()
        self.toast("🗑 Gasto eliminado", CRIMSON)
    def _exportar_gastos_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("CSV","*.csv")],initialfile=f"gastos_{date.today().strftime('%Y%m%d')}.csv")
        if not path: return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f)
            w.writerow(["Fecha","Descripción","Categoría","Monto","Notas"])
            for g in datos.get("gastos",[]):
                w.writerow([g["fecha"],g["descripcion"],g["categoria"],g["monto"],g.get("notas","")])
        self.toast("📥 Gastos exportados")

    # ══════════════════════════════════════════════════════════════════════════
    # RANKING
    # ══════════════════════════════════════════════════════════════════════════
    def _build_ranking(self):
        pg=self._pages["ranking"]
        self._page_header(pg,"Ranking","Tus mejores productos y días 🏆")
        pad=tk.Frame(pg,bg=BG_MAIN); pad.pack(fill="both",expand=True,padx=32,pady=14)

        # Período selector
        ctrl=tk.Frame(pad,bg=CARD_BG,highlightthickness=1,highlightbackground=BORDER)
        ctrl.pack(anchor="e",pady=(0,12))
        tk.Label(ctrl,text="Período:",bg=CARD_BG,fg=TEXT_SEC,font=self.f_small).pack(side="left",padx=(12,8),pady=8)
        self.rank_per=tk.StringVar(value="todo")
        for txt,val in [("Este mes","mes"),("3 meses","3m"),("Todo","todo")]:
            tk.Radiobutton(ctrl,text=txt,variable=self.rank_per,value=val,
                           bg=CARD_BG,fg=TEXT_SEC,selectcolor=CARD_ACT,
                           activebackground=CARD_BG,activeforeground=GOLD,
                           font=self.f_small,cursor="hand2",
                           command=self._refresh_ranking).pack(side="left",padx=8,pady=8)

        # Dos columnas
        cols_frame=tk.Frame(pad,bg=BG_MAIN); cols_frame.pack(fill="both",expand=True)
        left=tk.Frame(cols_frame,bg=BG_MAIN); left.pack(side="left",fill="both",expand=True,padx=(0,8))
        right=tk.Frame(cols_frame,bg=BG_MAIN); right.pack(side="left",fill="both",expand=True)

        # Top productos
        tk.Label(left,text="🥇  Productos más vendidos",bg=BG_MAIN,fg=TEXT_PRI,
                 font=self.f_h3).pack(anchor="w",pady=(0,6))
        tw,self.tree_rank_prod=self._mktree(left,
            ("#","Producto","Unidades","Ganancia total","Ganancia c/u"),
            10,[35,160,80,120,110])
        tw.pack(fill="both",expand=True)

        tk.Label(left,text="📅  Mejores días de venta",bg=BG_MAIN,fg=TEXT_PRI,
                 font=self.f_h3).pack(anchor="w",pady=(12,6))
        tw2,self.tree_rank_dias=self._mktree(left,
            ("#","Fecha","Ventas","Ganancia"),5,[35,120,70,110])
        tw2.pack(fill="both",expand=True)

        # Métricas clave
        tk.Label(right,text="📐  Métricas clave",bg=BG_MAIN,fg=TEXT_PRI,
                 font=self.f_h3).pack(anchor="w",pady=(0,8))
        self.metrics_frame=tk.Frame(right,bg=BG_MAIN)
        self.metrics_frame.pack(fill="both",expand=True)

        self._refresh_ranking()

    def _refresh_ranking(self):
        per=self.rank_per.get(); hoy=date.today()
        if per=="mes": desde=hoy.replace(day=1)
        elif per=="3m": desde=hoy-timedelta(days=90)
        else: desde=date(2000,1,1)
        vs=[v for v in datos["ventas"] if self._pf(v["fecha"]).date()>=desde]

        # Top productos
        for r in self.tree_rank_prod.get_children(): self.tree_rank_prod.delete(r)
        prod_stats=defaultdict(lambda:{"n":0,"gan":0.0})
        for v in vs:
            prod_stats[v["producto"]]["n"]+=1
            prod_stats[v["producto"]]["gan"]+=v["precio"]-v["costo"]
        sorted_prods=sorted(prod_stats.items(),key=lambda x:x[1]["n"],reverse=True)
        medals=["🥇","🥈","🥉"]
        for i,(prod,st) in enumerate(sorted_prods[:10]):
            m=medals[i] if i<3 else str(i+1)
            gan_u=st["gan"]/st["n"] if st["n"] else 0
            tag="gold" if i==0 else ("silver" if i==1 else ("bronze" if i==2 else "norm"))
            self.tree_rank_prod.insert("","end",values=(m,prod,st["n"],
                f"${st['gan']:,.0f}",f"${gan_u:,.0f}"),tags=(tag,))
        self.tree_rank_prod.tag_configure("gold",  foreground=GOLD)
        self.tree_rank_prod.tag_configure("silver",foreground="#C0C0C0")
        self.tree_rank_prod.tag_configure("bronze",foreground="#CD7F32")
        self.tree_rank_prod.tag_configure("norm",  foreground=TEXT_PRI)

        # Mejores días
        for r in self.tree_rank_dias.get_children(): self.tree_rank_dias.delete(r)
        day_stats=defaultdict(lambda:{"n":0,"gan":0.0})
        for v in vs:
            d=self._pf(v["fecha"]).strftime("%d/%m/%Y")
            day_stats[d]["n"]+=1; day_stats[d]["gan"]+=v["precio"]-v["costo"]
        sorted_days=sorted(day_stats.items(),key=lambda x:x[1]["gan"],reverse=True)
        for i,(dia,st) in enumerate(sorted_days[:5]):
            m=medals[i] if i<3 else str(i+1)
            self.tree_rank_dias.insert("","end",values=(m,dia,st["n"],f"${st['gan']:,.0f}"),
                                        tags=(("gold" if i==0 else "norm"),))
        self.tree_rank_dias.tag_configure("gold",foreground=GOLD)
        self.tree_rank_dias.tag_configure("norm",foreground=TEXT_PRI)

        # Métricas clave
        for w in self.metrics_frame.winfo_children(): w.destroy()
        n=len(vs)
        total_ing=sum(v["precio"] for v in vs)
        total_gan=sum(v["precio"]-v["costo"] for v in vs)
        total_cost=sum(v["costo"] for v in vs)
        margen=total_gan/total_ing*100 if total_ing>0 else 0
        ticket_prom=total_ing/n if n>0 else 0
        gan_prom=total_gan/n if n>0 else 0
        dias_activos=len(set(self._pf(v["fecha"]).date() for v in vs))
        venta_dia=n/dias_activos if dias_activos>0 else 0

        metrics=[
            ("Total ventas",        f"{n}",               GOLD),
            ("Ingresos totales",    f"${total_ing:,.0f}",  EMERALD),
            ("Ganancia total",      f"${total_gan:,.0f}",  LAVENDER),
            ("Margen promedio",     f"{margen:.1f}%",      EMERALD if margen>=30 else GOLD),
            ("Ticket promedio",     f"${ticket_prom:,.0f}",SKY),
            ("Ganancia x venta",    f"${gan_prom:,.0f}",   LAVENDER),
            ("Días con ventas",     f"{dias_activos}",     TEXT_PRI),
            ("Ventas por día",      f"{venta_dia:.1f}",    TEXT_PRI),
        ]
        for i,(title,val,color) in enumerate(metrics):
            row=i//2; col_n=i%2
            mf=tk.Frame(self.metrics_frame,bg=CARD_BG,
                        highlightthickness=1,highlightbackground=BORDER_LT)
            mf.grid(row=row,column=col_n,padx=(0 if col_n==0 else 6,0),
                    pady=(0 if row==0 else 6,0),sticky="nsew")
            self.metrics_frame.columnconfigure(col_n,weight=1)
            self.metrics_frame.rowconfigure(row,weight=1)
            tk.Label(mf,text=title,bg=CARD_BG,fg=TEXT_DIM,
                     font=self.f_small).pack(anchor="w",padx=14,pady=(10,2))
            tk.Label(mf,text=val,bg=CARD_BG,fg=color,
                     font=self.f_h1).pack(anchor="w",padx=14,pady=(0,10))

    # ══════════════════════════════════════════════════════════════════════════
    # GRÁFICOS
    # ══════════════════════════════════════════════════════════════════════════
    def _build_graficos(self):
        pg=self._pages["graficos"]
        self._page_header(pg,"Gráficos","Análisis visual")
        pad=tk.Frame(pg,bg=BG_MAIN); pad.pack(fill="both",expand=True,padx=32,pady=14)
        ctrl=tk.Frame(pad,bg=CARD_BG,highlightthickness=1,highlightbackground=BORDER)
        ctrl.pack(anchor="e",pady=(0,12))
        tk.Label(ctrl,text="Período:",bg=CARD_BG,fg=TEXT_SEC,font=self.f_small).pack(side="left",padx=(12,8),pady=8)
        self.graf_per=tk.StringVar(value="mes")
        for txt,val in [("Esta semana","semana"),("Este mes","mes"),("Todo","todo")]:
            tk.Radiobutton(ctrl,text=txt,variable=self.graf_per,value=val,
                           bg=CARD_BG,fg=TEXT_SEC,selectcolor=CARD_ACT,
                           activebackground=CARD_BG,activeforeground=GOLD,
                           font=self.f_small,cursor="hand2",
                           command=self._draw_charts).pack(side="left",padx=8,pady=8)
        self.fig=Figure(figsize=(10,5),dpi=96,facecolor=BG_MAIN)
        self.fig.subplots_adjust(left=0.07,right=0.97,top=0.88,bottom=0.14,wspace=0.38)
        self.cv_fig=FigureCanvasTkAgg(self.fig,master=pad)
        self.cv_fig.get_tk_widget().pack(fill="both",expand=True)
        self._draw_charts()

    def _draw_charts(self):
        per=self.graf_per.get(); hoy=date.today()
        desde=(hoy-timedelta(days=6) if per=="semana"
               else hoy.replace(day=1) if per=="mes"
               else date(2000,1,1))
        vs=[v for v in datos["ventas"] if self._pf(v["fecha"]).date()>=desde]
        self.fig.clear()
        if not vs:
            ax=self.fig.add_subplot(111); ax.set_facecolor(BG_PANEL)
            ax.text(0.5,0.5,"Sin datos para el período",ha="center",va="center",
                    color=TEXT_DIM,fontsize=13,transform=ax.transAxes)
            ax.set_xticks([]); ax.set_yticks([])
            for sp in ax.spines.values(): sp.set_color(BORDER)
            self.cv_fig.draw(); return
        daily=defaultdict(float)
        for v in vs: daily[self._pf(v["fecha"]).date()]+=v["precio"]-v["costo"]
        days=sorted(daily); values=[daily[d] for d in days]
        ax1=self.fig.add_subplot(131); ax1.set_facecolor(BG_PANEL)
        colors_bar=[EMERALD if v>=0 else CRIMSON for v in values]
        bars=ax1.bar([d.strftime("%d/%m") for d in days],values,color=colors_bar,width=0.55,zorder=3)
        for bar,val in zip(bars,values):
            ax1.text(bar.get_x()+bar.get_width()/2,
                     bar.get_height()+(max(values) if values else 1)*0.03,
                     f"${val:,.0f}",ha="center",va="bottom",color=TEXT_DIM,fontsize=6)
        ax1.set_title("Ganancia diaria",color=GOLD,fontsize=10,pad=10,fontweight="bold")
        ax1.tick_params(colors=TEXT_DIM,labelsize=7); ax1.xaxis.set_tick_params(rotation=40)
        ax1.axhline(0,color=BORDER_LT,linewidth=0.8)
        for sp in ax1.spines.values(): sp.set_color(BORDER)
        ax1.grid(axis="y",color=BORDER,linewidth=0.5,alpha=0.5,zorder=0)
        ax2=self.fig.add_subplot(132); ax2.set_facecolor(BG_PANEL)
        pc=defaultdict(int)
        for v in vs: pc[v["producto"]]+=1
        prods=list(pc.keys()); counts=list(pc.values())
        palette=[GOLD,EMERALD,LAVENDER,CRIMSON,SKY,"#FF9F1C","#2EC4B6","#BC8CFF"]
        pie_c=[palette[i%len(palette)] for i in range(len(prods))]
        _,_,auts=ax2.pie(counts,labels=prods,autopct="%1.0f%%",colors=pie_c,startangle=90,
                         textprops={"color":TEXT_PRI,"fontsize":8},
                         wedgeprops={"linewidth":2,"edgecolor":BG_MAIN})
        for at in auts: at.set_color(BG_DEEP); at.set_fontsize(8); at.set_fontweight("bold")
        ax2.set_title("Ventas por producto",color=GOLD,fontsize=10,pad=10,fontweight="bold")
        ax3=self.fig.add_subplot(133); ax3.set_facecolor(BG_PANEL)
        acum=0; ad=[]; av=[]
        for d in days: acum+=daily[d]; ad.append(d.strftime("%d/%m")); av.append(acum)
        ax3.plot(ad,av,color=GOLD,linewidth=2.5,marker="o",markersize=5,
                 markerfacecolor=BG_DEEP,markeredgecolor=GOLD,markeredgewidth=2)
        ax3.fill_between(range(len(ad)),av,alpha=0.12,color=GOLD)
        if av:
            ax3.annotate(f"${av[-1]:,.0f}",xy=(len(ad)-1,av[-1]),
                         xytext=(0,12),textcoords="offset points",
                         ha="center",color=GOLD,fontsize=8,fontweight="bold")
        ax3.set_title("Ganancia acumulada",color=GOLD,fontsize=10,pad=10,fontweight="bold")
        ax3.tick_params(colors=TEXT_DIM,labelsize=7); ax3.xaxis.set_tick_params(rotation=40)
        for sp in ax3.spines.values(): sp.set_color(BORDER)
        ax3.set_xticks(range(len(ad))); ax3.set_xticklabels(ad)
        ax3.grid(axis="y",color=BORDER,linewidth=0.5,alpha=0.5)
        self.fig.patch.set_facecolor(BG_MAIN); self.cv_fig.draw()

    # ══════════════════════════════════════════════════════════════════════════
    # CALCULADORA DE PRECIO
    # ══════════════════════════════════════════════════════════════════════════
    def _build_calculadora(self):
        pg=self._pages["calculadora"]
        self._page_header(pg,"Calculadora","Calculá precios de venta ideales 🧮")
        outer=tk.Frame(pg,bg=BG_MAIN); outer.pack(fill="both",expand=True)

        # Card principal centrada
        card=tk.Frame(outer,bg=CARD_BG,highlightthickness=1,highlightbackground=BORDER_LT)
        card.place(relx=0.5,rely=0.5,anchor="center",width=640,height=520)
        tk.Frame(card,bg=GOLD,height=3).pack(fill="x")
        inner=tk.Frame(card,bg=CARD_BG,padx=36,pady=26); inner.pack(fill="both",expand=True)

        tk.Label(inner,text="Calculadora de precio de venta",bg=CARD_BG,fg=TEXT_PRI,
                 font=self.f_h2).pack(anchor="w",pady=(0,18))

        # Dos columnas
        cols=tk.Frame(inner,bg=CARD_BG); cols.pack(fill="both",expand=True)
        left_c=tk.Frame(cols,bg=CARD_BG); left_c.pack(side="left",fill="both",expand=True,padx=(0,20))
        right_c=tk.Frame(cols,bg=CARD_BG); right_c.pack(side="left",fill="both",expand=True)

        # INPUTS
        self.calc = {}
        inputs_left=[
            ("💰  Costo del proveedor ($)",    "costo"),
            ("📦  Gastos adicionales ($)",      "gastos_ad"),
            ("🎯  Margen de ganancia deseado (%)", "margen"),
        ]
        for lbl,key in inputs_left:
            tk.Label(left_c,text=lbl,bg=CARD_BG,fg=TEXT_SEC,font=self.f_small).pack(anchor="w",pady=(10,3))
            e=self._entry(left_c); e.pack(fill="x",ipady=10)
            e.bind("<KeyRelease>",self._calcular_precio)
            self.calc[key]=e

        tk.Label(left_c,text="💵  Precio de venta sugerido",bg=CARD_BG,fg=TEXT_DIM,
                 font=self.f_small).pack(anchor="w",pady=(18,3))
        pf=tk.Frame(left_c,bg=INPUT_BG,highlightthickness=1,highlightbackground=BORDER)
        pf.pack(fill="x")
        self.calc_result=tk.Label(pf,text="$ —",bg=INPUT_BG,fg=GOLD,font=self.f_display)
        self.calc_result.pack(padx=14,pady=10)

        # RESULTADOS detallados (right)
        tk.Label(right_c,text="Desglose detallado",bg=CARD_BG,fg=TEXT_SEC,
                 font=self.f_small).pack(anchor="w",pady=(10,10))

        result_defs=[
            ("Costo total",        "det_costo",    TEXT_PRI),
            ("Ganancia esperada",  "det_ganancia", EMERALD),
            ("Precio sugerido",    "det_precio",   GOLD),
            ("Margen real",        "det_margen",   LAVENDER),
            ("Precio -5%",         "det_bajo",     SKY),
            ("Precio +5%",         "det_alto",     GOLD_LT),
        ]
        self.calc_det={}
        for title,key,color in result_defs:
            rf=tk.Frame(right_c,bg=CARD_HL); rf.pack(fill="x",pady=3)
            tk.Label(rf,text=title,bg=CARD_HL,fg=TEXT_DIM,
                     font=self.f_small).pack(side="left",padx=12,pady=6)
            lv=tk.Label(rf,text="—",bg=CARD_HL,fg=color,font=self.f_num)
            lv.pack(side="right",padx=12); self.calc_det[key]=lv

        # Botón usar en nueva venta
        btn_row=tk.Frame(inner,bg=CARD_BG); btn_row.pack(fill="x",pady=(16,0))
        self._btn(btn_row,"➕  Usar precio en nueva venta",
                  self._usar_precio_calculado,"primary").pack(side="left")
        tk.Label(btn_row,text="Completa costo y margen para activar",
                 bg=CARD_BG,fg=TEXT_DIM,font=self.f_tiny).pack(side="left",padx=10)

    def _calcular_precio(self, *_):
        try:
            costo    = float(self.calc["costo"].get().replace(",",".") or 0)
            gastos   = float(self.calc["gastos_ad"].get().replace(",",".") or 0)
            margen   = float(self.calc["margen"].get().replace(",",".") or 0)
        except ValueError:
            self.calc_result.config(text="$ —"); return
        if costo<=0 or margen<=0:
            self.calc_result.config(text="$ —"); return

        costo_total = costo + gastos
        precio      = costo_total / (1 - margen/100)
        ganancia    = precio - costo_total
        margen_real = ganancia/precio*100

        self.calc_result.config(text=f"$ {precio:,.0f}")
        self.calc_det["det_costo"].config(   text=f"${costo_total:,.0f}")
        self.calc_det["det_ganancia"].config( text=f"${ganancia:,.0f}")
        self.calc_det["det_precio"].config(   text=f"${precio:,.0f}")
        self.calc_det["det_margen"].config(   text=f"{margen_real:.1f}%")
        self.calc_det["det_bajo"].config(     text=f"${precio*0.95:,.0f}")
        self.calc_det["det_alto"].config(     text=f"${precio*1.05:,.0f}")

    def _usar_precio_calculado(self):
        try:
            costo  = float(self.calc["costo"].get().replace(",","."))
            gastos = float(self.calc["gastos_ad"].get().replace(",",".") or 0)
            margen = float(self.calc["margen"].get().replace(",","."))
            precio = (costo+gastos) / (1 - margen/100)
        except (ValueError, ZeroDivisionError):
            messagebox.showinfo("Info","Completá costo y margen primero."); return
        self._nav_to("nueva")
        self.after(100, lambda: (
            self.ev["precio"].delete(0,tk.END),
            self.ev["precio"].insert(0,f"{precio:.0f}"),
            self.ev["costo"].delete(0,tk.END),
            self.ev["costo"].insert(0,f"{costo:.0f}"),
            self._preview_gan(),
        ))
        self.toast(f"💡 Precio ${precio:,.0f} cargado en nueva venta")

    # ── Helper fecha ─────────────────────────────────────────────────────────
    def _pf(self,s):
        for fmt in ("%d/%m/%Y %H:%M","%d/%m/%Y"):
            try: return datetime.strptime(s,fmt)
            except ValueError: pass
        return datetime.now()

if __name__=="__main__":
    app=VentasApp()
    app.mainloop()