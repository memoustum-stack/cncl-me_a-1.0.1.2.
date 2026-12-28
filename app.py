import streamlit as st
from google import genai
from google.genai import types
from duckduckgo_search import DDGS
from PIL import Image
from io import BytesIO
import time

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Cnclime v60 | Pro AI", page_icon="✨", layout="wide")

# --- ÖZEL TASARIM (Modern Görünüm) ---
st.markdown("""
<style>
    .stChatMessage {border-radius: 12px; padding: 10px; margin-bottom: 8px;}
    .stButton>button {border-radius: 8px; font-weight: bold;}
</style>
""", unsafe_allow_html=True)

# --- CANLI WEB ARAŞTIRMA ARACI (AI'ın kullanacağı araç) ---
def internette_ara(sorgu: str) -> str:
    """Güncel haberler, hava durumu, fiyatlar veya bilinmeyen konular için internette canlı arama yapar."""
    try:
        sonuclar = DDGS().text(sorgu, region="tr-tr", max_results=4)
        if not sonuclar:
            return "İnternette bu konuyla ilgili güncel bir sonuç bulunamadı."
        metin = ""
        for s in sonuclar:
            metin += f"Kaynak: {s['title']}\nÖzet: {s['body']}\nLink: {s['href']}\n---\n"
        return metin
    except Exception as e:
        return f"Arama sırasında hata oluştu: {e}"

# --- BELLEK YÖNETİMİ ---
if 'user' not in st.session_state:
    st.session_state.user = ""
if 'api_key' not in st.session_state:
    st.session_state.api_key = ""
if 'mesajlar' not in st.session_state:
    st.session_state.mesajlar = []

# --- GİRİŞ EKRANI ---
if st.session_state.user == "":
    st.title("✨ Cnclime v60 — Yeni Nesil Yapay Zeka Asistanı")
    st.markdown("##### Sohbeti hatırlar, interneti canlı araştırır, kod yazar ve hayalindeki görselleri çizer.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        name = st.text_input("Adın nedir şef?", placeholder="Örn: Mehmet")
        # Streamlit Cloud Secrets varsa otomatik çeker, yoksa kullanıcıdan ister
        varsayilan_key = st.secrets.get("GEMINI_API_KEY", "") if "GEMINI_API_KEY" in st.secrets else ""
        api_input = st.text_input(
            "Gemini API Anahtarı (Tam yapay zeka gücü için):", 
            value=varsayilan_key,
            type="password",
            help="Google AI Studio'dan ücretsiz alabilirsin. Boş bırakırsan sadece Web Arama modu çalışır."
        )
        if st.button("Asistanı Başlat 🚀", use_container_width=True):
            if name.strip():
                st.session_state.user = name.strip().title()
                st.session_state.api_key = api_input.strip()
                st.rerun()
            else:
                st.warning("Lütfen önce adını yaz şef!")
    st.stop()

u_name = st.session_state.user
u_api = st.session_state.api_key

# --- YAN MENÜ ---
with st.sidebar:
    st.title(f"✨ Cnclime v60")
    st.caption(f"Aktif Kullanıcı: **{u_name}**")
    
    if u_api:
        st.success("🧠 Beyin: **Gemini 2.5 Flash (Aktif)**")
    else:
        st.warning("🌐 Beyin: **Sadece Canlı Web Arama**")
        
    st.divider()
    mod = st.radio("Çalışma Modu Seç:", [
        "💬 Akıllı Asistan (Sohbet + Araştırma)", 
        "🎨 Yapay Zeka Görsel Stüdyosu", 
        "👥 Geliştirici Ekip"
    ])
    
    st.divider()
    if st.button("Yeni Sohbet Başlat ➕", use_container_width=True):
        st.session_state.mesajlar = []
        st.rerun()
    if st.button("Oturumu Kapat 🚪", use_container_width=True):
        st.session_state.user = ""
        st.session_state.mesajlar = []
        st.rerun()

# --- MOD 1: AKILLI ASİSTAN (SOHBET + HAFIZA + CANLI ARAŞTIRMA) ---
if mod == "💬 Akıllı Asistan (Sohbet + Araştırma)":
    st.subheader(f"Merhaba {u_name}, bugün birlikte ne geliştirelim?")
    
    # Geçmiş mesajları ekrana bas
    for msg in st.session_state.mesajlar:
        with st.chat_message(msg["rol"]):
            st.markdown(msg["icerik"])

    # Kullanıcı girişi
    u_input = st.chat_input("Herhangi bir şey sor, kod yazdır veya araştırma iste...")

    if u_input:
        # Kullanıcı mesajını ekle
        st.session_state.mesajlar.append({"rol": "user", "icerik": u_input})
        with st.chat_message("user"):
            st.markdown(u_input)

        # Asistan cevabı
        with st.chat_message("assistant"):
            # DURUM A: Gemini API Anahtarı varsa tam kapasite yapay zeka + otomatik internet araştırması
            if u_api:
                try:
                    client = genai.Client(api_key=u_api)
                    
                    sistem_talimati = f"""
                    Senin adın Cnclime. Kullanıcının adı {u_name}.
                    Tıpkı modern bir yapay zeka asistanı (Gemini gibi) davran:
                    1. Asla kalıp veya robotik cevaplar verme; her sohbete özel, zeki, net ve samimi ol. Ara sıra 'şef' diye hitap et.
                    2. Önceki mesajları hatırla ve konuşmanın bağlamını koru.
                    3. Güncel bir olay, hava durumu, spor skoru, fiyat veya bilmediğin bir bilgi sorulursa mutlaka 'internette_ara' aracını kullan.
                    4. Kod veya matematik sorulursa adım adım, anlaşılır ve hatasız açıkla.
                    """

                    # Sohbet geçmişini Gemini formatına dönüştür
                    gecmis_icerikler = []
                    for m in st.session_state.mesajlar:
                        rol_adi = "user" if m["rol"] == "user" else "model"
                        gecmis_icerikler.append(
                            types.Content(role=rol_adi, parts=[types.Part.from_text(text=m["icerik"])])
                        )

                    with st.spinner("Düşünüyorum ve gerekirse interneti tarıyorum..."):
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=gecmis_icerikler,
                            config=types.GenerateContentConfig(
                                system_instruction=sistem_talimati,
                                tools=[internette_ara], # Yapay zeka ihtiyaç duyduğunda kendi kendine Google/Web araması yapar!
                                temperature=0.7
                            )
                        )
                        tam_cevap = response.text

                    # Cevabı kelime kelime akıcı şekilde ekrana yazdır (Streaming efekti)
                    yer_tutucu = st.empty()
                    akan_metin = ""
                    for kelime in tam_cevap.split(" "):
                        akan_metin += kelime + " "
                        yer_tutucu.markdown(akan_metin + "▌")
                        time.sleep(0.02)
                    yer_tutucu.markdown(tam_cevap)

                    st.session_state.mesajlar.append({"rol": "assistant", "icerik": tam_cevap})

                except Exception as e:
                    hata_msg = f"Yapay zeka motorunda bir hata oluştu şef: `{e}`"
                    st.error(hata_msg)
                    st.session_state.mesajlar.append({"rol": "assistant", "icerik": hata_msg})

            # DURUM B: API Anahtarı girilmediyse doğrudan canlı Web araması yap
            else:
                with st.spinner("Canlı internet kaynakları taranıyor..."):
                    arama_sonucu = internette_ara(u_input)
                    cevap = f"🔍 **{u_name}**, API anahtarı girilmediği için doğrudan canlı internet taraması yaptım:\n\n{arama_sonucu}"
                    st.markdown(cevap)
                    st.session_state.mesajlar.append({"rol": "assistant", "icerik": cevap})

# --- MOD 2: YAPAY ZEKA GÖRSEL STÜDYOSU (GERÇEK ÇİZİM) ---
elif mod == "🎨 Yapay Zeka Görsel Stüdyosu":
    st.subheader("🎨 Hayal Et, Yapay Zeka Sıfırdan Çizsin")
    st.write(f"Ne çizmemi istersin {u_name}? Türkçe veya İngilizce detaylıca tarif edebilirsin.")
    
    gorsel_tarifi = st.text_input("Görsel tarifi (Örn: İstanbul boğazında uçan fütüristik bir kedi):", key="v60_img_prompt")
    
    if st.button("Görseli Oluştur ✨"):
        if not gorsel_tarifi.strip():
            st.warning("Lütfen ne çizmem gerektiğini yaz şef!")
        elif u_api:
            with st.spinner("Yapay zeka fırçasını konuşturuyor, lütfen bekle..."):
                try:
                    client = genai.Client(api_key=u_api)
                    # Önce Türkçe tarifi daha iyi çizim için İngilizceye çeviriyoruz
                    ceviri = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=f"Translate this image prompt to detailed English for an AI image generator, output ONLY the English prompt: {gorsel_tarifi}"
                    ).text.strip()

                    result = client.models.generate_images(
                        model="imagen-3.0-generate-002",
                        prompt=ceviri,
                        config=types.GenerateImagesConfig(
                            number_of_images=1,
                            aspect_ratio="16:9",
                            output_mime_type="image/jpeg"
                        )
                    )
                    for generated_image in result.generated_images:
                        image = Image.open(BytesIO(generated_image.image.image_bytes))
                        st.image(image, caption=f"Cnclime AI Çizimi: {gorsel_tarifi}", use_container_width=True)
                        st.success("Harika oldu şef! Sağ tıklayıp kaydedebilirsin.")
                except Exception as e:
                    st.error(f"Görsel oluşturulurken hata çıktı: {e}")
        else:
            st.info("Sıfırdan yapay zeka çizimi için giriş ekranında **Gemini API Anahtarı** girmelisin. Şimdilik stok görsel getiriliyor:")
            etiket = gorsel_tarifi.strip().replace(" ", ",")
            st.image(f"https://loremflickr.com{etiket}")

# --- MOD 3: GELİŞTİRİCİ EKİP ---
elif mod == "👥 Geliştirici Ekip":
    st.subheader("🚀 Cnclime Elite Team — v60")
    st.info("""
    * **👑 Mehmet Emin** — Proje Lideri & Mimar
    * **🔥 Emre Can** — Çekirdek Geliştirici
