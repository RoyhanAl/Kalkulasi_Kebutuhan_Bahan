import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu
from datetime import datetime
import json
import os
import time


# --- 0. PERSISTENCE & CSS/JS INJECTION ---
FILE_DATA = "data_resto.json"


def apply_custom_css():
    # KONSISTEN: Midnight Gold Theme
    color_gold = "#F2C94C"
    color_navy_deep = "#101820"
    color_navy_app = "#0e1117"
    color_text = "#ffffff"
    sound_url = "https://www.soundjay.com/buttons/sounds/button-16.mp3"
    
    st.markdown(f"""
        <style>
        
        /* 1. Konfigurasi Dasar */
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700;800&family=Orbitron:wght@500&display=swap');
        
        html, body, [data-testid="stAppViewContainer"] {{
            font-family: 'Montserrat', sans-serif;
            background-color: {color_navy_app};
            color: {color_text};}}


        /* 2. Judul Utama Clean */
        .main-header {{
            font-family: 'Montserrat', sans-serif;
            font-size: 42px;
            font-weight: 800;
            text-align: center;
            color: {color_gold};
            padding: 15px 0px;
            letter-spacing: 5px;
            text-transform: uppercase;}}
        
        .sub-header {{
            text-align: center; 
            color: {color_gold}; 
            font-size: 16px; 
            margin-top: -10px; 
            margin-bottom: 20px;}}

        .section-header {{
            font-family: 'Montserrat', sans-serif;
            font-size: 24px;
            font-weight: 700;
            color: {color_gold};
            letter-spacing: 1px;
            border-left: 4px solid {color_gold};
            padding-left: 10px;}}
            

        /* 3. Styling Elemen UI (Tabel, Metric, Tombol) */
        [data-testid="stMetricValue"] {{
            color: {color_gold} !important;
            font-family: 'Orbitron', sans-serif;}}
        
        .stButton>button {{
            background-color: {color_gold};
            color: {color_navy_deep};
            border: None;
            border-radius: 8px;
            font-weight: bold;}}

      
        /* 4. Sidebar Styling Utama */
        [data-testid="stSidebar"] {{
            background-color: {color_navy_deep} !important;
            border-right: 1px solid #333;}}
        
        [data-testid="stSidebar"] label p {{
            color: {color_gold} !important;
            font-weight: 600;}}


        /* 5. CSS Bagian Pilihan Menu (Multiselect) */
        [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {{
            background-color: {color_navy_deep} !important; 
            border: 1px solid {color_gold} !important;
            border-radius: 8px !important;}}
        
        [data-testid="stMultiSelect"] span[data-baseweb="tag"] {{
            background-color: {color_gold} !important; 
            border-radius: 8px; }}
        
        [data-testid="stMultiSelect"] span[data-baseweb="tag"] span {{
            color: {color_navy_deep} !important;}}

        [data-testid="stMultiSelect"] div[data-baseweb="select"] svg {{
            fill: {color_gold} !important;}}
        
        [data-testid="stMultiSelect"] span[data-baseweb="tag"] svg {{
            fill: {color_navy_deep} !important;}}

        
        /* 6. CSS Bagian Kotak Input Angka (Porsi) */
        /* A. Mengubah Wadah Utama Kotak Angka */
        [data-testid="stNumberInputContainer"] {{
            background-color: {color_navy_deep} !important; /* Latar gelap senada dengan tabel */
            border: 1px solid {color_gold} !important;    /* Bingkai gold */
            border-radius: 8px !important;        /* Sudut membulat */}}
 
        /* B. Mengubah Warna Angka di Dalam Kotak */
        [data-testid="stNumberInputContainer"] input,
        [data-testid="stNumberInputContainer"] div[data-baseweb="base-input"],
        [data-testid="stNumberInputContainer"] div[data-baseweb="input"] {{
            color: {color_gold} !important;       
            font-weight: bold !important;         
            background-color: transparent !important;}}
        
        /* C. Mengubah Warna Latar Tombol Minus (-) dan Plus (+) */
        [data-testid="stNumberInputStepDown"], 
        [data-testid="stNumberInputStepUp"] {{
            background-color: {color_gold} !important; /* Latar tombol Navy */}}
        
        /* D. Mengubah Warna Ikon Minus dan Plus di Dalam Tombol */
        [data-testid="stNumberInputStepDown"] svg, 
        [data-testid="stNumberInputStepUp"] svg {{
            fill: {color_navy_deep} !important; /* Ikonnya berwarna Emas */}}
        
        /* E. Efek Menyala (Glow) Emas saat Kotak Diklik/Diketik */
        [data-testid="stNumberInputContainer"]:focus-within {{
            border-color: {color_gold} !important; 
            box-shadow: 0 0 0 1px {color_gold} !important;}}

        
        /* 7. DROPDOWN: KAPSUL SIMETRIS & SCROLLBAR EMAS */
        
        /* A. BINGKAI EMAS DI KOTAK MENU */
        div[data-baseweb="popover"] > div {{
            border: 1px solid #F2C94C !important; 
            border-radius: 8px !important; 
            overflow: hidden !important;}}

        /* B. GAYA TEKS & BENTUK KAPSUL SIMETRIS */
        li[role="option"] {{
            color: #F2C94C !important; 
            
            /* --- KUNCI SIMETRIS ANTI-TERPOTONG --- */
            min-height: 0 !important;
            line-height: normal !important;
            display: flex !important;
            padding: 1px 5px !important;
            margin: 4px 4px !important; 
            width: calc(100% - 15px) !important; /* <--- MEMAKSA LEBAR MENGECIL */
            max-width: calc(100% - 15px) !important; /* Penjaga ekstra agar tidak bocor */
            box-sizing: border-box !important;
            
            border-radius: 8px !important;  
            transition: 0.2s ease-in-out !important;}}

        /* C. EFEK SOROT (HOVER) KAPSUL EMAS */
        div[data-baseweb="popover"] ul li[role="option"]:hover,
        div[data-baseweb="popover"] ul li[role="option"][aria-selected="true"] {{
            background-color: #F2C94C !important;}}

        /* C1. Memaksa SEMUA elemen di dalam opsi yang disorot menjadi Deep Navy pekat */
        div[data-baseweb="popover"] ul li[role="option"]:hover,
        div[data-baseweb="popover"] ul li[role="option"]:hover *,
        div[data-baseweb="popover"] ul li[role="option"][aria-selected="true"],
        div[data-baseweb="popover"] ul li[role="option"][aria-selected="true"] * {{
            color: #101820 !important; 
            -webkit-text-fill-color: #101820 !important; /* Senjata tambahan untuk browser berbasis Chrome */}}

        /* C3. Menghancurkan bingkai/background bawaan di dalam teks */
        div[data-baseweb="popover"] ul li[role="option"] span,
        div[data-baseweb="popover"] ul li[role="option"] div,
        div[data-baseweb="popover"] ul li[role="option"] p {{
            background-color: transparent !important;
            box-shadow: none !important; }}

        /* D. SCROLLBAR  */
        
        div[data-baseweb="popover"] ::-webkit-scrollbar {{
            width: 8px !important;
            display: block !important;}}

        div[data-baseweb="popover"] ::-webkit-scrollbar-track {{
            background-color: transparent !important;}}

        div[data-baseweb="popover"] ::-webkit-scrollbar-thumb {{
            background-color: #F2C94C !important; 
            border-radius: 8px !important;
            border: 2px solid #101820 !important;}}
        
 
        /* 8. SOLUSI BINGKAI PUTIH */
        iframe[title="streamlit_option_menu.option_menu"],
        [data-testid="stCustomComponentV2"] {{
            background-color: {color_navy_deep} !important;
            border: none !important;}}

        .nav-link {{
            border: none !important;}}
        
        .stSpinner > div > div {{
            border-top-color: {color_gold} !important;}}


        /* 9. Expander, Bagian Kotak Lipat Rincian Bahan */  
        /* A. Background dan Bingkainya */
        [data-testid="stExpander"] details {{
            border: 1px solid {color_gold} !important;
            border-radius: 8px !important;
            background-color: {color_navy_deep} !important;
            overflow: hidden !important;}}
        
        /* B. Bagian Kepala (Header Yang di Klik) */
        [data-testid="stExpander"] summary {{
            background: transparent !important; 
            padding: 10px 15px !important;
            border-bottom: none !important;}}
        
        /* C. Teks Header */
        [data-testid="stExpander"] summary p {{
            color: {color_gold} !important;
            font-family: 'Montserrat', sans-serif !important;
            font-weight: 700 !important;
            font-size: 16px !important;
            letter-spacing: 0.5px !important;
            display: flex !important;
            align-items: center !important;}}
        
        /* D. Ikon Panah (Chevron) - Serangan Segala Arah Anti-Update */
        [data-testid="stExpander"] summary svg,
        [data-testid="stExpander"] summary svg path,
        [data-testid="stExpander"] summary [data-testid="stIconMaterial"], /* Target wujud teks baru Streamlit */
        [data-testid="stExpander"] summary > div:last-child,               /* Target wadah panah di pojok kanan */
        [data-testid="stExpander"] summary > span:last-child               /* Target wadah panah di pojok kanan */
        {{
            fill: {color_gold} !important;
            color: {color_gold} !important;    /* Ini yang akan mengecat ikon font baru */
            stroke: {color_gold} !important; 
            transition: 0.3s ease-in-out !important; }}

        
        /* E. Efek Saat Kursor Menyentuh Kotak */
        [data-testid="stExpander"] summary:hover {{
            background-color: rgba(242, 201, 76, 0.1) !important;}}
        
        /* F. Garis Pemisah Saat Kotak Dibuka */
        [data-testid="stExpander"] details[open] summary {{
            border-bottom: 1px solid rgba(242, 201, 76, 0.3) !important;}}
        
        /* G. Pin Emas (Pin-Angle Miring & Anti-Gencet) */
        [data-testid="stExpander"] summary p::before {{
            content: "" !important;
            display: inline-block !important;
            width: 18px !important;    /* Ukuran yang pas bersanding dengan teks */
            height: 18px !important;
            margin-right: 8px !important; /* Jarak yang nyaman ke teks */
            vertical-align: middle !important;
            
            /* --- LOGO PIN EMAS SOLID (BERSIH TANPA KOTAK) --- */
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='%23F2C94C' viewBox='0 0 16 16'%3E%3Cpath d='M9.828.722a.5.5 0 0 1 .354.146l4.95 4.95a.5.5 0 0 1 0 .707c-.48.48-1.072.588-1.503.588-.177 0-.335-.018-.46-.039l-3.134 3.134a5.927 5.927 0 0 1 .16 1.013c.046.702-.032 1.687-.72 2.375a.5.5 0 0 1-.707 0l-2.829-2.828-3.182 3.182c-.211.211-.497.238-.707 0l-.424-.424a.5.5 0 0 1 0-.707l3.182-3.182-2.829-2.829a.5.5 0 0 1 0-.707c.688-.688 1.673-.767 2.375-.72a5.922 5.922 0 0 1 1.013.16l3.134-3.133a2.772 2.772 0 0 1-.04-.461c0-.43.108-1.022.589-1.503a.5.5 0 0 1 .353-.146z'/%3E%3C/svg%3E") !important;
            background-repeat: no-repeat !important;
            background-position: center !important;
            background-size: contain !important; /* Memastikan logo pas dan tidak terpotong */}}


        
        /* 10. KOSMETIK TABEL */
        
        /* A. Bingkai Utama */
        div[data-testid="stDataFrame"], 
        div[data-testid="stTable"],
        div[data-testid="stDataEditor"] {{
            border: 1px solid {color_gold} !important;
            border-radius: 12px !important;
            overflow: hidden !important;}}

        /* B. Header (Background Emas, Pembatas Gelap) */
        thead tr th {{
            background-color: {color_gold} !important;
            text-align: center !important;
            border-right: 1px solid {color_navy_deep} !important;}}

        /* B2. Font Header */
        thead tr th,
        thead tr th div,
        thead tr th span,
        thead tr th p {{
            color: {color_navy_deep} !important;
            font-family: 'Montserrat', sans-serif !important;
            font-weight: 800 !important;
            font-size: 14px !important; /* <--- Atur ukuran teks di sini (coba 16px atau 18px) */
        }}

        /* C. Isi Tabel (Background Navy, Pembatas EMAS) */
        tbody tr td {{
            background-color: {color_navy_deep} !important;
            color: {color_gold} !important;
            font-family: 'Montserrat', sans-serif !important;
            /* Garis pembatas isi tabel berwarna EMAS */
            border-top: 1px solid {color_gold} !important;
            border-right: 1px solid {color_gold} !important;}}

        /* D. Kolom Nomor (Indeks) */
        tbody tr th {{
            background-color: {color_navy_deep} !important;
            color: {color_gold} !important;
            text-align: center !important;
            width: 30px !important;
            /* Garis pembatas kolom nomor berwarna EMAS */
            border-top: 1px solid {color_gold} !important;
            border-right: 1px solid {color_gold} !important;}}

        /* E. PASUKAN PEMBERSIH (Hapus garis paling kanan) */
        thead tr th:last-child,
        tbody tr td:last-child {{
            border-right: none !important;}}

        /* F. EFEK INTERAKTIF (HOVER) */
        
        /* F1. Hover Isi Tabel */
        tbody tr:hover td, tbody tr:hover th {{
            background-color: rgba(242, 201, 76, 0.15) !important;}}

        /* F2. Hover Header  */
        thead tr:hover th {{
            background-color: {color_navy_deep} !important;
            transition: 0.2s ease-in-out !important; /* Tambahan animasi halus */}}

        /* F3. Penembus Teks Header saat di-Hover (Mengubah teks jadi Emas) */
        thead tr:hover th,
        thead tr:hover th div,
        thead tr:hover th span,
        thead tr:hover th p {{
            color: {color_gold} !important;
            transition: 0.2s ease-in-out !important; }}
    
        </style>
        
        <audio id="tuk-sound" src="{sound_url}" preload="auto"></audio>
        <script>
        const audio = document.getElementById('tuk-sound');
        document.addEventListener('click', (e) => {{
            if (e.target.closest('button') || e.target.closest('.nav-link')) {{
                audio.currentTime = 0;
                audio.play();
            }}
        }});
        </script>
    """, unsafe_allow_html=True)


def simpan_data_ke_file():
    data_save = {"gudang": st.session_state.gudang, "history": st.session_state.history}
    with open(FILE_DATA, "w") as f: 
        json.dump(data_save, f)

def muat_data_dari_file():
    if os.path.exists(FILE_DATA):
        with open(FILE_DATA, "r") as f:
            data_load = json.load(f)
            return data_load.get("gudang"), data_load.get("history")
    return None, None


# --- 1. STATE MANAGEMENT ---
st.set_page_config(page_title="Resto Planner Pro", page_icon="🛡️", layout="wide")
apply_custom_css()

stok_lama, log_lama = muat_data_dari_file()

if 'gudang' not in st.session_state:
    st.session_state.gudang = stok_lama if stok_lama else {
        "Ayam (kg)": 5.0, "Daging Sapi (kg)": 2.0, "Nasi Putih (gr)": 5000.0,
        "Garam (gr)": 500.0, "Micin (gr)": 200.0, "Kunyit Bubuk (gr)": 100.0,
        "Santan (ml)": 1000.0, "Telur (butir)": 30.0
    }

if 'history' not in st.session_state:
    st.session_state.history = log_lama if log_lama else []

def tambah_log(aktivitas, pesan):
    waktu = datetime.now().strftime("%H:%M:%S")
    st.session_state.history.insert(0, {"Waktu": waktu, "Aktivitas": aktivitas, "Keterangan": pesan})


# --- 2. DATA REFERENSI ---
database_resep = {
    "Ayam Goreng": {"Ayam (kg)": 0.083, "Garam (gr)": 1.6, "Micin (gr)": 1.3, "Kunyit Bubuk (gr)": 2.0},
    "Rendang Daging": {"Daging Sapi (kg)": 0.1, "Santan (ml)": 150, "Garam (gr)": 2.0},
    "Nasi Goreng": {"Nasi Putih (gr)": 200, "Telur (butir)": 1, "Garam (gr)": 1.2}
}


# --- 3. SIDEBAR NAVIGATION ---
with st.sidebar:   
    pilihan_menu = option_menu(
        menu_title=None, 
        options=["Dashboard Produksi", "Manajemen Stok"],
        icons=["speedometer2", "boxes"], 
        default_index=0,
        styles={
            "container": {                
                "padding": "0px !important",                      
                "background-color": "#101820 !important",                 
                "margin": "0px",                
                "border": "none !important",
                "border-radius": "0px !important",
                "outline": "none !important",
                "box-shadow": "none !important"
            },           
            "icon": {"font-size": "18px"}, 
            "nav-link": {
                "font-family": "'Montserrat',sans-serif",
                "font-size": "15px",
                "text-align": "left",
                "font-weight": "500",
                "margin": "5px 0px", 
                "color": "#F2C94C", 
                "background-color": "transparent",
                "transition": "0.3s"
            },
            "nav-link-selected": {
                "font-family": "'Montserrat', sans-serif",
                "font-weight": "500",
                "background-color": "#F2C94C", 
                "color": "#101820", 
                "border-radius": "10px"
            },
        }
    )
    
    st.markdown(f"""
        <div style='padding: 0px 0px; margin-top: -15px;'>
            <hr style='border: none; border-top: 1px solid #F2C94C; margin-top: 0px; margin-bottom: 5px;'>
            <div style='color:#F2C94C; font-size:9px; font-weight:600; letter-spacing: 0.5px;'>⏳ Last sync: {datetime.now().strftime('%H:%M')}</div>
        </div>
    """, unsafe_allow_html=True)

    
# --- 4. LOGIKA HALAMAN ---
if pilihan_menu == "Dashboard Produksi":
    st.markdown('<div class="main-header">Persiapan Bahan</div>', unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown("<div style='padding: 0px 20px'>", unsafe_allow_html=True)
        
        # --- KODE BARU UNTUK JUDUL DENGAN IKON SVG KUNING & HITAM ---
        
        st.markdown(f"""
        <h3 style='color: #F2C94C; margin-top: 50px; margin-bottom: 0px; display: flex; align-items: center;'>
            <span class='svg-container' style='display: flex; align-items: center; justify-content: center; width: 35px; height: 35px; background-color: transparent; margin-right: 0px;'>
                <svg width="25" height="25" viewBox="0 0 16 16" fill="currentColor">
                  <path d="M5 4a.5.5 0 0 0 0 1h6a.5.5 0 0 0 0-1H5zm0 2a.5.5 0 0 0 0 1h6a.5.5 0 0 0 0-1H5zm0 2a.5.5 0 0 0 0 1h3a.5.5 0 0 0 0-1H5z"/>
                  <path d="M2 2a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V2zm10-1H4a1 1 0 0 0-1 1v12a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1z"/>
                </svg>
            </span>Input Pesanan
        </h3>
""", unsafe_allow_html=True)
        pilihan_masakan = st.multiselect("Menu:", list(database_resep.keys()), default=["Ayam Goreng"])
        dict_pesanan = {msk: st.number_input(f"Porsi {msk}:", min_value=1, value=10, key=f"in_{msk}") for msk in pilihan_masakan}
        st.markdown("</div>", unsafe_allow_html=True)

    # Logika Kalkulasi Produksi

    def format_angka(n):
        rounded = round(n, 2) # dua angka dibelakang koma
        str_n = f"{rounded:g}".replace('.',',')
        return str_n
    
    total_butuh = {}
    for menu, porsi in dict_pesanan.items():
        for bhn, takaran in database_resep[menu].items():
            total_butuh[bhn] = total_butuh.get(bhn, 0) + (takaran * porsi)

    col_left, col_right = st.columns([1, 1.2])
    
    with col_left:
        st.markdown(f"""
            <div style='display: flex; align-items: center; margin-top: 20px; margin-bottom: 15px;'>
                <span style='display: flex; align-items: center; margin-right: 12px;'>
                    <svg width="28" height="28" viewBox="0 0 16 16" fill="#F2C94C">
                        <path d="M5 4a.5.5 0 0 0 0 1h6a.5.5 0 0 0 0-1H5zm0 2a.5.5 0 0 0 0 1h6a.5.5 0 0 0 0-1H5zm0 2a.5.5 0 0 0 0 1h3a.5.5 0 0 0 0-1H5z"/>
                        <path d="M2 2a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V2zm10-1H4a1 1 0 0 0-1 1v12a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1z"/>
                    </svg>
                </span>
                <span style='color: #F2C94C; font-family: "Montserrat", sans-serif; font-size: 24px; font-weight: 700; letter-spacing: 0.5px;'>
                    Rincian Bahan
                </span>
            </div>
            """, unsafe_allow_html=True)

        for menu, porsi in dict_pesanan.items():
            with st.expander(f"{menu} ({porsi} Porsi)"):                
                data_tabel = [(bhn, format_angka(takaran * porsi)) for bhn, takaran in database_resep[menu].items()]
                st.table(pd.DataFrame(data_tabel, columns=["Bahan", f"Untuk {porsi} Porsi"]))
                
    with col_right:
        st.markdown(f"""
            <div style='display: flex; align-items: center; margin-top: 20px; margin-bottom: 15px;'>
                <span style='display: flex; align-items: center; margin-right: 12px;'>
                    <svg width="28" height="28" viewBox="0 0 16 16" fill="#F2C94C">
                      <path d="M8.186 1.113a.5.5 0 0 0-.372 0L1.846 3.5l2.404.961L10.404 2l-2.218-.887zm3.564 1.426L5.596 5 8 5.961 14.154 3.5l-2.404-.961zm3.25 1.7-6.5 2.6v7.922l6.5-2.6V4.24zM7.5 14.762V6.84l-6.5-2.6v7.922l6.5 2.6zM5.22 4.25 8 5.36l2.78-1.11-2.78-1.11L5.22 4.25z"/>
                    </svg>
                </span>
                <span style='color: #F2C94C; font-family: "Montserrat", sans-serif; font-size: 24px; font-weight: 700; letter-spacing: 0.5px;'>
                    Ketersediaan Gudang
                </span>
            </div>
            """, unsafe_allow_html=True)
            

        analisis_data = []
        siap_masak = True
        
        for bhn, butuh in total_butuh.items():
            stok_ada = st.session_state.gudang.get(bhn, 0)
            selisih = stok_ada - butuh
            if selisih < 0: 
                siap_masak = False
            analisis_data.append({
                "Bahan": bhn,
                "Butuh": format_angka(butuh),
                "Tersedia": format_angka(stok_ada),
                "Status": "✅" if selisih >= 0 else "❌ Kurang"
            })
            

            
        st.table(pd.DataFrame(analisis_data))
        
        if siap_masak:
            # 1. Inisialisasi memori untuk mode sukses jika belum ada
            if "tampil_sukses" not in st.session_state:
                st.session_state.tampil_sukses = False
                st.session_state.data_diambil = []

            # 2. Jika mode sukses aktif (Koki selesai masak), tampilkan Laporan!
            if st.session_state.tampil_sukses:
                st.markdown("""
                    <div style='border: 1px solid #F2C94C; background-color: rgba(242, 201, 76, 0.15); border-radius: 8px; padding: 0px 0px; text-align: center; margin-bottom: 15px; width: 100%; box-sizing: border-box;'>
                        <h3 style='color: #F2C94C; margin: 0px; font-size: 16px; font-weight: 700; line-height: 1.4;'>Berhasil Mengambil Bahan, Stok Sudah Berkurang</h3>
                    </div>
                """, unsafe_allow_html=True)

                # Tombol untuk menutup laporan dan mereset layar
                if st.button("Selesai", type="primary", use_container_width=True):
                    st.session_state.tampil_sukses = False
                    st.session_state.data_diambil = []
                    st.rerun()

            # 3. Jika mode sukses belum aktif, tampilkan tombol Konfirmasi biasa
            else:
                if st.button("Konfirmasi Kebutuhan", type="primary", use_container_width=True):
                    with st.spinner("🍳 Koki sedang mengeksekusi pesanan..."):          

                        rekap_diambil = []
                        # Potong stok dan catat apa saja yang dipotong
                        for bhn, butuh in total_butuh.items():
                            st.session_state.gudang[bhn] -= butuh
                            rekap_diambil.append({"Bahan": bhn, "Volume Diambil": format_angka(butuh)})
                                                
                        tambah_log("PRODUKSI", f"Masak: {dict_pesanan}")
                        simpan_data_ke_file()
                                            
                        # Nyalakan mode sukses, simpan rekap, dan rayakan!
                        st.session_state.tampil_sukses = True
                        st.session_state.data_diambil = rekap_diambil
                        st.rerun()
        else:
            st.error("Gagal: Beberapa bahan di gudang tidak mencukupi.")
                        
elif pilihan_menu == "Manajemen Stok":
    df_stok = pd.DataFrame(list(st.session_state.gudang.items()), columns=['Bahan', 'Volume'])
    st.markdown(f"""
            <div style='display: flex; align-items: center; margin-top: 20px; margin-bottom: 15px;'>
                <span style='display: flex; align-items: center; margin-right: 12px;'>
                    <svg width="28" height="28" viewBox="0 0 16 16" fill="#F2C94C">
                        <path d="M5 4a.5.5 0 0 0 0 1h6a.5.5 0 0 0 0-1H5zm0 2a.5.5 0 0 0 0 1h6a.5.5 0 0 0 0-1H5zm0 2a.5.5 0 0 0 0 1h3a.5.5 0 0 0 0-1H5z"/>
                        <path d="M2 2a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V2zm10-1H4a1 1 0 0 0-1 1v12a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1z"/>
                    </svg>
                </span>
                <span style='color: #F2C94C; font-family: "Montserrat", sans-serif; font-size: 24px; font-weight: 700; letter-spacing: 0.5px;'>
                    Atur Stock
                </span>
            </div>
            """, unsafe_allow_html=True)
    df_edited = st.data_editor(df_stok, use_container_width=True, hide_index=True, disabled=["Bahan"], key="editor_stok")
    
    if st.button("Simpan Perubahan", type="primary"):
        with st.spinner("📦 Sinkronisasi..."):
            time.sleep(0.8)
            for _, row in df_edited.iterrows():
                bhn, stok_baru = row['Bahan'], float(row['Volume'])
                if stok_baru != st.session_state.gudang[bhn]:
                    tambah_log("GUDANG", f"Update {bhn}")
                    st.session_state.gudang[bhn] = stok_baru
            
            simpan_data_ke_file()
        
        st.success("Database Terupdate!")
        st.rerun() 