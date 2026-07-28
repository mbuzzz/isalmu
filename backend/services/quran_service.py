import re
import httpx
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class QuranService:
    BASE_URL = "https://equran.id/api/v2"

    def __init__(self):
        # Mapping nama surat ke ID (1-114) untuk pencarian pintar
        self.surat_mapping = {
            "alfatihah": 1, "al-fatihah": 1, "fatihah": 1,
            "albaqarah": 2, "al-baqarah": 2, "baqarah": 2,
            "aliimran": 3, "ali-imran": 3, "al'imran": 3,
            "annisa": 4, "an-nisa": 4, "nisa": 4,
            "almaidah": 5, "al-maidah": 5, "maidah": 5,
            "alanam": 6, "al-an'am": 6, "an'am": 6,
            "alaraf": 7, "al-a'raf": 7, "a'raf": 7,
            "al-anfal": 8, "al-bara'ah": 9, "attaubah": 9, "at-taubah": 9,
            "yunus": 10, "hud": 11, "yusuf": 12, "arra'd": 13, "ar-ra'd": 13,
            "ibrahim": 14, "alhijr": 15, "al-hijr": 15, "annahl": 16, "an-nahl": 16,
            "al-isra": 17, "alkahf": 18, "al-kahf": 18, "maryam": 19, "thaha": 20,
            "al-anbiya": 21, "alhajj": 22, "al-hajj": 22, "almuminun": 23, "al-mu'minun": 23,
            "annur": 24, "an-nur": 24, "alfurqan": 25, "al-furqan": 25, "asysyu'ara": 26, "asy-syu'ara": 26,
            "annaml": 27, "an-naml": 27, "alqasas": 28, "al-qasas": 28, "alankabut": 29, "al-ankabut": 29,
            "arrum": 30, "ar-rum": 30, "luqman": 31, "assajdah": 32, "as-sajdah": 32,
            "al-ahzab": 33, "saba": 34, "fatir": 35, "yasin": 36, "yaasiin": 36,
            "assaffat": 37, "as-saffat": 37, "sad": 38, "shaad": 38, "azzumar": 39, "az-zumar": 39,
            "al-mu'min": 40, "ghafir": 40, "fussilat": 41, "asy-syura": 42, "az-zukhruf": 43,
            "addhuha": 44, "ad-dukhan": 44, "al-jasiyah": 45, "al-ahqaf": 46,
            "muhammad": 47, "al-fath": 48, "al-hujurat": 49, "qaf": 50,
            "adz-dzariyat": 51, "at-tur": 52, "an-najm": 53, "al-qamar": 54,
            "ar-rahman": 55, "al-waqiah": 56, "al-hadid": 57, "al-mujadilah": 58,
            "al-hasyr": 59, "al-mumtahanah": 60, "as-saff": 61, "al-jumu'ah": 62,
            "al-munafiqun": 63, "at-tagabun": 64, "at-talaq": 65, "at-tahrim": 66,
            "al-mulk": 67, "al-qalam": 68, "al-haqqah": 69, "al-ma'arij": 70,
            "nuh": 71, "al-jinn": 72, "al-muzzammil": 73, "al-muddassir": 74,
            "al-qiyamah": 75, "al-insan": 76, "al-mursalat": 77, "an-naba": 78,
            "an-nazi'at": 79, "abasa": 80, "at-takwir": 81, "al-infitar": 82,
            "al-mutaffifin": 83, "al-insyiqaq": 84, "al-buruj": 85, "at-tariq": 86,
            "al-a'la": 87, "al-gasyiyah": 88, "al-fajr": 89, "al-balad": 90,
            "asy-syams": 91, "al-lail": 92, "ad-duha": 93, "asy-syarh": 94,
            "at-tin": 95, "al-'alaq": 96, "al-qadr": 97, "al-bayyinah": 98,
            "az-zalzalah": 99, "al-'adiyat": 100, "al-qari'ah": 101, "at-takasur": 102,
            "al-'asr": 103, "al-humazah": 104, "al-fil": 105, "quraisy": 106,
            "al-ma'un": 107, "al-kausar": 108, "al-kafirun": 109, "an-nasr": 110,
            "al-lahab": 111, "al-ikhlas": 112, "al-falaq": 113, "an-nas": 114
        }

    def detect_surat_and_ayat(self, message: str) -> Optional[Dict[str, int]]:
        """Mendeteksi apakah user menyebut surat dan ayat, misal: 'surat al-baqarah ayat 5' atau 'al baqarah 5'"""
        msg_lower = message.lower()
        
        # Regex mencari pola: (nama surat) (ayat|ayat ke) (angka)
        # Akan mencoba matching nama-nama surat di dictionary
        for nama_surat, id_surat in self.surat_mapping.items():
            if nama_surat in msg_lower:
                # Cari pola angka ayat setelah nama surat
                match = re.search(f"{nama_surat}.*?(?:ayat\\s+|\\s+)(\\d+)", msg_lower)
                if match:
                    ayat_num = int(match.group(1))
                    return {"id": id_surat, "ayat": ayat_num, "nama": nama_surat}
                
                # Jika cuma menyebut nama surat tanpa ayat
                return {"id": id_surat, "ayat": None, "nama": nama_surat}
        return None

    async def fetch_quran_context(self, message: str) -> Optional[str]:
        """Fetch Al-Quran/Tafsir context based on user message and return as formatted context string."""
        surat_info = self.detect_surat_and_ayat(message)
        
        if not surat_info:
            return None
            
        surat_id = surat_info["id"]
        ayat_num = surat_info["ayat"]
        
        context_text = f"\n[REFERENSI AL-QURAN (equran.id)]\n"
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                # Ambil Surat
                res = await client.get(f"{self.BASE_URL}/surat/{surat_id}")
                if res.status_code != 200:
                    return None
                    
                data = res.json().get("data", {})
                nama_latin = data.get("namaLatin")
                arti = data.get("arti")
                
                context_text += f"Surat: {nama_latin} ({arti})\n\n"
                
                # Jika spesifik ayat
                if ayat_num:
                    ayat_data = next((a for a in data.get("ayat", []) if a["nomorAyat"] == ayat_num), None)
                    if ayat_data:
                        context_text += f"Ayat {ayat_num}:\n"
                        context_text += f"Arab: {ayat_data.get('teksArab')}\n"
                        context_text += f"Latin: {ayat_data.get('teksLatin')}\n"
                        context_text += f"Arti: {ayat_data.get('teksIndonesia')}\n\n"
                        
                        # Fetch Tafsir untuk ayat tersebut jika kata 'tafsir' ada dalam pertanyaan
                        if "tafsir" in message.lower() or "jelaskan" in message.lower() or "maksud" in message.lower():
                            tafsir_res = await client.get(f"{self.BASE_URL}/tafsir/{surat_id}")
                            if tafsir_res.status_code == 200:
                                t_data = tafsir_res.json().get("data", {})
                                tafsir_ayat = next((t for t in t_data.get("tafsir", []) if t["ayat"] == ayat_num), None)
                                if tafsir_ayat:
                                    context_text += f"Tafsir Kemenag (Ayat {ayat_num}):\n{tafsir_ayat.get('teks')}\n"
                    else:
                        context_text += f"Ayat {ayat_num} tidak ditemukan dalam surat ini.\n"
                else:
                    # Tampilkan 3 ayat pertama sebagai konteks umum jika ayat tidak spesifik
                    context_text += "Ayat-ayat awal:\n"
                    for a in data.get("ayat", [])[:3]:
                        context_text += f"Ayat {a['nomorAyat']}: {a.get('teksIndonesia')}\n"
                        
                context_text += "[END REFERENSI AL-QURAN]\n"
                return context_text
                
            except Exception as e:
                logger.error(f"Gagal mengambil data equran API: {e}")
                return None
