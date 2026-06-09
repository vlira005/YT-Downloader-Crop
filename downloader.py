import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
import re
import yt_dlp

FFMPEG_PATH = r"C:\ffmpeg\bin"
DOWNLOADS   = os.path.join(os.path.expanduser("~"), "Downloads")

# ── Cores & fontes ──────────────────────────────────────────────
BG        = "#0f0f0f"
CARD      = "#1a1a1a"
ACCENT    = "#ff0000"
ACCENT2   = "#cc0000"
TEXT      = "#ffffff"
SUBTEXT   = "#aaaaaa"
BORDER    = "#2a2a2a"
SUCCESS   = "#00c853"
FONT_BIG  = ("Segoe UI", 22, "bold")
FONT_MED  = ("Segoe UI", 11)
FONT_SM   = ("Segoe UI", 9)
FONT_MONO = ("Consolas", 9)

downloading = False

# ── Helpers de tempo ────────────────────────────────────────────
def hms_to_seconds(h, m, s):
    return int(h) * 3600 + int(m) * 60 + int(s)

def seconds_to_hms(sec):
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return h, m, s

def strip_ansi(text):
    clean = ""
    i = 0
    while i < len(text):
        if text[i] == "\x1b":
            while i < len(text) and text[i] not in "mM":
                i += 1
        else:
            clean += text[i]
        i += 1
    return clean

# ── Widget de campo HH:MM:SS ─────────────────────────────────────
def make_time_field(parent, label_text):
    outer = tk.Frame(parent, bg=BG)

    tk.Label(outer, text=label_text, font=("Segoe UI", 10, "bold"),
             fg=SUBTEXT, bg=BG, width=6, anchor="w").pack(side="left", padx=(0, 6))

    def make_seg(width, maxval):
        v = tk.StringVar()
        e = tk.Entry(outer, textvariable=v, width=width,
                     font=("Consolas", 11), bg=CARD, fg=TEXT,
                     insertbackground=TEXT, relief="flat",
                     justify="center", highlightthickness=2,
                     highlightbackground=BORDER, highlightcolor=ACCENT)
        e.pack(side="left")

        def validate(event=None):
            val = v.get()
            digits = re.sub(r"\D", "", val)[:2]
            try:
                if int(digits) > maxval:
                    digits = str(maxval).zfill(len(digits))
            except ValueError:
                pass
            if val != digits:
                v.set(digits)
            if event and event.type == tk.EventType.FocusOut:
                try:
                    v.set(str(int(digits or 0)).zfill(2))
                except ValueError:
                    v.set("00")

        e.bind("<KeyRelease>", validate)
        e.bind("<FocusOut>",   validate)
        e.bind("<FocusIn>",    lambda ev: e.config(highlightbackground=ACCENT))

        return v, e

    h_var, _ = make_seg(3, 23)
    tk.Label(outer, text=":", font=("Consolas", 13, "bold"),
             fg=SUBTEXT, bg=BG).pack(side="left")
    m_var, _ = make_seg(3, 59)
    tk.Label(outer, text=":", font=("Consolas", 13, "bold"),
             fg=SUBTEXT, bg=BG).pack(side="left")
    s_var, _ = make_seg(3, 59)

    def get_time():
        h = h_var.get().strip()
        m = m_var.get().strip()
        s = s_var.get().strip()
        if not any([h, m, s]):
            return None
        h = h or "0"; m = m or "0"; s = s or "0"
        total = hms_to_seconds(h, m, s)
        hh, mm, ss = seconds_to_hms(total)
        return f"{hh:02d}:{mm:02d}:{ss:02d}"

    return outer, get_time

# ── GUI principal ────────────────────────────────────────────────
def build_gui():
    root = tk.Tk()
    root.title("YT Downloader")
    root.geometry("560x520")
    root.resizable(False, False)
    root.configure(bg=BG)

    try:
        root.iconbitmap(default="")
    except Exception:
        pass

    # Header
    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=30, pady=(24, 0))
    tk.Label(header, text="▶", font=("Segoe UI", 26, "bold"),
             fg=ACCENT, bg=BG).pack(side="left", padx=(0, 10))
    tk.Label(header, text="YT Downloader", font=FONT_BIG,
             fg=TEXT, bg=BG).pack(side="left")

    tk.Label(root, text="Cole a URL, escolha o formato e o trecho desejado",
             font=FONT_SM, fg=SUBTEXT, bg=BG).pack(anchor="w", padx=30, pady=(2, 0))

    tk.Frame(root, height=1, bg=BORDER).pack(fill="x", padx=30, pady=14)

    # URL
    tk.Label(root, text="URL do vídeo", font=("Segoe UI", 10, "bold"),
             fg=SUBTEXT, bg=BG).pack(anchor="w", padx=30)

    url_var = tk.StringVar()
    url_entry = tk.Entry(root, textvariable=url_var,
                         font=FONT_MED, bg=CARD, fg=TEXT,
                         insertbackground=TEXT, relief="flat",
                         bd=0, highlightthickness=2,
                         highlightbackground=BORDER, highlightcolor=ACCENT)
    url_entry.pack(fill="x", padx=30, pady=(4, 14), ipady=10)
    url_entry.bind("<FocusIn>",  lambda e: url_entry.config(highlightbackground=ACCENT))
    url_entry.bind("<FocusOut>", lambda e: url_entry.config(highlightbackground=BORDER))

    # Formato
    tk.Label(root, text="Formato", font=("Segoe UI", 10, "bold"),
             fg=SUBTEXT, bg=BG).pack(anchor="w", padx=30)

    fmt_frame = tk.Frame(root, bg=BG)
    fmt_frame.pack(anchor="w", padx=30, pady=(6, 16))
    fmt_var = tk.StringVar(value="mp4")
    for fmt, label in [("mp4", "🎬  MP4 (vídeo)"), ("mp3", "🎵  MP3 (áudio)")]:
        tk.Radiobutton(fmt_frame, text=label, variable=fmt_var, value=fmt,
                       font=FONT_MED, fg=TEXT, bg=BG,
                       selectcolor=BG, activebackground=BG, activeforeground=ACCENT,
                       relief="flat", bd=0, cursor="hand2").pack(side="left", padx=(0, 24))

    # ── Trecho ──────────────────────────────────────────────────
    tk.Frame(root, height=1, bg=BORDER).pack(fill="x", padx=30, pady=(0, 14))

    trecho_header = tk.Frame(root, bg=BG)
    trecho_header.pack(fill="x", padx=30)

    tk.Label(trecho_header, text="Trecho  ", font=("Segoe UI", 10, "bold"),
             fg=SUBTEXT, bg=BG).pack(side="left")

    use_trecho = tk.BooleanVar(value=False)
    tk.Checkbutton(trecho_header, text="Ativar corte",
                   variable=use_trecho,
                   font=FONT_SM, fg=SUBTEXT, bg=BG,
                   selectcolor=BG, activebackground=BG,
                   activeforeground=ACCENT, cursor="hand2",
                   relief="flat", bd=0).pack(side="left")

    time_frame = tk.Frame(root, bg=BG)
    time_frame.pack(anchor="w", padx=30, pady=(8, 4))

    inicio_frame, get_inicio = make_time_field(time_frame, "Início")
    inicio_frame.pack(side="left", padx=(0, 20))

    fim_frame, get_fim = make_time_field(time_frame, "Fim")
    fim_frame.pack(side="left")

    hint = tk.Label(root, text="Deixe os campos em branco para baixar o vídeo inteiro",
                    font=FONT_SM, fg="#333333", bg=BG)
    hint.pack(anchor="w", padx=30, pady=(2, 0))

    def toggle_trecho(*_):
        state = "normal" if use_trecho.get() else "disabled"
        for widget in time_frame.winfo_children():
            for child in widget.winfo_children():
                try:
                    child.config(state=state)
                except Exception:
                    pass
        hint.config(fg="#555555" if use_trecho.get() else "#333333")

    use_trecho.trace_add("write", toggle_trecho)
    toggle_trecho()

    tk.Frame(root, height=1, bg=BORDER).pack(fill="x", padx=30, pady=14)

    # Progresso
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Red.Horizontal.TProgressbar",
                    troughcolor=CARD, background=ACCENT,
                    bordercolor=CARD, lightcolor=ACCENT, darkcolor=ACCENT2,
                    thickness=8)

    prog_var = tk.DoubleVar(value=0)
    ttk.Progressbar(root, variable=prog_var, maximum=100,
                    style="Red.Horizontal.TProgressbar").pack(fill="x", padx=30)

    status_var = tk.StringVar(value="Aguardando...")
    status_lbl = tk.Label(root, textvariable=status_var,
                          font=FONT_MONO, fg=SUBTEXT, bg=BG)
    status_lbl.pack(anchor="w", padx=30, pady=(4, 0))

    btn_frame = tk.Frame(root, bg=BG)
    btn_frame.pack(fill="x", padx=30, pady=16)

    def set_status(msg, color=SUBTEXT):
        status_var.set(msg)
        status_lbl.config(fg=color)

    def progress_hook(d):
        if d["status"] == "downloading":
            raw = strip_ansi(d.get("_percent_str", "0%").strip())
            try:
                pct   = float(raw.replace("%", "").strip())
                speed = d.get("_speed_str", "").strip()
                eta   = d.get("_eta_str",   "").strip()
                prog_var.set(pct)
                set_status(f"Baixando...  {pct:.1f}%   {speed}   ETA {eta}")
            except Exception:
                pass
        elif d["status"] == "finished":
            prog_var.set(100)
            set_status("Finalizando conversão...", ACCENT)

    def do_download():
        global downloading
        url = url_var.get().strip()
        fmt = fmt_var.get()

        if not url:
            messagebox.showwarning("URL vazia", "Cole a URL do vídeo antes de baixar.")
            return
        if downloading:
            return

        # ── Montar opts_base PRIMEIRO ────────────────────────────
        opts_base = {
            'ffmpeg_location':   FFMPEG_PATH,
            'outtmpl':           os.path.join(DOWNLOADS, '%(title)s.%(ext)s'),
            'restrictfilenames': True,
            'windowsfilenames':  True,
            'progress_hooks':    [progress_hook],
            'quiet':             True,
            'no_warnings':       True,
        }

        # ── Trecho (só depois que opts_base existe) ──────────────
        if use_trecho.get():
            t_ini = get_inicio()
            t_fim = get_fim()

            if not t_ini and not t_fim:
                messagebox.showwarning("Trecho vazio",
                    "Preencha pelo menos um dos campos de tempo, ou desative o corte.")
                return

            ini_sec = hms_to_seconds(*(t_ini or "00:00:00").split(":"))
            fim_sec = hms_to_seconds(*t_fim.split(":")) if t_fim else None

            if fim_sec is not None and fim_sec <= ini_sec:
                messagebox.showwarning("Tempo inválido",
                    "O tempo de fim deve ser maior que o tempo de início.")
                return

            opts_base['download_ranges'] = yt_dlp.utils.download_range_func(
                None, [(ini_sec, fim_sec if fim_sec is not None else float("inf"))]
            )
            #opts_base['force_keyframes_at_cuts'] = True

        # ── Formato ──────────────────────────────────────────────
        if fmt == "mp4":
            opts = {**opts_base,
                    'format': 'bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=2160]+bestaudio/best',
                    'merge_output_format': 'mp4',
                    'postprocessor_args': {
                        'ffmpeg': ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k']
                    }}
        else:
            opts = {**opts_base,
                    'format': 'bestaudio',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                    }]}

        downloading = True
        btn.config(state="disabled", text="Baixando...")
        prog_var.set(0)
        set_status("Iniciando...", SUBTEXT)

        def run():
            global downloading
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    ydl.download([url])
                root.after(0, lambda: [
                    set_status("✔ Download concluído! Salvo em: Downloads", SUCCESS),
                    prog_var.set(100),
                ])
            except Exception as e:
                root.after(0, lambda err=e: [
                    set_status(f"Erro: {err}", ACCENT),
                    prog_var.set(0),
                ])
            finally:
                downloading = False
                root.after(0, lambda: btn.config(state="normal", text="Baixar"))

        threading.Thread(target=run, daemon=True).start()

    btn = tk.Button(btn_frame, text="Baixar",
                    font=("Segoe UI", 12, "bold"),
                    fg=TEXT, bg=ACCENT, activebackground=ACCENT2, activeforeground=TEXT,
                    relief="flat", bd=0, cursor="hand2", padx=28, pady=10,
                    command=do_download)
    btn.pack(side="right")
    btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT2))
    btn.bind("<Leave>", lambda e: btn.config(bg=ACCENT))

    tk.Label(root, text=f"Destino: {DOWNLOADS}",
             font=FONT_SM, fg="#555555", bg=BG).pack(side="bottom", pady=8)

    root.mainloop()

if __name__ == "__main__":
    build_gui()
