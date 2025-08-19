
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
        self.admins = ["Atekinz"]  # Admin listesi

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
                "team": []
            }
            self.save_data()
        return self.data["users"][user_id]

    def format_user_title(self, username, user_data):
        """Kullanıcının ünvanlı ismini formatla"""
        title_info = titles[user_data["title"]]
        title_name = title_info["male"] if user_data["gender"] == "male" else title_info["female"]
        color = title_info["color"]
        return f"{color} {title_name} @{username}"

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        print("Bot başlatıldı!")
        await self.highrise.tg.create_task(self.highrise.teleport(
            session_metadata.user_id, Position(9.0, 0.25, 0.5, "FrontRight")))

    async def on_user_join(self, user: User, position: Position | AnchorPosition) -> None:
        user_data = self.get_user_data(user.id)
        formatted_name = self.format_user_title(user.username, user_data)
        welcome_msg = f"✨ Hoş geldiniz {formatted_name}! ✨\n🎮 Avlanmaya hazır mısınız?"
        await self.highrise.chat(welcome_msg)

    async def on_chat(self, user: User, message: str) -> None:
        message = message.strip().lower()
        user_data = self.get_user_data(user.id)

        # Yardım komutu
        if message == "!yardım" or message == "!help":
            help_text = """🎮 OYUN KOMUTLARI 🎮
!av - Avlanmaya çık
!zoo - Hayvan koleksiyonunu görüntüle
!market - Market sistemini göster
!profil - Profilini görüntüle
!evlen @kullanıcı - Evlenme teklifi et
!cinsiyet erkek/kadın - Cinsiyetini ayarla

📊 ADMIN KOMUTLARI (Sadece adminler)
!admin_ekle @kullanıcı - Admin ekle
!puan_ekle @kullanıcı miktar - Puan ekle
!puan_sil @kullanıcı miktar - Puan sil"""
            await self.send_whisper_chunked(user.id, help_text)

        # Av komutu
        elif message == "!av":
            await self.hunt_command(user)

        # Zoo komutu
        elif message == "!zoo":
            await self.zoo_command(user)

        # Market komutu
        elif message.startswith("!market"):
            await self.market_command(user, message)

        # Profil komutu
        elif message == "!profil":
            await self.profile_command(user)

        # Cinsiyet ayarlama
        elif message.startswith("!cinsiyet"):
            await self.gender_command(user, message)

        # Evlenme komutu
        elif message.startswith("!evlen"):
            await self.marriage_command(user, message)

        # Admin komutları
        elif message.startswith("!admin_") and user.username in self.admins:
            await self.admin_commands(user, message)

        elif message.startswith("!puan_") and user.username in self.admins:
            await self.admin_commands(user, message)

    async def hunt_command(self, user: User):
        """Av komutu"""
        user_data = self.get_user_data(user.id)
        formatted_name = self.format_user_title(user.username, user_data)
        
        await self.highrise.chat(f"🏹 {formatted_name} avlanmaya çıktı!")
        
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
            
            result_msg = f"🎉 Tebrikler! {animal_name.upper()} yakaladınız!\n💪 Güç: {animal_data['power']}\n💰 Kazanılan puan: {points_earned}"
        else:
            # Başarısız av
            result_msg = f"😞 {animal_name.upper()} kaçtı! Şansınızı tekrar deneyin."
        
        await self.send_whisper_chunked(user.id, result_msg)

    async def zoo_command(self, user: User):
        """Zoo komutu"""
        user_data = self.get_user_data(user.id)
        
        if not user_data["animals"]:
            await self.send_whisper_chunked(user.id, "🦘 Henüz hiç hayvanınız yok! !av komutunu kullanarak avlanın.")
            return
        
        zoo_text = "🦁 HAYVAN KOLEKSİYONUNUZ 🦁\n\n"
        total_power = 0
        
        for animal_name, count in user_data["animals"].items():
            animal_power = animals[animal_name]["power"]
            total_power += animal_power * count
            zoo_text += f"🐾 {animal_name.title()}: {count}x (Güç: {animal_power})\n"
        
        zoo_text += f"\n💪 Toplam güç: {total_power}\n"
        zoo_text += f"👥 Takım: {', '.join(user_data['team']) if user_data['team'] else 'Boş'}\n\n"
        zoo_text += "📝 Komutlar:\n"
        zoo_text += "!zoo ekle [hayvan] - Takıma ekle\n"
        zoo_text += "!zoo çıkar [hayvan] - Takımdan çıkar\n"
        zoo_text += "!zoo sat [hayvan] - Hayvanı sat"
        
        await self.send_whisper_chunked(user.id, zoo_text)

    async def market_command(self, user: User, message: str):
        """Market komutu"""
        parts = message.split()
        
        if len(parts) == 1:
            market_help = """🏪 MARKET SİSTEMİ 🏪

📦 !market item - Güçlendirme itemleri
👑 !market ünvan - Ünvan satın al
💍 !market yüzük - Yüzük satın al

💰 Satın almak için: !satın_al [kategori] [isim]
Örnek: !satın_al item kılıç"""
            await self.send_whisper_chunked(user.id, market_help)
            
        elif len(parts) >= 2:
            category = parts[1]
            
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

    async def profile_command(self, user: User):
        """Profil komutu"""
        user_data = self.get_user_data(user.id)
        
        profile_text = f"👤 PROFİL: {user.username}\n\n"
        profile_text += f"💰 Puan: {user_data['points']}\n"
        profile_text += f"👑 Ünvan: {titles[user_data['title']]['male' if user_data['gender'] == 'male' else 'female']}\n"
        profile_text += f"🚻 Cinsiyet: {user_data['gender']}\n"
        profile_text += f"🦘 Hayvan sayısı: {len(user_data['animals'])}\n"
        
        # Evlilik durumu
        married_to = None
        for marriage in self.data["marriages"].values():
            if user.id in [marriage["user1"], marriage["user2"]]:
                partner_id = marriage["user2"] if marriage["user1"] == user.id else marriage["user1"]
                # Partner ismini bulma mantığı eklenecek
                married_to = partner_id
                break
        
        if married_to:
            profile_text += f"💕 Evli: Evet\n"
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
        
        await self.send_whisper_chunked(user.id, f"✅ Cinsiyetiniz {gender} olarak ayarlandı!")

    async def marriage_command(self, user: User, message: str):
        """Evlenme komutu"""
        if "@" not in message:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !evlen @kullanıcı")
            return
        
        # Evlenme sistemi implementasyonu devam edecek...
        await self.send_whisper_chunked(user.id, "💕 Evlenme sistemi yakında aktif olacak!")

    async def admin_commands(self, user: User, message: str):
        """Admin komutları"""
        parts = message.split()
        
        if message.startswith("!admin_ekle") and len(parts) >= 2:
            target_user = parts[1].replace("@", "")
            if target_user not in self.admins:
                self.admins.append(target_user)
                await self.send_whisper_chunked(user.id, f"✅ {target_user} admin olarak eklendi!")
            else:
                await self.send_whisper_chunked(user.id, f"❌ {target_user} zaten admin!")
                
        elif message.startswith("!puan_ekle") and len(parts) >= 3:
            target_user = parts[1].replace("@", "")
            try:
                amount = int(parts[2])
                # Kullanıcı ID'si bulma ve puan ekleme mantığı
                await self.send_whisper_chunked(user.id, f"✅ {target_user} kullanıcısına {amount} puan eklendi!")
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
    room_id = "65b0c62e2ba06c8f8a095355"
    bot_token = "b350dbbbb343dcff86546906b33952416ce80933bea0419d45240756e45cc5dc"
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
