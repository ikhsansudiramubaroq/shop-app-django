# order/utils.py

import requests
from django.conf import settings

def get_provinces():
    """Mengambil daftar provinsi dari Raja Ongkir API"""
    rajaongkir_url = "https://api.rajaongkir.com/api/province"
    headers = {"key": settings.RAJAONGKIR_API_KEY}

    try:
        response = requests.get(rajaongkir_url, headers=headers)
        response.raise_for_status()
        result = response.json().get("rajaongkir", {}).get("results", [])
        return result
    except Exception as e:
        print("Error getting provinces:", e)
        return []

def get_cities(province_id):
    """Mengambil daftar kota dari Raja Ongkir API berdasarkan province_id"""
    rajaongkir_url = f"https://api.rajaongkir.com/api/city?province={province_id}"
    headers = {"key": settings.RAJAONGKIR_API_KEY}

    try:
        response = requests.get(rajaongkir_url, headers=headers)
        response.raise_for_status()
        result = response.json().get("rajaongkir", {}).get("results", [])
        return result
    except Exception as e:
        print("Error getting cities:", e)
        return []

def hitung_ongkir(destination_city_id, weight):
    """Menghitung ongkos kirim dari RajaOngkir. Jika gagal, gunakan fallback."""
    rajaongkir_url = "https://api.rajaongkir.com/api/cost"
    headers = {"key": settings.RAJAONGKIR_API_KEY}
    payload = {
        "origin": "23",  # ID Kota asal, misal Bogor
        "destination": destination_city_id,
        "weight": weight,
        "courier": "jne"
    }

    try:
        response = requests.post(rajaongkir_url, headers=headers, data=payload)
        response.raise_for_status()
        result = response.json().get("rajaongkir", {}).get("results", [])

        if result:
            services = result[0].get("costs", [])
            reg_services = [s for s in services if s.get("service") == "REG"]
            if reg_services:
                return min([c["value"] for c in reg_services[0]["cost"]])

        # Jika tidak ada data, gunakan fallback
        return 10000  # Ongkir fallback Rp 10.000
    except Exception as e:
        print("Error hitung ongkir:", e)
        if hasattr(e, 'response') and e.response:
            print("Response status:", e.response.status_code)
            print("Response text:", e.response.text)
        # Gunakan fallback jika API gagal
        return 10000  # Ongkir fallback Rp 10.000


def send_whatsapp_notif(order):
    """
    Placeholder function untuk mengirim notifikasi WhatsApp setelah pembayaran.
    TODO: Implementasikan integrasi WhatsApp API (contoh: Twilio, Fonnte, dll)
    """
    try:
        # Contoh: kirim notifikasi ke admin atau customer
        print(f"[WhatsApp Notif] Order {order.kode_invoice} telah dibayar oleh {order.user.email}")
        # TODO: Implementasi pengiriman pesan WA di sini
        pass
    except Exception as e:
        print(f"Error sending WhatsApp notification: {e}")
