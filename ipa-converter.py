import os
import queue
import re
import sys
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, font as tkfont, messagebox, ttk

MAX_CHARS = 2000


def resource_path(relative_path: str) -> str:
    """Resolve bundled asset paths for both development and PyInstaller builds."""
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


# =====================================================================
# 1. LOCALIZATION (UI LANGUAGES: TURKISH, ALBANIAN, SERBIAN)
# =====================================================================
UI_TEXTS = {
    "tr": {
        "app_title": "IPA Dönüşümü",
        "subtitle": "Uluslararası Fonetik Alfabe (IPA) çeviri ve sesbilimsel düzenleme aracı",
        "ui_lang_label": "Uygulama Dili",
        "text_lang_label": "Metin Dili",
        "dialect_label": "Türkçe Varyantı / Ağız",
        "input_label": "Sözcük veya metin",
        "output_label": "Sonuç (IPA — Doulos SIL)",
        "char_counter": "{count} / {max} karakter",
        "btn_convert": "Dönüştür",
        "btn_download": "İndir (.txt)",
        "slash_hint": "Tek sözcük veya iki sözcüklü öbekler /.../ arasında gösterilir; uzun metinlerde eğik çizgi eklenmez.",
        "phonemes_header": "Sesbirimler & Fonolojik Varyantlar (Doulos SIL) — Sonuç alanına eklemek için tıklayınız",
        "alphabet_header": "Alfabe Sesbirimleri",
        "variants_header": "Fonolojik Varyantlar / Alofonlar & Diyakritikler",
        "processing_title": "İşleniyor…",
        "processing_msg": "İsteğiniz sıraya alındı, lütfen bekleyiniz.",
        "warn_title": "Uyarı",
        "err_title": "Hata",
        "ok_title": "Başarılı",
        "warn_empty_input": "Lütfen dönüştürülecek sözcük veya metni giriniz.",
        "warn_empty_output": "İndirilecek bir IPA sonucu bulunmamaktadır.",
        "warn_max_chars": "En fazla {max} karakter girebilirsiniz.",
        "save_dialog_title": "IPA Sonucunu Kaydet",
        "save_success": "Dosya başarıyla kaydedildi:\n{path}",
        "save_error": "Dosya kaydedilirken bir hata oluştu:\n{err}",
        "lang_names": {
            "tr": "Türkçe",
            "sq": "Arnavutça",
            "sr": "Sırpça",
        },
        "dialect_names": {
            "standart": "Türkiye Türkçesi (Standart)",
            "kosova": "Kosova Türkçesi Ağızları",
        },
    },
    "sq": {
        "app_title": "Konvertimi në IPA",
        "subtitle": "Mjet për konvertim në Alfabetin Fonetik Ndërkombëtar (IPA) dhe redaktim fonologjik",
        "ui_lang_label": "Gjuha e Aplikacionit",
        "text_lang_label": "Gjuha e Tekstit",
        "dialect_label": "Varianti i Turqishtes",
        "input_label": "Fjalë ose tekst",
        "output_label": "Rezultati (IPA — Doulos SIL)",
        "char_counter": "{count} / {max} karaktere",
        "btn_convert": "Konverto",
        "btn_download": "Shkarko (.txt)",
        "slash_hint": "Fjalët e vetme ose togfjalëshat me dy fjalë shfaqen ndërmjet /.../; tekstet e gjata nuk kanë vija të pjerrëta.",
        "phonemes_header": "Fonemat & Variantet Fonologjike (Doulos SIL) — Klikoni për të shtuar në rezultat",
        "alphabet_header": "Fonemat e Alfabetit",
        "variants_header": "Variantet Fonologjike / Alofonet & Diakritikët",
        "processing_title": "Duke u përpunuar…",
        "processing_msg": "Kërkesa juaj është në radhë, ju lutem prisni.",
        "warn_title": "Paralajmërim",
        "err_title": "Gabim",
        "ok_title": "Sukses",
        "warn_empty_input": "Ju lutem shkruani fjalën ose tekstin për konvertim.",
        "warn_empty_output": "Nuk ka rezultat IPA për shkarkim.",
        "warn_max_chars": "Mund të shkruani maksimum {max} karaktere.",
        "save_dialog_title": "Ruaj Rezultatin IPA",
        "save_success": "Skedari u ruajt me sukses:\n{path}",
        "save_error": "Ndodhi një gabim gjatë ruajtjes së skedarit:\n{err}",
        "lang_names": {
            "tr": "Turqisht",
            "sq": "Shqip",
            "sr": "Serbisht",
        },
        "dialect_names": {
            "standart": "Turqishtja e Turqisë (Standarde)",
            "kosova": "Dialektet e Turqishtes së Kosovës",
        },
    },
    "sr": {
        "app_title": "IPA Konverzija",
        "subtitle": "Alat za konverziju u Međunarodnu fonetsku abecedu (IPA) i fonološko uređivanje",
        "ui_lang_label": "Jezik aplikacije",
        "text_lang_label": "Jezik teksta",
        "dialect_label": "Varijanta turskog jezika",
        "input_label": "Reč ili tekst",
        "output_label": "Rezultat (IPA — Doulos SIL)",
        "char_counter": "{count} / {max} karaktera",
        "btn_convert": "Konvertuj",
        "btn_download": "Preuzmi (.txt)",
        "slash_hint": "Jedna reč ili fraza od dve reči prikazuje se između /.../; duži tekstovi nemaju kose crte.",
        "phonemes_header": "Foneme i fonološke varijante (Doulos SIL) — Kliknite za umetanje u rezultat",
        "alphabet_header": "Foneme alfabeta",
        "variants_header": "Fonološke varijante / Alofoni i dijakritici",
        "processing_title": "Obrada u toku…",
        "processing_msg": "Vaš zahtev je u redu čekanja, molimo sačekajte.",
        "warn_title": "Upozorenje",
        "err_title": "Greška",
        "ok_title": "Uspešno",
        "warn_empty_input": "Molimo unesite reč ili tekst za konverziju.",
        "warn_empty_output": "Nema IPA rezultata za preuzimanje.",
        "warn_max_chars": "Možete uneti najviše {max} karaktera.",
        "save_dialog_title": "Sačuvaj IPA rezultat",
        "save_success": "Datoteka je uspešno sačuvana:\n{path}",
        "save_error": "Došlo je do greške prilikom čuvanja datoteke:\n{err}",
        "lang_names": {
            "tr": "Turski",
            "sq": "Albanski",
            "sr": "Srpski",
        },
        "dialect_names": {
            "standart": "Standardni turski",
            "kosova": "Kosovski turski govori",
        },
    },
}

UI_LANG_OPTIONS = [
    ("tr", "Türkçe"),
    ("sq", "Shqip"),
    ("sr", "Srpski"),
]

# =====================================================================
# 2. PHONEME & VARIANT SETS (DOULOS SIL)
# =====================================================================
PHONEME_SETS = {
    "tr_standart": {
        "alphabet": [
            ("a", "a"), ("b", "b"), ("d͡ʒ", "c"), ("t͡ʃ", "ç"),
            ("d", "d"), ("e", "e"), ("f", "f"), ("ɡ", "g"),
            ("ː", "ğ"), ("h", "h"), ("ɯ", "ı"), ("i", "i"),
            ("ʒ", "j"), ("k", "k"), ("l", "l"), ("m", "m"),
            ("n", "n"), ("o", "o"), ("ø", "ö"), ("p", "p"),
            ("ɾ", "r"), ("s", "s"), ("ʃ", "ş"), ("t", "t"),
            ("u", "u"), ("y", "ü"), ("v", "v"), ("j", "y"),
            ("z", "z"),
        ],
        "variants": [
            ("ɫ", "kalın l"), ("c", "ön k"), ("ɟ", "ön g"),
            ("ɛ", "açık e"), ("æ", "geniş e"), ("œ", "açık ö"),
            ("ɰ", "ğ"), ("ŋ", "geniz n"), ("ɾ̥", "ötümsüz r"),
            ("ʋ", "sürt. v"), ("ˈ", "vurgu"), ("ˌ", "ikincil"),
            (".", "hece"), ("/", "/"),
        ],
    },
    "tr_kosova": {
        "alphabet": [
            ("a", "a"), ("b", "b"), ("d͡ʒ", "c"), ("t͡ʃ", "ç"),
            ("d", "d"), ("e", "e"), ("f", "f"), ("ɡ", "g"),
            ("ː", "ğ"), ("h", "h"), ("ɯ", "ı"), ("i", "i"),
            ("ʒ", "j"), ("k", "k"), ("l", "l"), ("m", "m"),
            ("n", "n"), ("o", "o"), ("œ", "ö"), ("p", "p"),
            ("r", "r"), ("s", "s"), ("ʃ", "ş"), ("t", "t"),
            ("u", "u"), ("y", "ü"), ("v", "v"), ("j", "y"),
            ("z", "z"),
        ],
        "variants": [
            ("c", "ön k"), ("ɟ", "ön g"), ("t͡ɕ", "ć"),
            ("d͡ʑ", "đ"), ("ɫ", "kalın l"), ("ʎ", "lj"),
            ("ɲ", "nj"), ("ŋ", "geniz n"), ("ə", "ë"),
            ("ɛ", "açık e"), ("ø", "kapalı ö"), ("ɪ", "kısa i"),
            ("ʊ", "kısa u"), ("ˈ", "vurgu"), ("ː", "uzunluk"),
            ("/", "/"),
        ],
    },
    "sq": {
        "alphabet": [
            ("a", "a"), ("b", "b"), ("t͡s", "c"), ("t͡ʃ", "ç"),
            ("d", "d"), ("ð", "dh"), ("ɛ", "e"), ("ə", "ë"),
            ("f", "f"), ("ɡ", "g"), ("ɟ", "gj"), ("h", "h"),
            ("i", "i"), ("j", "j"), ("k", "k"), ("l", "l"),
            ("ɫ", "ll"), ("m", "m"), ("n", "n"), ("ɲ", "nj"),
            ("ɔ", "o"), ("p", "p"), ("c", "q"), ("ɾ", "r"),
            ("r", "rr"), ("s", "s"), ("ʃ", "sh"), ("t", "t"),
            ("θ", "th"), ("u", "u"), ("v", "v"), ("d͡z", "x"),
            ("d͡ʒ", "xh"), ("y", "y"), ("z", "z"), ("ʒ", "zh"),
        ],
        "variants": [
            ("ã", "ã"), ("ẽ", "ẽ"), ("ĩ", "ĩ"),
            ("õ", "õ"), ("ũ", "ũ"), ("ỹ", "ỹ"),
            ("ː", "ː"), ("ˈ", "ˈ"), ("/", "/"),
        ],
    },
    "sr": {
        "alphabet": [
            ("a", "a"), ("b", "b"), ("v", "v"), ("ɡ", "g"),
            ("d", "d"), ("d͡ʑ", "đ"), ("e", "e"), ("ʒ", "ž"),
            ("z", "z"), ("i", "i"), ("j", "j"), ("k", "k"),
            ("l", "l"), ("ʎ", "lj"), ("m", "m"), ("n", "n"),
            ("ɲ", "nj"), ("o", "o"), ("p", "p"), ("r", "r"),
            ("s", "s"), ("t", "t"), ("t͡ɕ", "ć"), ("u", "u"),
            ("f", "f"), ("x", "h"), ("t͡s", "c"), ("t͡ʃ", "č"),
            ("d͡ʒ", "dž"), ("ʃ", "š"),
        ],
        "variants": [
            ("r̩", "r̩"), ("ŋ", "ŋ"), ("ː", "ː"),
            ("̂", "̂"), ("̌", "̌"), ("ˈ", "ˈ"),
            ("/", "/"),
        ],
    },
}


# =====================================================================
# 3. IPA CONVERSION ENGINE (SINGLE-PASS, NO CHAIN BUGS)
# =====================================================================
class IpaConverterEngine:
    """Phonological rule engine matching the Laravel IpaConverterService."""

    TR_KOSOVA_MAP = {
        "ğ": "ː", "c": "d͡ʒ", "ç": "t͡ʃ", "ş": "ʃ",
        "ö": "œ", "ü": "y", "ı": "ɯ", "y": "j", "j": "ʒ",
    }

    TR_STANDART_MAP = {
        "ğ": "ː", "c": "d͡ʒ", "ç": "t͡ʃ", "ş": "ʃ",
        "ö": "ø", "ü": "y", "ı": "ɯ", "y": "j", "j": "ʒ", "r": "ɾ",
    }

    SQ_MAP = {
        "dh": "ð", "gj": "ɟ", "ll": "ɫ", "nj": "ɲ",
        "rr": "r", "sh": "ʃ", "th": "θ", "xh": "d͡ʒ", "zh": "ʒ",
        "c": "t͡s", "ç": "t͡ʃ", "ë": "ə", "q": "c",
        "r": "ɾ", "x": "d͡z", "y": "y",
    }

    SR_MAP = {
        # Latin digraphs & diacritics
        "dž": "d͡ʒ", "lj": "ʎ", "nj": "ɲ",
        "c": "t͡s", "č": "t͡ʃ", "ć": "t͡ɕ", "đ": "d͡ʑ",
        "š": "ʃ", "ž": "ʒ", "h": "x",
        # Cyrillic support
        "џ": "d͡ʒ", "љ": "ʎ", "њ": "ɲ",
        "ц": "t͡s", "ч": "t͡ʃ", "ћ": "t͡ɕ", "ђ": "d͡ʑ",
        "ш": "ʃ", "ж": "ʒ", "х": "x",
        "а": "a", "б": "b", "в": "v", "г": "ɡ", "д": "d",
        "е": "e", "з": "z", "и": "i", "ј": "j", "к": "k",
        "л": "l", "м": "m", "н": "n", "о": "o", "п": "p",
        "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
    }

    @staticmethod
    def _single_pass_replace(text: str, mapping: dict) -> str:
        """Equivalent to PHP strtr(): longest keys first, never re-replaces output."""
        keys = sorted(mapping.keys(), key=len, reverse=True)
        pattern = re.compile("|".join(re.escape(k) for k in keys))
        return pattern.sub(lambda m: mapping[m.group(0)], text)

    @staticmethod
    def _turkish_lower(text: str) -> str:
        """Proper Turkish case folding for İ -> i and I -> ı."""
        return text.replace("İ", "i").replace("I", "ı").lower()

    def convert(self, text: str, lang: str, dialect: str = "standart") -> str:
        if lang == "tr":
            raw = self._convert_turkish(text, dialect)
        elif lang == "sq":
            raw = self._single_pass_replace(text.lower(), self.SQ_MAP)
        elif lang == "sr":
            raw = self._single_pass_replace(text.lower(), self.SR_MAP)
        else:
            raw = text

        return self._apply_slash_rule(text, raw)

    def _convert_turkish(self, text: str, dialect: str) -> str:
        def replace_word(match: re.Match) -> str:
            w = self._turkish_lower(match.group(0))
            if dialect == "kosova":
                return self._single_pass_replace(w, self.TR_KOSOVA_MAP)

            # Standard Turkish: dark 'l' allophone around back vowels
            w = re.sub(r"([aıou])l", r"\1ɫ", w)
            w = re.sub(r"l([aıou])", r"ɫ\1", w)
            return self._single_pass_replace(w, self.TR_STANDART_MAP)

        return re.sub(r"[^\W\d_]+(?:'[^\W\d_]+)?", replace_word, text, flags=re.UNICODE)

    @staticmethod
    def _apply_slash_rule(original_input: str, ipa_result: str) -> str:
        trimmed_in = original_input.strip()
        trimmed_ipa = ipa_result.strip(" \t\n\r/")
        has_sentence_break = bool(re.search(r"[\r\n.!?;:]", trimmed_in))
        words = [w for w in re.split(r"\s+", trimmed_in) if w]

        if not has_sentence_break and 1 <= len(words) <= 2:
            return f"/{trimmed_ipa}/"
        return trimmed_ipa


# =====================================================================
# 4. DESKTOP GUI APPLICATION (TKINTER)
# =====================================================================
class IpaDesktopApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.engine = IpaConverterEngine()

        # Sequential FIFO job queue (one-by-one execution)
        self.job_queue: queue.Queue = queue.Queue()
        self.is_busy = False
        self.processing_popup = None

        # Current state
        self.ui_lang = "tr"
        self.text_lang = "tr"
        self.dialect = "standart"

        self._setup_window()
        self._select_fonts()
        self._build_ui()
        self._apply_ui_language()
        self._render_phoneme_buttons()

        # Start dedicated queue worker thread
        self.worker_thread = threading.Thread(target=self._queue_worker, daemon=True)
        self.worker_thread.start()

    def _setup_window(self):
        self.geometry("980x760")
        self.minsize(820, 660)
        self.configure(bg="#f4f3ef")

        # Set window icon if available
        icon_png = resource_path("icon.png")
        icon_ico = resource_path("icon.ico")
        try:
            if sys.platform.startswith("win") and os.path.exists(icon_ico):
                self.iconbitmap(icon_ico)
            elif os.path.exists(icon_png):
                img = tk.PhotoImage(file=icon_png)
                self.iconphoto(True, img)
                self._icon_ref = img
        except Exception:
            pass

    def _select_fonts(self):
        available = set(tkfont.families())
        preferred_ipa = ["Doulos SIL", "Charis SIL", "Gentium Plus", "DejaVu Sans", "Arial Unicode MS"]
        self.ipa_font_family = next((f for f in preferred_ipa if f in available), "TkDefaultFont")
        self.ui_font_family = "Helvetica" if sys.platform == "darwin" else "Segoe UI" if sys.platform.startswith("win") else "DejaVu Sans"

        self.font_title = (self.ui_font_family, 18, "bold")
        self.font_subtitle = (self.ui_font_family, 10)
        self.font_label = (self.ui_font_family, 10, "bold")
        self.font_normal = (self.ui_font_family, 10)
        self.font_ipa_text = (self.ipa_font_family, 14)
        self.font_ipa_btn = (self.ipa_font_family, 12)

    def _build_ui(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("Main.TFrame", background="#f4f3ef")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Box.TFrame", background="#f8f9fa")
        style.configure("Title.TLabel", background="#f4f3ef", foreground="#252422", font=self.font_title)
        style.configure("Sub.TLabel", background="#f4f3ef", foreground="#66615b", font=self.font_subtitle)
        style.configure("CardLabel.TLabel", background="#ffffff", foreground="#252422", font=self.font_label)
        style.configure("Hint.TLabel", background="#ffffff", foreground="#6c757d", font=(self.ui_font_family, 9))
        style.configure("BoxHeader.TLabel", background="#f8f9fa", foreground="#6c757d", font=(self.ui_font_family, 9, "bold"))

        # Main outer container
        outer = ttk.Frame(self, style="Main.TFrame", padding=(20, 14))
        outer.pack(fill="both", expand=True)

        # Top header + UI Language selector
        header = ttk.Frame(outer, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 10))

        title_col = ttk.Frame(header, style="Main.TFrame")
        title_col.pack(side="left", fill="x", expand=True)
        self.lbl_title = ttk.Label(title_col, style="Title.TLabel")
        self.lbl_title.pack(anchor="w")
        self.lbl_subtitle = ttk.Label(title_col, style="Sub.TLabel")
        self.lbl_subtitle.pack(anchor="w")

        ui_lang_col = ttk.Frame(header, style="Main.TFrame")
        ui_lang_col.pack(side="right", anchor="ne")
        self.lbl_ui_lang = ttk.Label(ui_lang_col, background="#f4f3ef", foreground="#252422", font=self.font_label)
        self.lbl_ui_lang.pack(anchor="e")
        self.ui_lang_var = tk.StringVar(value="Türkçe")
        self.cmb_ui_lang = ttk.Combobox(
            ui_lang_col,
            textvariable=self.ui_lang_var,
            values=[name for _, name in UI_LANG_OPTIONS],
            state="readonly",
            width=14,
            font=self.font_normal,
        )
        self.cmb_ui_lang.pack(anchor="e", pady=(2, 0))
        self.cmb_ui_lang.bind("<<ComboboxSelected>>", self._on_ui_lang_change)

        # White Card Container
        card = tk.Frame(outer, bg="#ffffff", bd=1, relief="solid", highlightbackground="#e3e3e3", highlightthickness=1)
        card.pack(fill="both", expand=True)
        card_inner = ttk.Frame(card, style="Card.TFrame", padding=16)
        card_inner.pack(fill="both", expand=True)

        # Row 1: Text Language & Turkish Dialect
        lang_row = ttk.Frame(card_inner, style="Card.TFrame")
        lang_row.pack(fill="x", pady=(0, 10))

        left_lang = ttk.Frame(lang_row, style="Card.TFrame")
        left_lang.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.lbl_text_lang = ttk.Label(left_lang, style="CardLabel.TLabel")
        self.lbl_text_lang.pack(anchor="w")
        self.text_lang_var = tk.StringVar()
        self.cmb_text_lang = ttk.Combobox(left_lang, textvariable=self.text_lang_var, state="readonly", font=self.font_normal)
        self.cmb_text_lang.pack(fill="x", pady=(3, 0))
        self.cmb_text_lang.bind("<<ComboboxSelected>>", self._on_text_lang_change)

        self.dialect_frame = ttk.Frame(lang_row, style="Card.TFrame")
        self.dialect_frame.pack(side="left", fill="x", expand=True, padx=(10, 0))
        self.lbl_dialect = ttk.Label(self.dialect_frame, style="CardLabel.TLabel")
        self.lbl_dialect.pack(anchor="w")
        self.dialect_var = tk.StringVar()
        self.cmb_dialect = ttk.Combobox(self.dialect_frame, textvariable=self.dialect_var, state="readonly", font=self.font_normal)
        self.cmb_dialect.pack(fill="x", pady=(3, 0))
        self.cmb_dialect.bind("<<ComboboxSelected>>", self._on_dialect_change)

        # Row 2: Input label & char counter
        in_header = ttk.Frame(card_inner, style="Card.TFrame")
        in_header.pack(fill="x", pady=(4, 2))
        self.lbl_input = ttk.Label(in_header, style="CardLabel.TLabel")
        self.lbl_input.pack(side="left")
        self.lbl_char_count = ttk.Label(in_header, style="Hint.TLabel")
        self.lbl_char_count.pack(side="right")

        self.txt_input = tk.Text(
            card_inner, height=4, wrap="word", font=self.font_normal,
            bd=1, relief="solid", padx=8, pady=6
        )
        self.txt_input.pack(fill="x", pady=(0, 10))
        self.txt_input.bind("<KeyRelease>", self._on_input_change)

        # Row 3: Action buttons (Convert & Download .txt)
        btn_row = ttk.Frame(card_inner, style="Card.TFrame")
        btn_row.pack(fill="x", pady=(0, 10))

        self.btn_convert = tk.Button(
            btn_row, command=self._submit_conversion,
            bg="#dc3545", fg="#ffffff", activebackground="#c82333", activeforeground="#ffffff",
            font=self.font_label, padx=18, pady=6, bd=0, cursor="hand2"
        )
        self.btn_convert.pack(side="left")

        self.btn_download = tk.Button(
            btn_row, command=self._download_txt,
            bg="#51cbce", fg="#ffffff", activebackground="#34b5b8", activeforeground="#ffffff",
            font=self.font_label, padx=18, pady=6, bd=0, cursor="hand2"
        )
        self.btn_download.pack(side="right")

        # Row 4: Output label & textarea
        self.lbl_output = ttk.Label(card_inner, style="CardLabel.TLabel")
        self.lbl_output.pack(anchor="w", pady=(2, 2))

        self.txt_output = tk.Text(
            card_inner, height=4, wrap="word", font=self.font_ipa_text,
            bd=1, relief="solid", padx=8, pady=6
        )
        self.txt_output.pack(fill="x")

        self.lbl_slash_hint = ttk.Label(card_inner, style="Hint.TLabel")
        self.lbl_slash_hint.pack(anchor="w", pady=(3, 10))

        # Row 5: Phoneme & Variant buttons (scrollable area)
        self.lbl_phonemes = ttk.Label(card_inner, style="CardLabel.TLabel")
        self.lbl_phonemes.pack(anchor="w", pady=(0, 4))

        scroll_container = tk.Frame(card_inner, bg="#f8f9fa", bd=1, relief="solid")
        scroll_container.pack(fill="both", expand=True)

        self.phoneme_canvas = tk.Canvas(scroll_container, bg="#f8f9fa", highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=self.phoneme_canvas.yview)
        self.phoneme_inner = ttk.Frame(self.phoneme_canvas, style="Box.TFrame", padding=8)

        self.phoneme_inner.bind(
            "<Configure>",
            lambda e: self.phoneme_canvas.configure(scrollregion=self.phoneme_canvas.bbox("all")),
        )
        self.canvas_window = self.phoneme_canvas.create_window((0, 0), window=self.phoneme_inner, anchor="nw")
        self.phoneme_canvas.configure(yscrollcommand=scrollbar.set)

        self.phoneme_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.lbl_alpha_header = ttk.Label(self.phoneme_inner, style="BoxHeader.TLabel")
        self.lbl_alpha_header.pack(anchor="w", pady=(0, 4))
        self.alpha_grid = ttk.Frame(self.phoneme_inner, style="Box.TFrame")
        self.alpha_grid.pack(fill="x", pady=(0, 10))

        self.lbl_var_header = ttk.Label(self.phoneme_inner, style="BoxHeader.TLabel")
        self.lbl_var_header.pack(anchor="w", pady=(0, 4))
        self.var_grid = ttk.Frame(self.phoneme_inner, style="Box.TFrame")
        self.var_grid.pack(fill="x")

    # -----------------------------------------------------------------
    # UI LANGUAGE & DROPDOWN HANDLERS
    # -----------------------------------------------------------------
    def _t(self, key: str):
        return UI_TEXTS[self.ui_lang][key]

    def _apply_ui_language(self):
        self.title(self._t("app_title"))
        self.lbl_title.config(text=self._t("app_title"))
        self.lbl_subtitle.config(text=self._t("subtitle"))
        self.lbl_ui_lang.config(text=self._t("ui_lang_label"))
        self.lbl_text_lang.config(text=self._t("text_lang_label"))
        self.lbl_dialect.config(text=self._t("dialect_label"))
        self.lbl_input.config(text=self._t("input_label"))
        self.lbl_output.config(text=self._t("output_label"))
        self.btn_convert.config(text=self._t("btn_convert"))
        self.btn_download.config(text=self._t("btn_download"))
        self.lbl_slash_hint.config(text=self._t("slash_hint"))
        self.lbl_phonemes.config(text=self._t("phonemes_header"))
        self.lbl_alpha_header.config(text=self._t("alphabet_header"))
        self.lbl_var_header.config(text=self._t("variants_header"))

        # Update localized dropdown labels while preserving current selections
        lang_names = self._t("lang_names")
        self._text_lang_codes = ["tr", "sq", "sr"]
        self.cmb_text_lang["values"] = [lang_names[c] for c in self._text_lang_codes]
        self.cmb_text_lang.current(self._text_lang_codes.index(self.text_lang))

        dialect_names = self._t("dialect_names")
        self._dialect_codes = ["standart", "kosova"]
        self.cmb_dialect["values"] = [dialect_names[c] for c in self._dialect_codes]
        self.cmb_dialect.current(self._dialect_codes.index(self.dialect))

        self._update_char_counter()

    def _on_ui_lang_change(self, _event=None):
        idx = self.cmb_ui_lang.current()
        if 0 <= idx < len(UI_LANG_OPTIONS):
            self.ui_lang = UI_LANG_OPTIONS[idx][0]
            self._apply_ui_language()

    def _on_text_lang_change(self, _event=None):
        idx = self.cmb_text_lang.current()
        if 0 <= idx < len(self._text_lang_codes):
            self.text_lang = self._text_lang_codes[idx]
            if self.text_lang == "tr":
                self.dialect_frame.pack(side="left", fill="x", expand=True, padx=(10, 0))
            else:
                self.dialect_frame.pack_forget()
            self._render_phoneme_buttons()

    def _on_dialect_change(self, _event=None):
        idx = self.cmb_dialect.current()
        if 0 <= idx < len(self._dialect_codes):
            self.dialect = self._dialect_codes[idx]
            self._render_phoneme_buttons()

    def _on_input_change(self, _event=None):
        content = self.txt_input.get("1.0", "end-1c")
        if len(content) > MAX_CHARS:
            self.txt_input.delete("1.0", "end")
            self.txt_input.insert("1.0", content[:MAX_CHARS])
            messagebox.showwarning(
                self._t("warn_title"),
                self._t("warn_max_chars").format(max=MAX_CHARS),
            )
        self._update_char_counter()

    def _update_char_counter(self):
        count = len(self.txt_input.get("1.0", "end-1c"))
        self.lbl_char_count.config(text=self._t("char_counter").format(count=count, max=MAX_CHARS))

    # -----------------------------------------------------------------
    # PHONEME BUTTONS
    # -----------------------------------------------------------------
    def _render_phoneme_buttons(self):
        for widget in self.alpha_grid.winfo_children():
            widget.destroy()
        for widget in self.var_grid.winfo_children():
            widget.destroy()

        key = f"tr_{self.dialect}" if self.text_lang == "tr" else self.text_lang
        pset = PHONEME_SETS.get(key, PHONEME_SETS["tr_standart"])

        cols = 12
        for i, (ipa, ref) in enumerate(pset["alphabet"]):
            btn = tk.Button(
                self.alpha_grid,
                text=f"{ipa}\n{ref}",
                font=self.font_ipa_btn,
                width=5,
                bg="#ffffff",
                fg="#222222",
                activebackground="#51cbce",
                activeforeground="#ffffff",
                relief="solid",
                bd=1,
                cursor="hand2",
                command=lambda sym=ipa: self._insert_ipa_symbol(sym),
            )
            btn.grid(row=i // cols, column=i % cols, padx=2, pady=2, sticky="nsew")

        for i, (ipa, ref) in enumerate(pset["variants"]):
            btn = tk.Button(
                self.var_grid,
                text=f"{ipa}\n{ref}",
                font=self.font_ipa_btn,
                width=6,
                bg="#ffffff",
                fg="#222222",
                activebackground="#51cbce",
                activeforeground="#ffffff",
                relief="solid",
                bd=1,
                cursor="hand2",
                command=lambda sym=ipa: self._insert_ipa_symbol(sym),
            )
            btn.grid(row=i // 10, column=i % 10, padx=2, pady=2, sticky="nsew")

    def _insert_ipa_symbol(self, symbol: str):
        self.txt_output.insert(tk.INSERT, symbol)
        self.txt_output.focus_set()

    # -----------------------------------------------------------------
    # QUEUE PROCESSING & POPUP
    # -----------------------------------------------------------------
    def _show_processing_popup(self):
        popup = tk.Toplevel(self)
        popup.title(self._t("processing_title"))
        popup.geometry("320x120")
        popup.resizable(False, False)
        popup.transient(self)
        popup.grab_set()
        popup.protocol("WM_DELETE_WINDOW", lambda: None)  # Prevent manual close while busy

        # Center over parent window
        self.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 320) // 2
        y = self.winfo_y() + (self.winfo_height() - 120) // 2
        popup.geometry(f"+{x}+{y}")

        frame = ttk.Frame(popup, padding=16)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=self._t("processing_title"), font=self.font_label).pack(pady=(0, 6))
        ttk.Label(frame, text=self._t("processing_msg"), font=self.font_normal).pack(pady=(0, 10))
        bar = ttk.Progressbar(frame, mode="indeterminate")
        bar.pack(fill="x")
        bar.start(12)

        self.processing_popup = popup

    def _close_processing_popup(self):
        if self.processing_popup is not None:
            self.processing_popup.grab_release()
            self.processing_popup.destroy()
            self.processing_popup = None

    def _submit_conversion(self):
        if self.is_busy:
            return

        text = self.txt_input.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showwarning(self._t("warn_title"), self._t("warn_empty_input"))
            return

        self.is_busy = True
        self.btn_convert.config(state="disabled")
        self._show_processing_popup()

        self.job_queue.put((text, self.text_lang, self.dialect))

    def _queue_worker(self):
        """Processes conversion requests strictly one by one."""
        while True:
            text, lang, dialect = self.job_queue.get()
            try:
                result = self.engine.convert(text, lang, dialect)
                self.after(0, self._on_conversion_complete, result, None)
            except Exception as exc:
                self.after(0, self._on_conversion_complete, None, str(exc))
            finally:
                self.job_queue.task_done()

    def _on_conversion_complete(self, result, error):
        self._close_processing_popup()
        self.is_busy = False
        self.btn_convert.config(state="normal")

        if error:
            messagebox.showerror(self._t("err_title"), error)
            return

        self.txt_output.delete("1.0", "end")
        self.txt_output.insert("1.0", result)

    # -----------------------------------------------------------------
    # EXPORT TO .TXT (UTF-8 WITH BOM)
    # -----------------------------------------------------------------
    def _download_txt(self):
        result = self.txt_output.get("1.0", "end-1c").strip()
        if not result:
            messagebox.showwarning(self._t("warn_title"), self._t("warn_empty_output"))
            return

        default_name = f"ipa_sonuc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = filedialog.asksaveasfilename(
            title=self._t("save_dialog_title"),
            defaultextension=".txt",
            initialfile=default_name,
            filetypes=[("Text Files", "*.txt")],
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", encoding="utf-8-sig") as f:
                f.write(result)
            messagebox.showinfo(self._t("ok_title"), self._t("save_success").format(path=filepath))
        except Exception as exc:
            messagebox.showerror(self._t("err_title"), self._t("save_error").format(err=exc))


if __name__ == "__main__":
    app = IpaDesktopApp()
    app.mainloop()