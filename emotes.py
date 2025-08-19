# Hayvanlar listesi (güç seviyelerine göre)
animals = {
    # Çok Yaygın (1-10 güç)
    "tavşan": {"power": 2, "rarity": "yaygın"},
    "fare": {"power": 1, "rarity": "yaygın"},
    "kedi": {"power": 3, "rarity": "yaygın"},
    "köpek": {"power": 4, "rarity": "yaygın"},
    "tavuk": {"power": 2, "rarity": "yaygın"},
    "ördek": {"power": 3, "rarity": "yaygın"},
    "koyun": {"power": 5, "rarity": "yaygın"},
    "keçi": {"power": 4, "rarity": "yaygın"},
    "domuz": {"power": 6, "rarity": "yaygın"},
    "inek": {"power": 8, "rarity": "yaygın"},

    # Yaygın (11-25 güç)
    "kartal": {"power": 15, "rarity": "yaygın"},
    "kurt": {"power": 18, "rarity": "yaygın"},
    "ayı": {"power": 22, "rarity": "yaygın"},
    "aslan": {"power": 25, "rarity": "yaygın"},
    "kaplan": {"power": 24, "rarity": "yaygın"},
    "leopar": {"power": 20, "rarity": "yaygın"},
    "çita": {"power": 19, "rarity": "yaygın"},
    "jaguar": {"power": 21, "rarity": "yaygın"},
    "puma": {"power": 17, "rarity": "yaygın"},
    "lynx": {"power": 16, "rarity": "yaygın"},

    # Nadir (26-50 güç)
    "fil": {"power": 35, "rarity": "nadir"},
    "gergedan": {"power": 32, "rarity": "nadir"},
    "hipopotam": {"power": 30, "rarity": "nadir"},
    "zürafa": {"power": 28, "rarity": "nadir"},
    "bufalo": {"power": 29, "rarity": "nadir"},
    "bizon": {"power": 31, "rarity": "nadir"},
    "moose": {"power": 27, "rarity": "nadir"},
    "geyik": {"power": 26, "rarity": "nadir"},
    "yaban domuzu": {"power": 33, "rarity": "nadir"},
    "orangutan": {"power": 34, "rarity": "nadir"},

    # Efsanevi (51-100 güç)
    "ejder": {"power": 95, "rarity": "efsanevi"},
    "feniks": {"power": 88, "rarity": "efsanevi"},
    "griffin": {"power": 82, "rarity": "efsanevi"},
    "unicorn": {"power": 75, "rarity": "efsanevi"},
    "pegasus": {"power": 78, "rarity": "efsanevi"},
    "hydra": {"power": 92, "rarity": "efsanevi"},
    "cerberus": {"power": 85, "rarity": "efsanevi"},
    "sphinx": {"power": 80, "rarity": "efsanevi"},
    "manticore": {"power": 87, "rarity": "efsanevi"},
    "chimera": {"power": 90, "rarity": "efsanevi"},

    # Mitolojik (101-200 güç)
    "titan": {"power": 150, "rarity": "mitolojik"},
    "leviathan": {"power": 180, "rarity": "mitolojik"},
    "kraken": {"power": 175, "rarity": "mitolojik"},
    "behemoth": {"power": 165, "rarity": "mitolojik"},
    "ziz": {"power": 160, "rarity": "mitolojik"},
    "bahamut": {"power": 190, "rarity": "mitolojik"},
    "jormungandr": {"power": 185, "rarity": "mitolojik"},
    "quetzalcoatl": {"power": 170, "rarity": "mitolojik"},
    "yamata-no-orochi": {"power": 195, "rarity": "mitolojik"},
    "kitsune": {"power": 155, "rarity": "mitolojik"}
}

# Drop oranları (%)
drop_rates = {
    "yaygın": 60,
    "nadir": 25,
    "efsanevi": 10,
    "mitolojik": 5
}

# Market itemleri
market_items = {
    "kılıç": {"price": 100, "power_boost": 10, "description": "Hayvanınıza +10 güç verir"},
    "zırh": {"price": 150, "power_boost": 15, "description": "Hayvanınıza +15 güç verir"},
    "kalkan": {"price": 80, "power_boost": 8, "description": "Hayvanınıza +8 güç verir"},
    "büyü_kitabı": {"price": 200, "power_boost": 20, "description": "Hayvanınıza +20 güç verir"},
    "ejder_kalbi": {"price": 500, "power_boost": 50, "description": "Hayvanınıza +50 güç verir"},
    "altın_kolye": {"price": 300, "power_boost": 25, "description": "Hayvanınıza +25 güç verir"},
    "kristal": {"price": 250, "power_boost": 22, "description": "Hayvanınıza +22 güç verir"},
    "rune_taşı": {"price": 180, "power_boost": 18, "description": "Hayvanınıza +18 güç verir"},
    "şifa_iksiri": {"price": 120, "power_boost": 12, "description": "Hayvanınıza +12 güç verir"},
    "hız ayakkabısı": {"price": 90, "power_boost": 9, "description": "Hayvanınıza +9 güç verir"}
}

# Ünvanlar
titles = {
    "çırak": {"price": 0, "color": "#8B4513", "male": "Çırak", "female": "Çırak"},
    "lord": {"price": 1000, "color": "#8B4513", "male": "Lord", "female": "Lady"},
    "şövalye": {"price": 2500, "color": "#FFFFFF", "male": "Şövalye", "female": "Dame"},
    "baron": {"price": 5000, "color": "#008000", "male": "Baron", "female": "Barones"},
    "vikont": {"price": 10000, "color": "#87CEEB", "male": "Vikont", "female": "Vikontes"},
    "kont": {"price": 20000, "color": "#0000FF", "male": "Kont", "female": "Kontes"},
    "marki": {"price": 40000, "color": "#800080", "male": "Marki", "female": "Markiz"},
    "dük": {"price": 80000, "color": "#FF0000", "male": "Dük", "female": "Düşes"},
    "arşidük": {"price": 150000, "color": "#FFA500", "male": "Arşidük", "female": "Arşidüşes"},
    "prens": {"price": 300000, "color": "#FFD700", "male": "Prens", "female": "Prenses"},
    "kral": {"price": 500000, "color": "#FFD700", "male": "Kral", "female": "Kraliçe"}
}

# Yüzükler
rings = {
    "gümüş yüzük": {"price": 1000, "description": "Basit bir evlilik yüzüğü"},
    "altın yüzük": {"price": 2500, "description": "Değerli bir evlilik yüzüğü"},
    "elmas yüzük": {"price": 5000, "description": "Muhteşem bir evlilik yüzüğü"},
    "kraliyet yüzüğü": {"price": 10000, "description": "En değerli evlilik yüzüğü"}
}