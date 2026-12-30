import os, re, sqlite3
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.utils import get_color_from_hex

Window.clearcolor = get_color_from_hex("#FAF8F2")

def arapca_sade(metin):
    t = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', str(metin or ''))
    return re.sub(r'[أإآٱ]', 'ا', t)

class AnaEkran(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        ana = BoxLayout(orientation="vertical", padding=16, spacing=14)
        baslik = Label(text="[b]DÂRU'S-SUNNE İLMÎ KÜLLİYATI[/b]\n[size=14sp]Ebû Muâz Seyfullâh el-Çubukâbâdî[/size]", markup=True, size_hint_y=None, height=85, color=get_color_from_hex("#0B3B24"), halign="center")
        ana.add_widget(baslik)

        btn_ara = Button(text="🔍 KÜLLİYATTA ARA", size_hint_y=None, height=64, background_normal="", background_color=get_color_from_hex("#7D6608"), color=(1, 1, 1, 1), font_size="18sp", bold=True)
        btn_ara.bind(on_release=lambda x: setattr(self.manager, "current", "arama"))
        ana.add_widget(btn_ara)

        grid = GridLayout(cols=2, spacing=12)
        kategoriler = [
            ("🕌 AKİDE", "Akide", "#0B3B24"),
            ("🌿 AHLAK", "Ahlak", "#145A32"),
            ("📜 HADİS", "Hadis", "#1B4F72"),
            ("⚖️ FIKIH", "Fıkıh", "#4A235A"),
            ("📖 TEFSİR", "Tefsir", "#7E5109"),
            ("📚 TÜM KİTAPLAR", "", "#2C3E50"),
        ]
        for etiket, filtre, renk in kategoriler:
            b = Button(text=etiket, background_normal="", background_color=get_color_from_hex(renk), color=(1, 1, 1, 1), font_size="17sp", bold=True)
            b.bind(on_release=lambda inst, flt=filtre, etk=etiket: self.kategori_ac(flt, etk))
            grid.add_widget(b)

        ana.add_widget(grid)
        self.add_widget(ana)

    def kategori_ac(self, filtre, baslik):
        ekran = self.manager.get_screen("kitaplar")
        ekran.kitaplari_yukle(filtre, baslik)
        self.manager.current = "kitaplar"

class KitapListesiEkran(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ana = BoxLayout(orientation="vertical", padding=12, spacing=10)
        ust = BoxLayout(size_hint_y=None, height=52, spacing=8)
        btn_geri = Button(text="⬅ Ana Sayfa", size_hint_x=0.35, background_normal="", background_color=get_color_from_hex("#0B3B24"))
        btn_geri.bind(on_release=lambda x: setattr(self.manager, "current", "ana"))
        self.lbl_baslik = Label(text="Kitaplar", color=get_color_from_hex("#0B3B24"), bold=True, font_size="17sp")
        ust.add_widget(btn_geri); ust.add_widget(self.lbl_baslik)
        self.ana.add_widget(ust)
        self.scr = ScrollView()
        self.liste = BoxLayout(orientation="vertical", size_hint_y=None, spacing=8)
        self.liste.bind(minimum_height=self.liste.setter("height"))
        self.scr.add_widget(self.liste)
        self.ana.add_widget(self.scr)
        self.add_widget(self.ana)

    def kitaplari_yukle(self, filtre, baslik):
        self.lbl_baslik.text = baslik
        self.liste.clear_widgets()
        conn = App.get_running_app().db_baglan()
        if filtre:
            rows = conn.execute("SELECT k.id, k.baslik, k.yazar FROM kitaplar k LEFT JOIN kategoriler c ON k.kategori_id = c.id WHERE c.ad LIKE ? OR k.baslik LIKE ? ORDER BY k.id", (f"%{filtre}%", f"%{filtre}%")).fetchall()
        else:
            rows = conn.execute("SELECT id, baslik, yazar FROM kitaplar ORDER BY id").fetchall()
        conn.close()
        for kid, kad, yazar in rows:
            b = Button(text=f"{kad}\n({yazar or ''})", size_hint_y=None, height=74, background_normal="", background_color=get_color_from_hex("#EFECE6"), color=get_color_from_hex("#1A1A1A"), font_size="15sp", halign="center")
            b.bind(on_release=lambda inst, k=kid, ad=kad: self.kitap_ac(k, ad))
            self.liste.add_widget(b)

    def kitap_ac(self, kid, ad):
        okuma = self.manager.get_screen("okuma")
        okuma.kitap_yukle(kid, ad, 1)
        self.manager.current = "okuma"

class AramaEkran(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        ana = BoxLayout(orientation="vertical", padding=12, spacing=8)
        ust = BoxLayout(size_hint_y=None, height=52, spacing=6)
        btn_geri = Button(text="⬅ Geri", size_hint_x=0.25, background_normal="", background_color=get_color_from_hex("#0B3B24"))
        btn_geri.bind(on_release=lambda x: setattr(self.manager, "current", "ana"))
        self.giris = TextInput(hint_text="Aranacak kelime (Arapça / Türkçe)...", multiline=False, font_size="16sp")
        btn_ara = Button(text="Ara", size_hint_x=0.25, background_normal="", background_color=get_color_from_hex("#7D6608"))
        btn_ara.bind(on_release=self.ara)
        ust.add_widget(btn_geri); ust.add_widget(self.giris); ust.add_widget(btn_ara)
        ana.add_widget(ust)
        self.scr = ScrollView()
        self.sonuclar = BoxLayout(orientation="vertical", size_hint_y=None, spacing=8)
        self.sonuclar.bind(minimum_height=self.sonuclar.setter("height"))
        self.scr.add_widget(self.sonuclar)
        ana.add_widget(self.scr)
        self.add_widget(ana)

    def ara(self, *args):
        q = self.giris.text.strip()
        if not q: return
        self.sonuclar.clear()
        conn = App.get_running_app().db_baglan()
        tq = f"%{arapca_sade(q)}%"
        rows = conn.execute("SELECT s.kitap_id, k.baslik, s.sayfa_no, substr(s.icerik, 1, 140) FROM sayfalar_fts s JOIN kitaplar k ON s.kitap_id = k.id WHERE s.temiz_icerik LIKE ? OR s.icerik LIKE ? LIMIT 60", (tq, f"%{q}%")).fetchall()
        conn.close()
        for kid, kad, sno, ozet in rows:
            b = Button(text=f"📖 {kad} (s.{sno})\n{ozet}...", size_hint_y=None, height=88, background_normal="", background_color=get_color_from_hex("#EFECE6"), color=get_color_from_hex("#1A1A1A"), font_size="14sp")
            b.bind(on_release=lambda inst, k=kid, ad=kad, s=sno: self.sonuca_git(k, ad, s))
            self.sonuclar.add_widget(b)

    def sonuca_git(self, kid, ad, sno):
        okuma = self.manager.get_screen("okuma")
        okuma.kitap_yukle(kid, ad, sno)
        self.manager.current = "okuma"

class OkumaEkran(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.kid = None; self.sno = 1; self.toplam = 1; self.kad = ""
        ana = BoxLayout(orientation="vertical", padding=10, spacing=8)
        ust = BoxLayout(size_hint_y=None, height=50, spacing=8)
        btn_geri = Button(text="⬅ Kitaplar", size_hint_x=0.3, background_normal="", background_color=get_color_from_hex("#0B3B24"))
        btn_geri.bind(on_release=lambda x: setattr(self.manager, "current", "kitaplar"))
        self.lbl_ust = Label(text="", color=get_color_from_hex("#0B3B24"), bold=True, font_size="15sp")
        ust.add_widget(btn_geri); ust.add_widget(self.lbl_ust)
        ana.add_widget(ust)
        self.scr = ScrollView()
        self.lbl_metin = Label(text="", size_hint_y=None, color=get_color_from_hex("#1A1A1A"), font_size="17sp", halign="left", valign="top")
        self.lbl_metin.bind(width=lambda inst, val: setattr(inst, "text_size", (val - 20, None)))
        self.lbl_metin.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1] + 20))
        self.scr.add_widget(self.lbl_metin)
        ana.add_widget(self.scr)
        alt = BoxLayout(size_hint_y=None, height=52, spacing=8)
        b_onc = Button(text="◀ Önceki", background_normal="", background_color=get_color_from_hex("#0B3B24"))
        b_onc.bind(on_release=lambda x: self.sayfa_git(self.sno - 1))
        self.lbl_sf = Label(text="1 / 1", color=get_color_from_hex("#0B3B24"), bold=True)
        b_son = Button(text="Sonraki ▶", background_normal="", background_color=get_color_from_hex("#0B3B24"))
        b_son.bind(on_release=lambda x: self.sayfa_git(self.sno + 1))
        alt.add_widget(b_onc); alt.add_widget(self.lbl_sf); alt.add_widget(b_son)
        ana.add_widget(alt)
        self.add_widget(ana)

    def kitap_yukle(self, kid, ad, sno=1):
        self.kid = kid; self.kad = ad
        conn = App.get_running_app().db_baglan()
        self.toplam = conn.execute("SELECT COUNT(*) FROM sayfalar WHERE kitap_id=?", (kid,)).fetchone()[0] or 1
        conn.close()
        self.sayfa_git(sno)

    def sayfa_git(self, sno):
        if sno < 1 or sno > self.toplam: return
        self.sno = sno
        conn = App.get_running_app().db_baglan()
        row = conn.execute("SELECT icerik, dipnot FROM sayfalar WHERE kitap_id=? AND sayfa_no=?", (self.kid, sno)).fetchone()
        conn.close()
        self.lbl_ust.text = self.kad[:32]
        self.lbl_sf.text = f"{sno} / {self.toplam}"
        if row:
            ic, dp = row
            tam = ic or ""
            if dp and dp.strip():
                tam += "\n\n" + ("─" * 28) + "\n📌 DİPNOT:\n" + dp.strip()
            self.lbl_metin.text = tam
            self.scr.scroll_y = 1

class DarussunneMobilApp(App):
    def db_baglan(self):
        return sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kulliyat_veritabani.db"))

    def build(self):
        sm = ScreenManager()
        sm.add_widget(AnaEkran(name="ana"))
        sm.add_widget(KitapListesiEkran(name="kitaplar"))
        sm.add_widget(AramaEkran(name="arama"))
        sm.add_widget(OkumaEkran(name="okuma"))
        return sm

if __name__ == "__main__":
    DarussunneMobilApp().run()
