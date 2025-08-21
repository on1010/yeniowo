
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
    "sincap": {"power": 2, "rarity": "yaygın"},
    "hamster": {"power": 1, "rarity": "yaygın"},
    "kurbağa": {"power": 3, "rarity": "yaygın"},
    "balık": {"power": 2, "rarity": "yaygın"},

    # Yaygın (11-30 güç)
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
    "geyik": {"power": 12, "rarity": "yaygın"},
    "yaban domuzu": {"power": 14, "rarity": "yaygın"},
    "maymun": {"power": 13, "rarity": "yaygın"},
    "orangutan": {"power": 16, "rarity": "yaygın"},
    "ahtapot": {"power": 11, "rarity": "yaygın"},
    "köpekbalığı": {"power": 28, "rarity": "yaygın"},
    "yunus": {"power": 15, "rarity": "yaygın"},
    "balina": {"power": 30, "rarity": "yaygın"},

    # Nadir (31-60 güç)
    "fil": {"power": 35, "rarity": "nadir"},
    "gergedan": {"power": 38, "rarity": "nadir"},
    "hipopotam": {"power": 32, "rarity": "nadir"},
    "bizon": {"power": 34, "rarity": "nadir"},
    "bufalo": {"power": 36, "rarity": "nadir"},
    "moose": {"power": 33, "rarity": "nadir"},
    "goril": {"power": 31, "rarity": "nadir"},
    "krokodil": {"power": 40, "rarity": "nadir"},
    "anaconda": {"power": 37, "rarity": "nadir"},
    "cobra": {"power": 35, "rarity": "nadir"},
    "karakuş": {"power": 32, "rarity": "nadir"},
    "şahin": {"power": 34, "rarity": "nadir"},
    "kartal": {"power": 33, "rarity": "nadir"},
    "bozkurt": {"power": 39, "rarity": "nadir"},
    "polar ayı": {"power": 42, "rarity": "nadir"},
    "grizzly": {"power": 41, "rarity": "nadir"},
    "panter": {"power": 38, "rarity": "nadir"},
    "snow leopar": {"power": 36, "rarity": "nadir"},
    "siberian kaplan": {"power": 45, "rarity": "nadir"},
    "bengal kaplan": {"power": 43, "rarity": "nadir"},
    "beyaz aslan": {"power": 40, "rarity": "nadir"},
    "mega köpekbalığı": {"power": 50, "rarity": "nadir"},
    "dev ahtapot": {"power": 48, "rarity": "nadir"},
    "orca": {"power": 47, "rarity": "nadir"},
    "mavi balina": {"power": 46, "rarity": "nadir"},
    "hammer köpekbalığı": {"power": 44, "rarity": "nadir"},
    "büyük beyaz": {"power": 52, "rarity": "nadir"},
    "kral kobra": {"power": 49, "rarity": "nadir"},
    "anakonda": {"power": 51, "rarity": "nadir"},

    # Efsanevi (61-100 güç)
    "feniks": {"power": 75, "rarity": "efsanevi"},
    "griffin": {"power": 70, "rarity": "efsanevi"},
    "pegasus": {"power": 68, "rarity": "efsanevi"},
    "unicorn": {"power": 72, "rarity": "efsanevi"},
    "manticore": {"power": 74, "rarity": "efsanevi"},
    "wyvern": {"power": 76, "rarity": "efsanevi"},
    "drake": {"power": 73, "rarity": "efsanevi"},
    "sphinx": {"power": 71, "rarity": "efsanevi"},
    "chimera": {"power": 78, "rarity": "efsanevi"},
    "cerberus": {"power": 77, "rarity": "efsanevi"},
    "hydra": {"power": 82, "rarity": "efsanevi"},
    "kraken": {"power": 85, "rarity": "efsanevi"},
    "behemoth": {"power": 80, "rarity": "efsanevi"},
    "roc": {"power": 79, "rarity": "efsanevi"},
    "phoenix": {"power": 83, "rarity": "efsanevi"},
    "ice dragon": {"power": 90, "rarity": "efsanevi"},
    "fire dragon": {"power": 92, "rarity": "efsanevi"},
    "lightning dragon": {"power": 88, "rarity": "efsanevi"},
    "shadow dragon": {"power": 94, "rarity": "efsanevi"},
    "golden griffin": {"power": 86, "rarity": "efsanevi"},
    "silver unicorn": {"power": 84, "rarity": "efsanevi"},
    "crystal phoenix": {"power": 87, "rarity": "efsanevi"},
    "nightmare": {"power": 81, "rarity": "efsanevi"},
    "banshee": {"power": 75, "rarity": "efsanevi"},
    "valkyrie": {"power": 89, "rarity": "efsanevi"},
    "thunderbird": {"power": 91, "rarity": "efsanevi"},

    # Mitolojik (100+ güç)
    "dragon": {"power": 120, "rarity": "mitolojik"},
    "ejder": {"power": 125, "rarity": "mitolojik"},
    "quetzalcoatl": {"power": 130, "rarity": "mitolojik"},
    "leviathan": {"power": 135, "rarity": "mitolojik"},
    "bahamut": {"power": 140, "rarity": "mitolojik"},
    "tiamat": {"power": 145, "rarity": "mitolojik"},
    "jormungandr": {"power": 150, "rarity": "mitolojik"},
    "ouroboros": {"power": 155, "rarity": "mitolojik"},
    "yamata no orochi": {"power": 160, "rarity": "mitolojik"},
    "fafnir": {"power": 165, "rarity": "mitolojik"},
    "nidhogg": {"power": 170, "rarity": "mitolojik"},
    "smaug": {"power": 175, "rarity": "mitolojik"},
    "ancient dragon": {"power": 180, "rarity": "mitolojik"},
    "cosmic dragon": {"power": 190, "rarity": "mitolojik"},
    "void dragon": {"power": 200, "rarity": "mitolojik"},
    "omega dragon": {"power": 250, "rarity": "mitolojik"},
    "alpha phoenix": {"power": 180, "rarity": "mitolojik"},
    "primordial kraken": {"power": 185, "rarity": "mitolojik"},
    "world serpent": {"power": 195, "rarity": "mitolojik"},
    "titan": {"power": 220, "rarity": "mitolojik"},
    "god beast": {"power": 300, "rarity": "mitolojik"},
    "celestial dragon": {"power": 275, "rarity": "mitolojik"},
    "infernal dragon": {"power": 280, "rarity": "mitolojik"},
    "divine phoenix": {"power": 260, "rarity": "mitolojik"},
    "eternal griffin": {"power": 240, "rarity": "mitolojik"},
    "supreme unicorn": {"power": 230, "rarity": "mitolojik"},
}

# Drop rate'ler (yüzde)
drop_rates = {
    "mitolojik": 0.5,    # %0.5
    "efsanevi": 3,       # %3
    "nadir": 15,         # %15
    "yaygın": 81.5       # %81.5
}

# Market eşyaları
market_items = {
    "kılıç": {
        "price": 500,
        "power_boost": 10,
        "description": "Saldırı gücünü +10 artırır"
    },
    "kalkan": {
        "price": 400,
        "power_boost": 8,
        "description": "Savunma gücünü +8 artırır"
    },
    "zırh": {
        "price": 800,
        "power_boost": 15,
        "description": "Genel gücü +15 artırır"
    },
    "kristal": {
        "price": 1200,
        "power_boost": 20,
        "description": "Büyülü kristal, gücü +20 artırır"
    },
    "rune taşı": {
        "price": 1500,
        "power_boost": 25,
        "description": "Antik güç, gücü +25 artırır"
    },
    "ejder kalbi": {
        "price": 2000,
        "power_boost": 30,
        "description": "Efsanevi güç, gücü +30 artırır"
    },
    "titan eldiveni": {
        "price": 3000,
        "power_boost": 40,
        "description": "Titanların gücü, gücü +40 artırır"
    },
    "tanrı silahı": {
        "price": 5000,
        "power_boost": 60,
        "description": "Tanrısal güç, gücü +60 artırır"
    },
    "sonsuzluk taşı": {
        "price": 10000,
        "power_boost": 100,
        "description": "Sonsuz güç, gücü +100 artırır"
    }
}

# Ünvanlar
titles = {
    "çırak": {"price": 0, "male": "Çırak", "female": "Çırak", "color": "white"},
    "soylu": {"price": 2000, "male": "Soylu", "female": "Soylu", "color": "#98FB98"},
    "baron": {"price": 5000, "male": "Baron", "female": "Baroness", "color": "#87CEEB"},
    "kont": {"price": 10000, "male": "Kont", "female": "Kontes", "color": "#DDA0DD"},
    "dük": {"price": 20000, "male": "Dük", "female": "Düşes", "color": "#F0E68C"},
    "prens": {"price": 40000, "male": "Prens", "female": "Prenses", "color": "#FFB6C1"},
    "kral": {"price": 80000, "male": "Kral", "female": "Kraliçe", "color": "#FFD700"},
    "imparator": {"price": 150000, "male": "İmparator", "female": "İmparatoriçe", "color": "#FF6347"}
}

# Yüzükler
rings = {
    "gümüş yüzük": {
        "price": 1000,
        "description": "Basit gümüş yüzük"
    },
    "altın yüzük": {
        "price": 2500,
        "description": "Değerli altın yüzük"
    },
    "elmas yüzük": {
        "price": 5000,
        "description": "Göz kamaştırıcı elmas yüzük"
    },
    "royal yüzük": {
        "price": 10000,
        "description": "Kraliyet ailesine özel yüzük"
    },
    "efsane yüzük": {
        "price": 20000,
        "description": "Efsanevi güçlerle dolu yüzük"
    },
    "sonsuzluk yüzüğü": {
        "price": 50000,
        "description": "Sonsuz aşkı temsil eden yüzük"
    }
}
