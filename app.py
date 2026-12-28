import streamlit as st
from duckduckgo_search import DDGS
import io
import contextlib
import time
import datetime
import urllib.parse

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Cnclime v101 | Anahtarsız Ultra AI", page_icon="🚀", layout="wide")

# --- ÖZEL MODERN ARAYÜZ TASARIMI ---
st.markdown("<style>.stChatMessage {border-radius: 14px; padding: 12px; margin-bottom: 10px; border: 1px solid rgba(128,128,128,0.2);} .stButton>button {border-radius: 10px; font-weight: bold;}</style>", unsafe_allow_html=True)

# --- CANLI WEB ARAŞTIRMA MOTORU ---
def internette_ara(sorgu: str) -> str:
    try:
        sonuclar = DDGS().text(sorgu, region="tr-tr", max_results=4)
        if not sonuclar:
            return ""
        metin = ""
        for s in sonuclar:
            metin += f"* **{s['title']}**: {s['body']} ([Kaynak]({s['href']}))\n"
        return metin
    except Exception:
        return ""

# --- ANAHTARSIZ YAPAY ZEKA & ARAŞTIRMA BEYNİ ---
def akilli_cevap_uret(soru: str, kullanici: str, kisilik: str) -> str:
    simdi = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    
    guncel_kelimeler = ["haber", "hava", "dolar", "euro", "altın", "maç", "skor", "kimdir", "nedir", "kaç", "fiyat", "bugün", "son dakika", "araştır"]
    web_bilgisi = ""
    if any(k in soru.lower() for k in guncel_kelimeler) or len(soru.split()) > 3:
        web_bilgisi = internette_ara(soru)

    sistem_mesaji = (
        f"Senin adın Cnclime v101. Kullanıcının adı {kullanici}. Şu anki tarih/saat: {simdi}. "
        f"Karakter tarzın: {kisilik}. "
        "Asla ezber/kalıp cevap verme. Samimi, zeki ve Türkçe konuş. Ara sıra 'şef' diye hitap et. "
        "Eğer aşağıda canlı internet arama sonuçları verilmişse, bu güncel bilgileri kullanarak net ve doğru cevap ver."
    )

    tam_istek = f"{sistem_mesaji}\n\n"
    if web_bilgisi:
        tam_istek += f"Canlı İnternet Araştırma Sonuçları:\n{web_bilgisi}\n\n"
    tam_istek += f"Kullanıcı ({kullanici}): {soru}"

    try:
        yanit = DDGS().chat(tam_istek, model="gpt-4o-mini")
        if yanit:
            return yanit
    except Exception:
        pass

    if web_bilgisi:
        return f"🔍 **{kullanici}**, senin için interneti canlı taradım ve şunları buldum:\n\n{web_bilgisi}"
    
    yedek_ara = internette_ara(soru)
    if yedek_ara:
        return f"🔍 **{kullanici}**, internet araştırmamda şu bilgilere ulaştım:\n\n{yedek_ara}"
    
    return f"Selam {kullanici} şef! Şu an bağlantı biraz yoğun ama seninle konuşmak harika. Sorunu biraz daha detaylı yazar mısın?"

# --- BELLEK YÖNETİMİ ---
if 'user' not in st.session_state:
    st.session_state.user = ""
if 'mesajlar' not in st.session_state:
    st.session_state.mesajlar = []
if 'kisilik' not in st.session_state:
    st.session_state.kisilik = "Samimi & Zeki Asistan"
if 'hizli_soru' not in st.session_state:
    st.session_state.hizli_soru = ""

# --- GİRİŞ EKRANI ---
if st.session_state.user == "":
    st.title("🚀 Cnclime v101 — Tamamen Ücretsiz Yapay Zeka")
    st.markdown("##### API Anahtarı Yok • Yaş Sınırı Yok • Canlı İnternet Araştırması • Yapay Zeka Çizim • Kod Laboratuvarı")
    st.divider()
    
    c1, c2 = st.columns([2, 1])
    with c1:
        name = st.text_input("Adın nedir şef?", placeholder="Örn: Mehmet Emin")
        kisilik_sec = st.selectbox("Asistan Karakteri Seç:", [
            "Samimi & Zeki Asistan",
            "Profesyonel Yazılım Mühendisi",
            "Eğlenceli & Esprili Kanka",
            "Akademik Araştırmacı & Öğretmen"
        ])
        if st.button("Sistemi Ateşle 🔥", use_container_width=True):
            if name.strip():
                st.session_state.user = name.strip().title()
                st.session_state.kisilik = kisilik_sec
                st.balloons()
                st.rerun()
            else:
                st.warning("Lütfen önce adını gir şef!")
    with c2:
        st.success("**%100 Ücretsiz & Anahtarsız:**\n- 💬 Akıllı Sohbet Motoru\n- 🌐 Canlı Web Araştırması\n- 🎨 Ücretsiz AI Görsel Çizimi\n- 💻 Python Kod Çalıştırıcı\n- 📥 Sohbet İndirme")
    st.stop()

u_name = st.session_state.user
u_kisilik = st.session_state.kisilik

# --- YAN MENÜ ---
with st.sidebar:
    st.title("🚀 Cnclime v101")
    st.caption(f"Kullanıcı: **{u_name}**")
    st.success("⚡ Durum: **Anahtarsız Aktif**")
    st.caption(f"Karakter: *{u_kisilik}*")
        
    st.divider()
    mod = st.radio("Modül Seçin:", [
        "💬 Akıllı Sohbet & Araştırma", 
        "🎨 Ücretsiz AI Görsel Stüdyosu", 
        "💻 Canlı Python Kod Laboratuvarı",
        "🌐 Derin Web Araştırmacısı",
        "👥 Cnclime Elite Ekibi"
    ])
    
    st.divider()
    if st.session_state.mesajlar:
        sohbet_metni = f"Cnclime v101 Sohbet Kaydı - Kullanıcı: {u_name}\n" + "="*40 + "\n\n"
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

# --- MOD 1: AKILLI SOHBET & CANLI ARAŞTIRMA ---
if mod == "💬 Akıllı Sohbet & Araştırma":
    st.subheader(f"💬 Hoş geldin {u_name}! Sor, araştırayım ve sohbet edelim.")

    for msg in st.session_state.mesajlar:
        with st.chat_message(msg["rol"]):
            st.markdown(msg["icerik"])

    if not st.session_state.mesajlar:
        b1, b2, b3 = st.columns(3)
        if b1.button("🌍 Bugün dünyada neler oldu?"):
            st.session_state.hizli_soru = "Bugün Türkiye ve dünyada öne çıkan güncel haberleri araştırıp özetler misin?"
            st.rerun()
        if b2.button("🐍 Bana mini bir oyun kodu yaz"):
            st.session_state.hizli_soru = "Python ile terminalde oynanan çok eğlenceli, kısa bir sayı tahmin veya macera oyunu kodu yaz."
            st.rerun()
        if b3.button("🧠 Beni şaşırtacak bir bilgi ver"):
            st.session_state.hizli_soru = "Uzay veya teknoloji hakkında az bilinen 3 ilginç gerçek anlat."
            st.rerun()

    u_input = st.chat_input("Mesajını yaz şef...")
    if st.session_state.hizli_soru:
        u_input = st.session_state.hizli_soru
        st.session_state.hizli_soru = ""

    if u_input:
        st.session_state.mesajlar.append({"rol": "user", "icerik": u_input})
        with st.chat_message("user"):
            st.markdown(u_input)

        with st.chat_message("assistant"):
            with st.spinner("Düşünüyorum ve interneti tarıyorum..."):
                tam_cevap = akilli_cevap_uret(u_input, u_name, u_kisilik)

            yer_tutucu = st.empty()
            akan_metin = ""
            for kelime in tam_cevap.split(" "):
                akan_metin += kelime + " "
                yer_tutucu.markdown(akan_metin + "▌")
                time.sleep(0.015)
            yer_tutucu.markdown(tam_cevap)
            st.session_state.mesajlar.append({"rol": "assistant", "icerik": tam_cevap})

# --- MOD 2: ÜCRETSİZ AI GÖRSEL STÜDYOSU ---
elif mod == "🎨 Ücretsiz AI Görsel Stüdyosu":
    st.subheader("🎨 Ücretsiz Yapay Zeka Görsel Stüdyosu")
    st.write(f"Hayalindeki sahneyi tarif et {u_name}, sıfırdan çizeyim! (İngilizce yazarsan daha süper çizer)")
    
    tarif = st.text_input("Görsel tarifi:", placeholder="Örn: futuristic cat flying over Istanbul at night, cyberpunk style")

    if st.button("Görseli Üret ✨", use_container_width=True):
        if not tarif.strip():
            st.warning("Önce ne çizmemi istediğini yazmalısın şef!")
        else:
            with st.spinner("Yapay zeka çiziyor, birkaç saniye bekle..."):
                kodlu_tarif = urllib.parse.quote(tarif.strip())
                gorsel_url = f"https://pollinations.ai{kodlu_tarif}?width=1024&height=576&nologo=true"
                st.image(gorsel_url, caption=f"Cnclime Sanat Stüdyosu: {tarif}", use_container_width=True)
                st.success("Çizim tamamlandı şef! Sağ tıklayıp kaydedebilirsin.")

# --- MOD 3: CANLI PYTHON KOD LABORATUVARI ---
elif mod == "💻 Canlı Python Kod Laboratuvarı":
    st.subheader("💻 Canlı Python Kod Laboratuvarı")
    st.write(f"Burada doğrudan Python kodu yazıp çalıştırabilirsin {u_name}!")
    
    ornek_kod = "for i in range(1, 6):\n    print(f'{i}. adım: Cnclime v101 tam güçle çalışıyor! 🚀')"
    kod_alani = st.text_area("Python Kodun:", value=ornek_kod, height=180)
    
    if st.button("▶️ Kodu Çalıştır", use_container_width=True):
        cikti = io.StringIO()
        try:
            guvenli_ortam = {
                "__builtins__": {
                    "print": print, "range": range, "len": len, "sum": sum,
                    "min": min, "max": max, "abs": abs, "round": round,
                    "sorted": sorted, "list": list, "dict": dict,
                    "str": str, "int": int, "float": float
                }
            }
            with contextlib.redirect_stdout(cikti):
                exec(kod_alani, guvenli_ortam)
            sonuc_metni = cikti.getvalue()
            st.success("Kod başarıyla çalıştı!")
            st.code(sonuc_metni if sonuc_metni else "(Çıktı üretilmedi)", language="text")
        except Exception as e:
            st.error(f"Kodda hata var şef: {e}")

# --- MOD 4: DERİN WEB ARAŞTIRMACISI ---
elif mod == "🌐 Derin Web Araştırmacısı":
    st.subheader("🌐 Canlı İnternet & Haber Araştırmacısı")
    konu = st.text_input("Araştırmak istediğin konu nedir?", placeholder="Örn: Yapay zeka alanındaki son gelişmeler")
    if st.button("İnterneti Tara 🔍"):
        if konu.strip():
            with st.spinner("Web kaynakları taranıyor..."):
                ham_veri = internette_ara(konu)
