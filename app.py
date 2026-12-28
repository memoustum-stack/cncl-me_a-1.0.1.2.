import streamlit as st
from google import genai
from google.genai import types
from duckduckgo_search import DDGS
from PIL import Image
from io import BytesIO
import io
import contextlib
import time
import datetime

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Cnclime v100 | Ultra AI", page_icon="🚀", layout="wide")

# --- ÖZEL MODERN ARAYÜZ TASARIMI ---
st.markdown("<style>.stChatMessage {border-radius: 14px; padding: 12px; margin-bottom: 10px; border: 1px solid rgba(128,128,128,0.2);} .stButton>button {border-radius: 10px; font-weight: bold;}</style>", unsafe_allow_html=True)

# --- ARAÇLAR (TOOLS) ---
def internette_ara(sorgu: str) -> str:
    """Güncel haberler, hava durumu, maç skorları veya bilinmeyen konularda canlı web araması yapar."""
    try:
        sonuclar = DDGS().text(sorgu, region="tr-tr", max_results=5)
        if not sonuclar:
            return "İnternette bu konuyla ilgili net bir sonuç bulunamadı."
        metin = ""
        for s in sonuclar:
            metin += f"Başlık: {s['title']}\nİçerik: {s['body']}\nKaynak: {s['href']}\n---\n"
        return metin
    except Exception as e:
        return f"İnternet araması sırasında hata: {e}"

def guncel_tarih_saat() -> str:
    """Şu anki güncel tarih ve saati döndürür."""
    simdi = datetime.datetime.now()
    return simdi.strftime("%d.%m.%Y %H:%M:%S")

# --- BELLEK YÖNETİMİ ---
if 'user' not in st.session_state:
    st.session_state.user = ""
if 'api_key' not in st.session_state:
    st.session_state.api_key = ""
if 'mesajlar' not in st.session_state:
    st.session_state.mesajlar = []
if 'kisilik' not in st.session_state:
    st.session_state.kisilik = "Samimi & Zeki Asistan"
if 'hizli_soru' not in st.session_state:
    st.session_state.hizli_soru = ""

# --- GİRİŞ EKRANI ---
if st.session_state.user == "":
    st.title("🚀 Cnclime v100 — Ultra Yapay Zeka Platformu")
    st.markdown("##### Sohbet Hafızası • Görsel & Dosya Analizi • Canlı Web Araştırması • Yapay Zeka Çizim • Kod Çalıştırıcı")
    st.divider()
    
    c1, c2 = st.columns([2, 1])
    with c1:
        name = st.text_input("Adın nedir şef?", placeholder="Örn: Mehmet Emin")
        varsayilan_key = ""
        try:
            if "GEMINI_API_KEY" in st.secrets:
                varsayilan_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            varsayilan_key = ""
            
        api_input = st.text_input(
            "Gemini API Anahtarı (Tüm Ultra özellikler için):", 
            value=varsayilan_key,
            type="password",
            help="Google AI Studio'dan ücretsiz alabilirsin. Boş bırakırsan Canlı Web Arama modu açılır."
        )
        kisilik_sec = st.selectbox("Asistan Karakteri Seç:", [
            "Samimi & Zeki Asistan",
            "Profesyonel Yazılım Mühendisi",
            "Eğlenceli & Esprili Kanka",
            "Akademik Araştırmacı & Öğretmen"
        ])
        if st.button("Sistemi Ateşle 🔥", use_container_width=True):
            if name.strip():
                st.session_state.user = name.strip().title()
                st.session_state.api_key = api_input.strip()
                st.session_state.kisilik = kisilik_sec
                st.balloons()
                st.rerun()
            else:
                st.warning("Lütfen önce adını gir şef!")
    with c2:
        st.info("**v100 Yenilikleri:**\n- 📸 Fotoğraf & Dosya Yorumlama\n- 🌐 Otomatik Canlı Web Arama\n- 💻 Python Kod Çalıştırma Motoru\n- 🎨 Imagen 3 Görsel Üretimi\n- 📥 Sohbeti Dosya Olarak İndirme")
    st.stop()

u_name = st.session_state.user
u_api = st.session_state.api_key
u_kisilik = st.session_state.kisilik

# --- YAN MENÜ (KONTROL MERKEZİ) ---
with st.sidebar:
    st.title("🚀 Cnclime v100")
    st.caption(f"Kullanıcı: **{u_name}** | Mod: *{u_kisilik}*")
    
    if u_api:
        st.success("🧠 Çekirdek: **Gemini 2.5 Flash Ultra**")
    else:
        st.warning("🌐 Çekirdek: **Web Arama Motoru**")
        
    st.divider()
    mod = st.radio("Modül Seçin:", [
        "💬 Ultra Sohbet & Dosya Analizi", 
        "🎨 Yapay Zeka Sanat Stüdyosu", 
        "💻 Canlı Python Kod Laboratuvarı",
        "🌐 Derin Web Araştırmacısı",
        "👥 Cnclime Elite Ekibi"
    ])
    
    st.divider()
    if st.session_state.mesajlar:
        sohbet_metni = f"Cnclime v100 Sohbet Kaydı - Kullanıcı: {u_name}\n" + "="*40 + "\n\n"
        for m in st.session_state.mesajlar:
            kim = u_name if m["rol"] == "user" else "Cnclime AI"
            sohbet_metni += f"[{kim}]:\n{m['icerik']}\n\n"
        st.download_button("📥 Sohbeti İndir (.txt)", data=sohbet_metni, file_name="cnclime_sohbet.txt", use_container_width=True)

    if st.button("Yeni Sohbet ➕", use_container_width=True):
        st.session_state.mesajlar = []
        st.rerun()
    if st.button("Çıkış Yap 🚪", use_container_width=True):
        st.session_state.user = ""
        st.session_state.mesajlar = []
        st.rerun()

# --- MOD 1: ULTRA SOHBET + FOTOĞRAF/DOSYA ANALİZİ ---
if mod == "💬 Ultra Sohbet & Dosya Analizi":
    st.subheader(f"💬 Hoş geldin {u_name}! Sor, fotoğraf yükle veya dosya analiz ettir.")
    
    with st.expander("📎 Fotoğraf veya Metin/Kod Dosyası Ekle (İsteğe Bağlı)"):
        yuklenen_dosya = st.file_uploader("Bir görsel (PNG, JPG) veya kod/metin dosyası (TXT, PY, CSV) seç:", type=["png", "jpg", "jpeg", "txt", "py", "csv", "md"])

    for msg in st.session_state.mesajlar:
        with st.chat_message(msg["rol"]):
            st.markdown(msg["icerik"])

    if not st.session_state.mesajlar:
        b1, b2, b3 = st.columns(3)
        if b1.button("🌍 Bugün dünyada neler oldu?"):
            st.session_state.hizli_soru = "Bugün Türkiye ve dünyada öne çıkan en güncel haberleri araştırıp özetler misin?"
            st.rerun()
        if b2.button("🐍 Bana mini bir oyun kodu yaz"):
            st.session_state.hizli_soru = "Python ile terminalde oynanan çok eğlenceli, kısa bir macera oyunu kodu yaz."
            st.rerun()
        if b3.button("🧠 Beni şaşırtacak bir bilgi ver"):
            st.session_state.hizli_soru = "Bilim veya uzay hakkında az bilinen, zihin açıcı 3 ilginç gerçek anlat."
            st.rerun()

    u_input = st.chat_input("Mesajını yaz şef...")
    if st.session_state.hizli_soru:
        u_input = st.session_state.hizli_soru
        st.session_state.hizli_soru = ""

    if u_input:
        ek_bilgi = ""
        yuklu_gorsel = None
        
        if yuklenen_dosya is not None:
            if yuklenen_dosya.type.startswith("image/"):
                yuklu_gorsel = Image.open(yuklenen_dosya)
                ek_bilgi = f" *(Görsel eklendi: {yuklenen_dosya.name})*"
            else:
                dosya_icerik = yuklenen_dosya.read().decode("utf-8", errors="ignore")
                ek_bilgi = f"\n\n📄 **Eklenen Dosya ({yuklenen_dosya.name}):**\n```\n{dosya_icerik[:4000]}\n```"

        tam_kullanici_mesaji = u_input + ek_bilgi
        st.session_state.mesajlar.append({"rol": "user", "icerik": tam_kullanici_mesaji})
        
        with st.chat_message("user"):
            st.markdown(tam_kullanici_mesaji)
            if yuklu_gorsel:
                st.image(yuklu_gorsel, width=300)

        with st.chat_message("assistant"):
            if u_api:
                try:
                    client = genai.Client(api_key=u_api)
                    sistem_talimati = (
                        f"Senin adın Cnclime v100. Kullanıcının adı {u_name}. "
                        f"Benimseyeceğin kişilik tarzı: {u_kisilik}. "
                        "Asla ezber/kalıp cevap verme. Konuşma geçmişini hatırla. "
                        "Güncel olaylar, hava durumu, fiyatlar veya tarih/saat sorulursa mutlaka 'internette_ara' veya 'guncel_tarih_saat' araçlarını kullan. "
                        "Görsel veya dosya yüklendiyse detaylıca analiz et."
                    )

                    gecmis_icerikler = []
                    for m in st.session_state.mesajlar[:-1]:
                        rol_adi = "user" if m["rol"] == "user" else "model"
                        gecmis_icerikler.append(types.Content(role=rol_adi, parts=[types.Part.from_text(text=m["icerik"])]))

                    son_parcalar = [types.Part.from_text(text=tam_kullanici_mesaji)]
                    if yuklu_gorsel:
                        son_parcalar.append(yuklu_gorsel)
                    gecmis_icerikler.append(types.Content(role="user", parts=son_parcalar))

                    with st.spinner("Cnclime v100 düşünüyor ve kaynakları tarıyor..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=gecmis_icerikler,
                            config=types.GenerateContentConfig(
                                system_instruction=sistem_talimati,
                                tools=[internette_ara, guncel_tarih_saat],
                                temperature=0.7
                            )
                        )
                        tam_cevap = response.text

                    yer_tutucu = st.empty()
                    akan_metin = ""
                    for kelime in tam_cevap.split(" "):
                        akan_metin += kelime + " "
                        yer_tutucu.markdown(akan_metin + "▌")
                        time.sleep(0.015)
                    yer_tutucu.markdown(tam_cevap)
                    st.session_state.mesajlar.append({"rol": "assistant", "icerik": tam_cevap})

                except Exception as e:
                    hata_msg = f"Sistem hatası şef: `{e}`"
                    st.error(hata_msg)
                    st.session_state.mesajlar.append({"rol": "assistant", "icerik": hata_msg})
            else:
                with st.spinner("Canlı web araması yapılıyor..."):
                    sonuc = internette_ara(u_input)
