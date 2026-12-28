import streamlit as st
from google import genai
from duckduckgo_search import DDGS
import time

# --- SİSTEM AYARLARI ---
st.set_page_config(page_title="Cnclime v52 | Canlı Zeka", page_icon="🧠", layout="wide")

# --- BELLEK SİSTEMİ ---
if 'user' not in st.session_state:
    st.session_state.user = ""
if 'mesajlar' not in st.session_state:
    st.session_state.mesajlar = []

# --- GİRİŞ EKRANI ---
if st.session_state.user == "":
    st.title("🤖 Selam! Ben Cnclime v52. 🧠")
    st.markdown("### Artık ezber cevap yok; her şeyi canlı araştırıp konuşuyorum!")
    
    name = st.text_input("İsmini bağışlar mısın şef?", placeholder="Buraya yaz...")
    api_key = st.text_input("Gemini API Anahtarın (Boş bırakırsan İnternet Araması kullanır):", type="password")
    
    if st.button("Sistemi Başlat 🚀"):
        if name:
            st.session_state.user = name.title()
            st.session_state.api_key = api_key.strip()
            st.rerun()
    st.stop()

u_name = st.session_state.user
api_key = st.session_state.get("api_key", "")

# --- YAN MENÜ ---
with st.sidebar:
    st.title(f"👋 {u_name}")
    st.info("Mod: **Canlı Araştırma & Yapay Zeka**")
    if st.button("Sohbeti Temizle 🗑️"):
        st.session_state.mesajlar = []
        st.rerun()
    if st.button("Çıkış Yap"):
        st.session_state.user = ""
        st.session_state.mesajlar = []
        st.rerun()

# --- ANA SOHBET EKRANI ---
st.title(f"🧠 Cnclime Canlı Asistan")
st.caption("Hazır cevap yok. Ne sorarsan o an düşünür veya internetten araştırırım.")

# Geçmiş mesajları ekrana yazdır
for mesaj in st.session_state.mesajlar:
    with st.chat_message(mesaj["rol"]):
        st.markdown(mesaj["icerik"])

# Kullanıcıdan yeni mesaj al
u_input = st.chat_input(f"Sor bakalım {u_name}, ne merak ediyorsun?")

if u_input:
    # 1. Kullanıcının mesajını ekrana ve hafızaya ekle
    st.session_state.mesajlar.append({"rol": "user", "icerik": u_input})
    with st.chat_message("user"):
        st.markdown(u_input)

    # 2. Canlı cevap üret (Hazır kalıp yok!)
    with st.chat_message("assistant"):
        with st.spinner("Araştırıyorum ve düşünüyorum..."):
            cevap = ""
            
            # YÖNTEM A: Gemini API Anahtarı girildiyse gerçek yapay zeka konuşur
            if api_key:
                try:
                    client = genai.Client(api_key=api_key)
                    sistem_talimati = (
                        f"Senin adın Cnclime. Kullanıcının adı {u_name}. "
                        "Samimi, zeki, 'şef' diye hitap eden ama asla ezber/kalıp cevap vermeyen bir asistansın. "
                        "Güncel bilgileri ve soruları mantıklıca araştırıp açıklayarak cevap ver."
                    )
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=f"{sistem_talimati}\n\nKullanıcı ({u_name}): {u_input}"
                    )
                    cevap = response.text
                except Exception as e:
                    cevap = f"Yapay zeka bağlantısında bir sorun çıktı şef: {e}"
            
            # YÖNTEM B: API Anahtarı yoksa doğrudan internette (DuckDuckGo) canlı araştırma yapar
            else:
                try:
                    sonuclar = DDGS().text(u_input, region="tr-tr", max_results=3)
                    if sonuclar:
                        cevap = f"Şef **{u_name}**, senin için interneti taradım ve şunları buldum:\n\n"
                        for s in sonuclar:
                            cevap += f"* **{s['title']}**: {s['body']}\n\n"
                    else:
                        cevap = f"Valla {u_name}, internette bununla ilgili net bir bilgi bulamadım. Biraz daha farklı sorar mısın?"
                except Exception as e:
                    cevap = f"İnternet araması sırasında bağlantı hatası oldu şef: {e}"

            st.markdown(cevap)
            st.session_state.mesajlar.append({"rol": "assistant", "icerik": cevap})

