import streamlit as st
from duckduckgo_search import DDGS
import io
import contextlib
import time
import datetime
import urllib.parse

st.set_page_config(page_title="Cnclime v101 | Anahtarsiz Ultra AI", page_icon="🚀", layout="wide")

st.markdown("<style>.stChatMessage {border-radius: 14px; padding: 12px; margin-bottom: 10px; border: 1px solid rgba(128,128,128,0.2);} .stButton>button {border-radius: 10px; font-weight: bold;}</style>", unsafe_allow_html=True)

def internette_ara(sorgu: str) -> str:
    try:
        sonuclar = DDGS().text(sorgu, region="tr-tr", max_results=4)
        if not sonuclar:
            return ""
        metin = ""
        for s in sonuclar:
            metin += f"- **{s['title']}**: {s['body']} ([Kaynak]({s['href']}))\n"
        return metin
    except Exception:
        return ""

def akilli_cevap_uret(soru: str, kullanici: str, kisilik: str) -> str:
    simdi = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    guncel_kelimeler = ["haber", "hava", "dolar", "euro", "altın", "maç", "skor", "kimdir", "nedir", "kaç", "fiyat", "bugün", "son dakika", "araştır"]
    web_bilgisi = ""
    if any(k in soru.lower() for k in guncel_kelimeler) or len(soru.split()) > 3:
        web_bilgisi = internette_ara(soru)

    sistem_mesaji = (
        f"Senin adin Cnclime v101. Kullanicinin adi {kullanici}. Su anki tarih/saat: {simdi}. "
        f"Karakter tarzin: {kisilik}. "
        "Asla ezber/kalip cevap verme. Samimi, zeki ve Turkce konus. Ara sira 'sef' diye hitap et. "
        "Eger asagida canli internet arama sonuclari verilmisse, bu guncel bilgileri kullanarak net ve dogru cevap ver."
    )

    tam_istek = f"{sistem_mesaji}\n\n"
    if web_bilgisi:
        tam_istek += f"Canli Internet Arastirma Sonuclari:\n{web_bilgisi}\n\n"
    tam_istek += f"Kullanici ({kullanici}): {soru}"

    try:
        yanit = DDGS().chat(tam_istek, model="gpt-4o-mini")
        if yanit:
            return yanit
    except Exception:
        pass

    if web_bilgisi:
        return f"🔍 **{kullanici}**, senin icin interneti canli taradim ve sunlari buldum:\n\n{web_bilgisi}"

    yedek_ara = internette_ara(soru)
    if yedek_ara:
        return f"🔍 **{kullanici}**, internet arastirmamda su bilgilere ulastim:\n\n{yedek_ara}"

    return f"Selam {kullanici} sef! Su an baglanti biraz yogun ama seninle konusmak harika. Sorunu biraz daha detayli yazar misin?"

if 'user' not in st.session_state:
    st.session_state.user = ""
if 'mesajlar' not in st.session_state:
    st.session_state.mesajlar = []
if 'kisilik' not in st.session_state:
    st.session_state.kisilik = "Samimi & Zeki Asistan"
if 'hizli_soru' not in st.session_state:
    st.session_state.hizli_soru = ""

if st.session_state.user == "":
    st.title("🚀 Cnclime v101 — Tamamen Ucretsiz Yapay Zeka")
    st.markdown("##### API Anahtari Yok • Yas Siniri Yok • Canli Internet Arastirmasi • Yapay Zeka Cizim • Kod Laboratuvari")
    st.divider()

    c1, c2 = st.columns([2, 1])
    with c1:
        name = st.text_input("Adin nedir sef?", placeholder="Orn: Mehmet Emin")
        kisilik_sec = st.selectbox("Asistan Karakteri Sec:", [
            "Samimi & Zeki Asistan",
            "Profesyonel Yazilim Muhendisi",
            "Eglenceli & Esprili Kanka",
            "Akademik Arastirmaci & Ogretmen"
        ])
        if st.button("Sistemi Atesle 🔥", use_container_width=True):
            if name.strip():
                st.session_state.user = name.strip().title()
                st.session_state.kisilik = kisilik_sec
                st.balloons()
                st.rerun()
            else:
                st.warning("Lutfen once adini gir sef!")
    with c2:
        st.success("**%100 Ucretsiz & Anahtarsiz:**\n- 💬 Akilli Sohbet Motoru\n- 🌐 Canli Web Arastirmasi\n- 🎨 Ucretsiz AI Gorsel Cizimi\n- 💻 Python Kod Calistirici\n- 📥 Sohbet Indirme")
    st.stop()

u_name = st.session_state.user
u_kisilik = st.session_state.kisilik

with st.sidebar:
    st.title("🚀 Cnclime v101")
    st.caption(f"Kullanici: **{u_name}**")
    st.success("⚡ Durum: **Anahtarsiz Aktif**")
    st.caption(f"Karakter: *{u_kisilik}*")

    st.divider()
    mod = st.radio("Modul Secin:", [
        "💬 Akilli Sohbet & Arastirma",
        "🎨 Ucretsiz AI Gorsel Studyosu",
        "💻 Canli Python Kod Laboratuvari",
        "🌐 Derin Web Arastirmacisi",
        "👥 Cnclime Elite Ekibi"
    ])

    st.divider()
    if st.session_state.mesajlar:
        sohbet_metni = f"Cnclime v101 Sohbet Kaydi - Kullanici: {u_name}\n" + "=" * 40 + "\n\n"
        for m in st.session_state.mesajlar:
            kim = u_name if m["rol"] == "user" else "Cnclime AI"
            sohbet_metni += f"[{kim}]:\n{m['icerik']}\n\n"
        st.download_button("📥 Sohbeti Indir (.txt)", data=sohbet_metni, file_name="cnclime_sohbet.txt", use_container_width=True)

    if st.button("Yeni Sohbet ➕", use_container_width=True):
        st.session_state.mesajlar = []
        st.rerun()
    if st.button("Cikis Yap 🚪", use_container_width=True):
        st.session_state.user = ""
        st.session_state.mesajlar = []
        st.rerun()

if mod == "💬 Akilli Sohbet & Arastirma":
    st.subheader(f"💬 Hos geldin {u_name}! Sor, arastirayim ve sohbet edelim.")

    for msg in st.session_state.mesajlar:
        with st.chat_message(msg["rol"]):
            st.markdown(msg["icerik"])

    if not st.session_state.mesajlar:
        b1, b2, b3 = st.columns(3)
        if b1.button("🌍 Bugun dunyada neler oldu?"):
            st.session_state.hizli_soru = "Bugun Turkiye ve dunyada one cikan guncel haberleri arastirip ozetler misin?"
            st.rerun()
        if b2.button("🐍 Bana mini bir oyun kodu yaz"):
            st.session_state.hizli_soru = "Python ile terminalde oynanan cok eglenceli, kisa bir sayi tahmin veya macera oyunu kodu yaz."
            st.rerun()
        if b3.button("🧠 Beni sasirtacak bir bilgi ver"):
            st.session_state.hizli_soru = "Uzay veya teknoloji hakkinda az bilinen 3 ilginc gercek anlat."
            st.rerun()

    u_input = st.chat_input("Mesajini yaz sef...")
    if st.session_state.hizli_soru:
        u_input = st.session_state.hizli_soru
        st.session_state.hizli_soru = ""

    if u_input:
        st.session_state.mesajlar.append({"rol": "user", "icerik": u_input})
        with st.chat_message("user"):
            st.markdown(u_input)

        with st.chat_message("assistant"):
            with st.spinner("Dusunuyorum ve interneti tariyorum..."):
                tam_cevap = akilli_cevap_uret(u_input, u_name, u_kisilik)

            yer_tutucu = st.empty()
            akan_metin = ""
            for kelime in tam_cevap.split(" "):
                akan_metin += kelime + " "
                yer_tutucu.markdown(akan_metin + "▌")
                time.sleep(0.015)
            yer_tutucu.markdown(tam_cevap)
            st.session_state.mesajlar.append({"rol": "assistant", "icerik": tam_cevap})

elif mod == "🎨 Ucretsiz AI Gorsel Studyosu":
    st.subheader("🎨 Ucretsiz Yapay Zeka Gorsel Studyosu")
    st.write(f"Hayalindeki sahneyi tarif et {u_name}, sifirdan cizeyim! (Ingilizce yazarsan daha super cizer)")

    tarif = st.text_input("Gorsel tarifi:", placeholder="Orn: futuristic cat flying over Istanbul at night, cyberpunk style")

    if st.button("Gorseli Uret ✨", use_container_width=True):
        if not tarif.strip():
            st.warning("Once ne cizmemi istedigini yazmalisin sef!")
        else:
            with st.spinner("Yapay zeka ciziyor, birkac saniye bekle..."):
                kodlu_tarif = urllib.parse.quote(tarif.strip())
                gorsel_url = f"https://pollinations.ai{kodlu_tarif}?width=1024&height=576&nologo=true"
                st.image(gorsel_url, caption=f"Cnclime Sanat Studyosu: {tarif}", use_container_width=True)
                st.success("Cizim tamamlandi sef! Sag tiklayip kaydedebilirsin.")

elif mod == "💻 Canli Python Kod Laboratuvari":
    st.subheader("💻 Canli Python Kod Laboratuvari")
    st.write(f"Burada dogrudan Python kodu yazip calistirabilirsin {u_name}!")

    ornek_kod = "for i in range(1, 6):\n    print(f'{i}. adim: Cnclime v101 tam gucle calisiyor! 🚀')"
    kod_alani = st.text_area("Python Kodun:", value=ornek_kod, height=180)

    if st.button("▶️ Kodu Calistir", use_container_width=True):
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
            st.success("Kod basariyla calisti!")
            st.code(sonuc_metni if sonuc_metni else "(Cikti uretilmedi)", language="text")
        except Exception as e:
            st.error(f"Kodda hata var sef: {e}")

elif mod == "🌐 Derin Web Arastirmacisi":
    st.subheader("🌐 Canli Internet & Haber Arastirmacisi")
    konu = st.text_input("Arastirmak istedigin konu nedir?", placeholder="Orn: Yapay zeka alanindaki son gelismeler")
    if st.button("Interneti Tara 🔍"):
        if konu.strip():
            with st.spinner("Web kaynaklari taraniyor..."):
                ham_veri = internette_ara(konu)
                if ham_veri:
                    st.markdown(ham_veri)
                else:
                    st.warning("Bu konuda sonuc bulunamadi sef.")

elif mod == "👥 Cnclime Elite Ekibi":
    st.subheader("🚀 Cnclime Elite Team — v101")
    st.success("🌟 **Gelecegi Kodlayan Ekip**")
