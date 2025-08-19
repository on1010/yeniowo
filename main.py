
from highrise import *
from highrise.models import *
from asyncio import run as arun
from flask import Flask
from threading import Thread
from highrise.__main__ import *
import random
import asyncio
import time
import json
import os
from emotes import animals, drop_rates, market_items, titles, rings

class Bot(BaseBot):
    def __init__(self):
        super().__init__()
        self.data_file = "data.json"
        self.load_data()
        self.admins = ["Atknz"]  # Admin listesi
        self.hunt_cooldowns = {}  # Avlanma süreleri
        self.bot_position = None  # Bot pozisyonu
        self.divorce_requests = {}  # Boşanma istekleri

    def load_data(self):
        """Veri dosyasını yükle"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        else:
            self.data = {"users": {}, "marriages": {}}
            self.save_data()

    def save_data(self):
        """Veriyi dosyaya kaydet"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def get_user_data(self, user_id):
        """Kullanıcı verisini al"""
        if user_id not in self.data["users"]:
            self.data["users"][user_id] = {
                "points": 0,
                "animals": {},
                "items": {},
                "title": "çırak",
                "gender": "male",
                "team": [],
                "username": ""
            }
            self.save_data()
        return self.data["users"][user_id]

    def format_user_title(self, username, user_data):
        """Kullanıcının ünvanlı ismini formatla"""
        if user_data["title"] == "çırak":
            return f"Çırak @{username}"
        
        title_info = titles[user_data["title"]]
        title_name = title_info["male"] if user_data["gender"] == "male" else title_info["female"]
        color = title_info["color"]
        return f"<color={color}>{title_name} @{username}</color>"

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        print("Bot başlatıldı!")
        if self.bot_position:
            await self.highrise.teleport(session_metadata.user_id, self.bot_position)
        else:
            await self.highrise.teleport(session_metadata.user_id, Position(9.0, 0.25, 0.5, "FrontRight"))

    async def on_user_join(self, user: User, position: Position | AnchorPosition) -> None:
        user_data = self.get_user_data(user.id)
        user_data["username"] = user.username
        self.save_data()
        
        formatted_name = self.format_user_title(user.username, user_data)
        welcome_msg = f"✨ Hoş geldiniz {formatted_name}! ✨\n🎮 Avlanmaya hazır mısınız?"
        await self.highrise.chat(welcome_msg)

    async def on_chat(self, user: User, message: str) -> None:
        message_lower = message.strip().lower()
        user_data = self.get_user_data(user.id)
        user_data["username"] = user.username
        self.save_data()

        # Yardım komutu
        if message_lower == "!yardım" or message_lower == "!help":
            help_text = """🎮 OYUN KOMUTLARI 🎮
!av - Avlanmaya çık (2 dakika cooldown)
!zoo - Hayvan koleksiyonunu görüntüle
!zoo ekle [hayvan] - Takıma hayvan ekle (max 5)
!zoo çıkar [hayvan] - Takımdan hayvan çıkar
!zoo sat [hayvan] - Hayvan sat
!market - Market sistemini göster
!market item - Güçlendirme itemleri
!market ünvan - Ünvan satın al
!market yüzük - Yüzük satın al
!satın_al [kategori] [isim] - Satın alma
!profil - Profilini görüntüle
!profil @kullanıcı - Başkasının profilini gör
!evlen @kullanıcı - Evlenme teklifi et
!ayrıl - Eşinizden boşanın
!cinsiyet erkek/kadın - Cinsiyetini ayarla

💡 İTEMLER NASIL KULLANILIR?
Satın aldığınız itemler otomatik olarak takımınızdaki hayvanların gücünü artırır. 
Her item, sahip olduğunuz tüm hayvanlara güç bonusu verir.

📊 ADMIN KOMUTLARI (Sadece adminler)
!admin_ekle @kullanıcı - Admin ekle
!puan_ekle @kullanıcı miktar - Puan ekle
!puan_sil @kullanıcı miktar - Puan sil
!gell - Botu yanına çağır"""
            await self.send_whisper_chunked(user.id, help_text)

        # Av komutu
        elif message_lower == "!av":
            await self.hunt_command(user)

        # Zoo komutları
        elif message_lower.startswith("!zoo"):
            await self.zoo_command(user, message)

        # Market komutları
        elif message_lower.startswith("!market"):
            await self.market_command(user, message)

        # Satın alma komutu
        elif message_lower.startswith("!satın_al"):
            await self.buy_command(user, message)

        # Profil komutu
        elif message_lower.startswith("!profil"):
            await self.profile_command(user, message)

        # Cinsiyet ayarlama
        elif message_lower.startswith("!cinsiyet"):
            await self.gender_command(user, message)

        # Evlenme komutu
        elif message_lower.startswith("!evlen"):
            await self.marriage_command(user, message)

        # Boşanma komutu
        elif message_lower == "!ayrıl":
            await self.divorce_command(user)

        # Boşanma onayı
        elif message_lower.startswith("!evet") or message_lower.startswith("!hayır"):
            await self.divorce_confirmation(user, message)

        # Admin komutları
        elif (message_lower.startswith("!admin_") or message_lower.startswith("!puan_") or message_lower == "!gell") and user.username in self.admins:
            await self.admin_commands(user, message)

    async def hunt_command(self, user: User):
        """Av komutu"""
        user_data = self.get_user_data(user.id)
        
        # Cooldown kontrolü
        current_time = time.time()
        if user.id in self.hunt_cooldowns:
            time_left = 120 - (current_time - self.hunt_cooldowns[user.id])
            if time_left > 0:
                minutes = int(time_left // 60)
                seconds = int(time_left % 60)
                await self.send_whisper_chunked(user.id, f"⏰ Henüz avlanamıyorsunuz! {minutes}:{seconds:02d} bekleyin.")
                return
        
        formatted_name = self.format_user_title(user.username, user_data)
        await self.highrise.chat(f"🏹 {formatted_name} avlanmaya çıktı!")
        
        # Cooldown başlat
        self.hunt_cooldowns[user.id] = current_time
        
        # 3 saniye bekleme (simülasyon)
        await asyncio.sleep(3)
        
        # Rastgele hayvan seç
        rarity_roll = random.randint(1, 100)
        selected_rarity = None
        
        if rarity_roll <= drop_rates["mitolojik"]:
            selected_rarity = "mitolojik"
        elif rarity_roll <= drop_rates["mitolojik"] + drop_rates["efsanevi"]:
            selected_rarity = "efsanevi"
        elif rarity_roll <= drop_rates["mitolojik"] + drop_rates["efsanevi"] + drop_rates["nadir"]:
            selected_rarity = "nadir"
        else:
            selected_rarity = "yaygın"
        
        # Seçilen nadirlikten hayvan al
        available_animals = [name for name, data in animals.items() if data["rarity"] == selected_rarity]
        animal_name = random.choice(available_animals)
        animal_data = animals[animal_name]
        
        # Başarı şansı hesapla
        success_chance = max(20, 90 - animal_data["power"])
        if random.randint(1, 100) <= success_chance:
            # Başarılı av
            if animal_name in user_data["animals"]:
                user_data["animals"][animal_name] += 1
            else:
                user_data["animals"][animal_name] = 1
            
            points_earned = animal_data["power"] * 2
            user_data["points"] += points_earned
            self.save_data()
            
            result_msg = f"🎉 {formatted_name} başarıyla {animal_name.upper()} yakaladı!\n💪 Güç: {animal_data['power']}\n💰 Kazanılan puan: {points_earned}"
            await self.send_whisper_chunked(user.id, f"🎉 Tebrikler! {animal_name.upper()} yakaladınız!\n💪 Güç: {animal_data['power']}\n💰 Kazanılan puan: {points_earned}")
        else:
            # Başarısız av
            result_msg = f"😞 {formatted_name} avında başarısız oldu! {animal_name.upper()} kaçtı."
            await self.send_whisper_chunked(user.id, f"😞 {animal_name.upper()} kaçtı! Şansınızı tekrar deneyin.")
        
        await self.highrise.chat(result_msg)

    async def zoo_command(self, user: User, message: str):
        """Zoo komutu"""
        user_data = self.get_user_data(user.id)
        parts = message.split()
        
        if len(parts) == 1:
            # Koleksiyonu göster
            if not user_data["animals"]:
                await self.send_whisper_chunked(user.id, "🦘 Henüz hiç hayvanınız yok! !av komutunu kullanarak avlanın.")
                return
            
            zoo_text = "🦁 HAYVAN KOLEKSİYONUNUZ 🦁\n\n"
            total_power = 0
            
            for animal_name, count in user_data["animals"].items():
                animal_power = animals[animal_name]["power"]
                sell_price = int(animal_power * 1.5)
                total_power += animal_power * count
                zoo_text += f"🐾 {animal_name.title()}: {count}x ({sell_price} puan)\n"
            
            zoo_text += f"\n💪 Toplam güç: {total_power}\n"
            zoo_text += f"👥 Takım: {', '.join(user_data['team']) if user_data['team'] else 'Boş'}\n\n"
            zoo_text += "📝 Komutlar:\n"
            zoo_text += "!zoo ekle [hayvan] - Takıma ekle\n"
            zoo_text += "!zoo çıkar [hayvan] - Takımdan çıkar\n"
            zoo_text += "!zoo sat [hayvan] - Hayvanı sat"
            
            await self.send_whisper_chunked(user.id, zoo_text)
            
        elif len(parts) >= 3:
            action = parts[1].lower()
            animal_name = " ".join(parts[2:]).lower()
            
            if action == "ekle":
                if animal_name not in user_data["animals"] or user_data["animals"][animal_name] <= 0:
                    await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} hayvanınız yok!")
                    return
                
                if len(user_data["team"]) >= 5:
                    await self.send_whisper_chunked(user.id, "❌ Takımınız dolu! (Maksimum 5 hayvan)")
                    return
                
                if animal_name in user_data["team"]:
                    await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} zaten takımınızda!")
                    return
                
                user_data["team"].append(animal_name)
                self.save_data()
                await self.send_whisper_chunked(user.id, f"✅ {animal_name.title()} takıma eklendi!")
                
            elif action == "çıkar":
                if animal_name not in user_data["team"]:
                    await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} takımınızda değil!")
                    return
                
                user_data["team"].remove(animal_name)
                self.save_data()
                await self.send_whisper_chunked(user.id, f"✅ {animal_name.title()} takımdan çıkarıldı!")
                
            elif action == "sat":
                if animal_name not in user_data["animals"] or user_data["animals"][animal_name] <= 0:
                    await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} hayvanınız yok!")
                    return
                
                animal_power = animals[animal_name]["power"]
                sell_price = animal_power * 1.5
                
                user_data["animals"][animal_name] -= 1
                if user_data["animals"][animal_name] <= 0:
                    del user_data["animals"][animal_name]
                    if animal_name in user_data["team"]:
                        user_data["team"].remove(animal_name)
                
                user_data["points"] += int(sell_price)
                self.save_data()
                await self.send_whisper_chunked(user.id, f"💰 {animal_name.title()} {int(sell_price)} puana satıldı!")

    async def market_command(self, user: User, message: str):
        """Market komutu"""
        parts = message.split()
        
        if len(parts) == 1:
            market_help = """🏪 MARKET SİSTEMİ 🏪

📦 !market item - Güçlendirme itemleri
👑 !market ünvan - Ünvan satın al
💍 !market yüzük - Yüzük satın al

💰 Satın almak için: !satın_al [kategori] [isim]
Örnek: !satın_al item kılıç
Örnek: !satın_al ünvan baron
Örnek: !satın_al yüzük altın yüzük"""
            await self.send_whisper_chunked(user.id, market_help)
            
        elif len(parts) >= 2:
            category = parts[1].lower()
            
            if category == "item":
                item_text = "⚔️ GÜÇLENDİRME İTEMLERİ ⚔️\n\n"
                for item_name, item_data in market_items.items():
                    item_text += f"🛡️ {item_name.title()}: {item_data['price']} puan\n"
                    item_text += f"   {item_data['description']}\n\n"
                await self.send_whisper_chunked(user.id, item_text)
                
            elif category == "ünvan":
                title_text = "👑 ÜNVANLAR 👑\n\n"
                for title_key, title_data in titles.items():
                    if title_key != "çırak":
                        title_text += f"🎖️ {title_data['male']}/{title_data['female']}: {title_data['price']} puan\n"
                await self.send_whisper_chunked(user.id, title_text)
                
            elif category == "yüzük":
                ring_text = "💍 EVLİLİK YÜZÜKLERİ 💍\n\n"
                for ring_name, ring_data in rings.items():
                    ring_text += f"💎 {ring_name.title()}: {ring_data['price']} puan\n"
                    ring_text += f"   {ring_data['description']}\n\n"
                await self.send_whisper_chunked(user.id, ring_text)

    async def buy_command(self, user: User, message: str):
        """Satın alma komutu"""
        parts = message.split()
        if len(parts) < 3:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !satın_al [kategori] [isim]")
            return
        
        user_data = self.get_user_data(user.id)
        category = parts[1].lower()
        item_name = " ".join(parts[2:]).lower()
        
        if category == "item":
            if item_name not in market_items:
                await self.send_whisper_chunked(user.id, "❌ Bu item bulunamadı!")
                return
            
            item_data = market_items[item_name]
            if user_data["points"] < item_data["price"]:
                await self.send_whisper_chunked(user.id, f"❌ Yeterli puanınız yok! Gerekli: {item_data['price']}")
                return
            
            user_data["points"] -= item_data["price"]
            if item_name in user_data["items"]:
                user_data["items"][item_name] += 1
            else:
                user_data["items"][item_name] = 1
            
            self.save_data()
            await self.send_whisper_chunked(user.id, f"✅ {item_name.title()} satın aldınız!")
            
        elif category == "ünvan":
            if item_name not in titles:
                await self.send_whisper_chunked(user.id, "❌ Bu ünvan bulunamadı!")
                return
            
            title_data = titles[item_name]
            if user_data["points"] < title_data["price"]:
                await self.send_whisper_chunked(user.id, f"❌ Yeterli puanınız yok! Gerekli: {title_data['price']}")
                return
            
            user_data["points"] -= title_data["price"]
            user_data["title"] = item_name
            self.save_data()
            await self.send_whisper_chunked(user.id, f"✅ {item_name.title()} ünvanını satın aldınız!")
            
        elif category == "yüzük":
            if item_name not in rings:
                await self.send_whisper_chunked(user.id, "❌ Bu yüzük bulunamadı!")
                return
            
            ring_data = rings[item_name]
            if user_data["points"] < ring_data["price"]:
                await self.send_whisper_chunked(user.id, f"❌ Yeterli puanınız yok! Gerekli: {ring_data['price']}")
                return
            
            user_data["points"] -= ring_data["price"]
            if item_name in user_data["items"]:
                user_data["items"][item_name] += 1
            else:
                user_data["items"][item_name] = 1
            
            self.save_data()
            await self.send_whisper_chunked(user.id, f"✅ {item_name.title()} satın aldınız!")

    async def profile_command(self, user: User, message: str):
        """Profil komutu"""
        parts = message.split()
        target_user = user
        target_data = self.get_user_data(user.id)
        
        # Başka kullanıcının profili isteniyorsa
        if len(parts) > 1 and "@" in parts[1]:
            target_username = parts[1].replace("@", "")
            target_user_id = None
            
            # Kullanıcı ID'sini bul
            for uid, data in self.data["users"].items():
                if data.get("username", "").lower() == target_username.lower():
                    target_user_id = uid
                    target_data = data
                    break
            
            if not target_user_id:
                await self.send_whisper_chunked(user.id, "❌ Kullanıcı bulunamadı!")
                return
            
            target_username = target_data.get("username", target_username)
        else:
            target_username = user.username
        
        profile_text = f"👤 PROFİL: {target_username}\n\n"
        profile_text += f"💰 Puan: {target_data['points']}\n"
        profile_text += f"👑 Ünvan: {titles[target_data['title']]['male' if target_data['gender'] == 'male' else 'female']}\n"
        profile_text += f"🚻 Cinsiyet: {'Erkek' if target_data['gender'] == 'male' else 'Kadın'}\n"
        profile_text += f"🦘 Hayvan sayısı: {len(target_data['animals'])}\n"
        
        # Evlilik durumu
        married_to = None
        is_divorced = target_data.get("divorced", False)
        
        for marriage in self.data["marriages"].values():
            if (target_data.get("username") and target_data["username"].lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()] 
                and marriage.get("status") == "active"):
                partner = marriage["user2"] if marriage["user1"].lower() == target_data["username"].lower() else marriage["user1"]
                married_to = partner
                break
        
        if married_to:
            profile_text += f"💕 Evli: {married_to}\n"
        elif is_divorced:
            profile_text += f"💕 Evli: Dul\n"
        else:
            profile_text += f"💕 Evli: Hayır\n"
        
        await self.send_whisper_chunked(user.id, profile_text)

    async def gender_command(self, user: User, message: str):
        """Cinsiyet ayarlama komutu"""
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !cinsiyet erkek/kadın")
            return
        
        gender = parts[1].lower()
        if gender not in ["erkek", "kadın", "male", "female"]:
            await self.send_whisper_chunked(user.id, "❌ Geçerli cinsiyetler: erkek, kadın")
            return
        
        user_data = self.get_user_data(user.id)
        user_data["gender"] = "male" if gender in ["erkek", "male"] else "female"
        self.save_data()
        
        gender_text = "erkek" if user_data["gender"] == "male" else "kadın"
        await self.send_whisper_chunked(user.id, f"✅ Cinsiyetiniz {gender_text} olarak ayarlandı!")

    async def marriage_command(self, user: User, message: str):
        """Evlenme komutu"""
        if "@" not in message:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !evlen @kullanıcı")
            return
        
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !evlen @kullanıcı")
            return
        
        target_username = parts[1].replace("@", "")
        user_data = self.get_user_data(user.id)
        
        # Yüzük kontrolü
        has_ring = False
        for ring in rings.keys():
            if ring in user_data.get("items", {}) and user_data["items"][ring] > 0:
                has_ring = True
                break
        
        if not has_ring:
            await self.send_whisper_chunked(user.id, "❌ Evlenmek için önce yüzük satın almalısınız! (!market yüzük)")
            return
        
        # Zaten evli mi kontrol et
        for marriage in self.data["marriages"].values():
            if user.username.lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()]:
                await self.send_whisper_chunked(user.id, "❌ Zaten evlisiniz!")
                return
        
        # Hedef kullanıcı evli mi kontrol et
        for marriage in self.data["marriages"].values():
            if target_username.lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()]:
                await self.send_whisper_chunked(user.id, f"❌ {target_username} zaten evli!")
                return
        
        # Evlenme teklifi gönder
        marriage_id = f"{user.username}_{target_username}_{int(time.time())}"
        self.data["marriages"][marriage_id] = {
            "user1": user.username,
            "user2": target_username,
            "status": "pending",
            "timestamp": time.time()
        }
        self.save_data()
        
        await self.highrise.chat(f"💍 {user.username}, {target_username} kullanıcısına evlenme teklifi etti!\n{target_username}, kabul etmek için !kabul_et {user.username} yazın!")

    async def divorce_command(self, user: User):
        """Boşanma komutu"""
        user_data = self.get_user_data(user.id)
        
        # Evli mi kontrol et
        married_to = None
        marriage_id = None
        for mid, marriage in self.data["marriages"].items():
            if (user.username.lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()] 
                and marriage.get("status") == "active"):
                partner = marriage["user2"] if marriage["user1"].lower() == user.username.lower() else marriage["user1"]
                married_to = partner
                marriage_id = mid
                break
        
        if not married_to:
            await self.send_whisper_chunked(user.id, "❌ Evli değilsiniz!")
            return
        
        # Boşanma onayı iste
        if not hasattr(self, 'divorce_requests'):
            self.divorce_requests = {}
        
        self.divorce_requests[user.id] = {
            "partner": married_to,
            "marriage_id": marriage_id,
            "timestamp": time.time()
        }
        
        await self.send_whisper_chunked(user.id, f"💔 {married_to} ile boşanmak istediğinizden emin misiniz?\n!evet veya !hayır yazın.")

    async def divorce_confirmation(self, user: User, message: str):
        """Boşanma onayı"""
        if not hasattr(self, 'divorce_requests') or user.id not in self.divorce_requests:
            return
        
        divorce_req = self.divorce_requests[user.id]
        
        # 5 dakika timeout
        if time.time() - divorce_req["timestamp"] > 300:
            del self.divorce_requests[user.id]
            await self.send_whisper_chunked(user.id, "❌ Boşanma isteği zaman aşımına uğradı!")
            return
        
        if message.lower().startswith("!evet"):
            # Boşanmayı gerçekleştir
            marriage_id = divorce_req["marriage_id"]
            partner_name = divorce_req["partner"]
            
            # Evliliği pasif yap
            self.data["marriages"][marriage_id]["status"] = "divorced"
            
            # Her iki kullanıcıyı da dul olarak işaretle
            for uid, data in self.data["users"].items():
                if data.get("username", "").lower() in [user.username.lower(), partner_name.lower()]:
                    data["divorced"] = True
            
            self.save_data()
            del self.divorce_requests[user.id]
            
            await self.send_whisper_chunked(user.id, f"💔 {partner_name} ile boşandınız!")
            await self.highrise.chat(f"💔 {user.username} ve {partner_name} boşandı!")
            
        elif message.lower().startswith("!hayır"):
            del self.divorce_requests[user.id]
            await self.send_whisper_chunked(user.id, "❤️ Boşanma iptal edildi!")

    async def admin_commands(self, user: User, message: str):
        """Admin komutları"""
        parts = message.split()
        
        if message.lower() == "!gell":
            try:
                # Kullanıcının pozisyonunu al
                user_position = None
                room_users = await self.highrise.get_room_users()
                for room_user in room_users.content:
                    if room_user[0].id == user.id:
                        user_position = room_user[1]
                        break
                
                if user_position:
                    # Bot pozisyonunu kaydet
                    self.bot_position = user_position
                    
                    # Botun kendi session_id'sini kullanarak teleport et
                    session_metadata = await self.highrise.get_session_metadata()
                    await self.highrise.teleport(session_metadata.user_id, user_position)
                    
                    await self.send_whisper_chunked(user.id, "✅ Yanınıza geldim!")
                else:
                    await self.send_whisper_chunked(user.id, "❌ Pozisyonunuz alınamadı!")
            except Exception as e:
                await self.send_whisper_chunked(user.id, f"❌ Teleport edilemedi: {str(e)}")
                
        elif message.lower().startswith("!admin_ekle") and len(parts) >= 2:
            target_user = parts[1].replace("@", "")
            if target_user not in self.admins:
                self.admins.append(target_user)
                await self.send_whisper_chunked(user.id, f"✅ {target_user} admin olarak eklendi!")
            else:
                await self.send_whisper_chunked(user.id, f"❌ {target_user} zaten admin!")
                
        elif message.lower().startswith("!puan_ekle") and len(parts) >= 3:
            target_username = parts[1].replace("@", "")
            try:
                amount = int(parts[2])
                # Kullanıcıyı bul ve puan ekle
                found = False
                for uid, data in self.data["users"].items():
                    if data.get("username", "").lower() == target_username.lower():
                        data["points"] += amount
                        found = True
                        break
                
                if found:
                    self.save_data()
                    await self.send_whisper_chunked(user.id, f"✅ {target_username} kullanıcısına {amount} puan eklendi!")
                else:
                    await self.send_whisper_chunked(user.id, f"❌ {target_username} kullanıcısı bulunamadı!")
            except ValueError:
                await self.send_whisper_chunked(user.id, "❌ Geçerli bir sayı girin!")
                
        elif message.lower().startswith("!puan_sil") and len(parts) >= 3:
            target_username = parts[1].replace("@", "")
            try:
                amount = int(parts[2])
                # Kullanıcıyı bul ve puan sil
                found = False
                for uid, data in self.data["users"].items():
                    if data.get("username", "").lower() == target_username.lower():
                        data["points"] = max(0, data["points"] - amount)
                        found = True
                        break
                
                if found:
                    self.save_data()
                    await self.send_whisper_chunked(user.id, f"✅ {target_username} kullanıcısından {amount} puan silindi!")
                else:
                    await self.send_whisper_chunked(user.id, f"❌ {target_username} kullanıcısı bulunamadı!")
            except ValueError:
                await self.send_whisper_chunked(user.id, "❌ Geçerli bir sayı girin!")

    async def send_whisper_chunked(self, user_id: str, message: str):
        """Mesajı parçalara bölerek fısılda"""
        max_length = 250  # Highrise mesaj limiti
        
        if len(message) <= max_length:
            await self.highrise.send_whisper(user_id, message)
        else:
            chunks = []
            current_chunk = ""
            
            for line in message.split('\n'):
                if len(current_chunk + line + '\n') <= max_length:
                    current_chunk += line + '\n'
                else:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = line + '\n'
            
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            for i, chunk in enumerate(chunks):
                if i > 0:
                    chunk = f"({i+1}/{len(chunks)}) {chunk}"
                await self.highrise.send_whisper(user_id, chunk)
                await asyncio.sleep(0.5)

    async def run(self, room_id, token) -> None:
        await __main__.main(self, room_id, token)

class WebServer():
    def __init__(self):
        self.app = Flask(__name__)

        @self.app.route('/')
        def index() -> str:
            return "Hunting Bot Active"

    def run(self) -> None:
        self.app.run(host='0.0.0.0', port=8080)

    def keep_alive(self):
        t = Thread(target=self.run)
        t.start()

class RunBot():
    room_id = "675f21fcecbfd6b18c0474f3"
    bot_token = "de29bb353e3d2be63f50157cb3d6c857bfc6ab46bb21b53451d903e015f76831"
    bot_file = "main"
    bot_class = "Bot"

    def __init__(self) -> None:
        self.definitions = [
            BotDefinition(
                getattr(__import__(self.bot_file), self.bot_class)(),
                self.room_id, self.bot_token)
        ] 

    def run_loop(self) -> None:
        while True:
            try:
                arun(main(self.definitions)) 
            except Exception as e:
                import traceback
                print("Caught an exception:")
                traceback.print_exc()
                time.sleep(1)
                continue

if __name__ == "__main__":
    WebServer().keep_alive()
    RunBot().run_loop()
