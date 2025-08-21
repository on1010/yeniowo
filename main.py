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
from highrise.models import GetMessagesRequest, CurrencyItem, Item

class Bot(BaseBot):
    def __init__(self):
        super().__init__()
        self.data_file = "data.json"
        self.load_data()
        self.admins = ["Atknz"]  # Admin listesi
        self.hunt_cooldowns = {}  # Avlanma süreleri
        self.bot_position = None  # Bot pozisyonu
        self.divorce_requests = {}  # Boşanma istekleri
        self.active_duels = {}  # Aktif düellolar
        self.duel_requests = {}  # Düello istekleri
        self.duel_cooldowns = {}  # Düello cooldown'ları
        self.slot_cooldowns = {}  # Slot oyunu cooldown'ları
        self.daily_cooldowns = {}  # Günlük ödül cooldown'ları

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
                "username": "",
                "owned_titles": ["çırak"],  # Sahip olunan ünvanlar
                "level": 1,  # Seviye sistemi
                "experience": 0,  # Deneyim puanı
                "marriage_ring": None  # Evlilik yüzüğü
            }
            self.save_data()

        # Eski kullanıcılar için yeni alanları ekle
        user_data = self.data["users"][user_id]
        if "owned_titles" not in user_data:
            user_data["owned_titles"] = ["çırak"]
        if "level" not in user_data:
            user_data["level"] = 1
        if "experience" not in user_data:
            user_data["experience"] = 0
        if "marriage_ring" not in user_data:
            user_data["marriage_ring"] = None

        return user_data

    def format_user_title(self, username, user_data):
        """Kullanıcının ünvanlı ismini formatla"""
        if user_data["title"] == "çırak":
            return f"Çırak @{username}"

        title_info = titles[user_data["title"]]
        title_name = title_info["male"] if user_data["gender"] == "male" else title_info["female"]
        color = title_info["color"]
        return f"<color={color}>{title_name} @{username}</color>"

    def calculate_level_up(self, user_data):
        """Seviye atlama kontrolü ve hesaplaması"""
        required_exp = user_data["level"] * 100  # Her seviye için 100x deneyim gerekli
        if user_data["experience"] >= required_exp:
            user_data["level"] += 1
            user_data["experience"] = 0
            return True
        return False

    def get_title_multiplier(self, title):
        """Ünvana göre nadir hayvan çıkma şansı multiplikörü"""
        multipliers = {
            "çırak": 1.0,
            "soylu": 1.2,
            "baron": 1.5,
            "kont": 1.8,
            "dük": 2.2,
            "prens": 2.8,
            "kral": 3.5,
            "imparator": 4.5
        }
        return multipliers.get(title, 1.0)

    async def on_start(self, session_metadata: SessionMetadata) -> None:
        print("Bot başlatıldı!")
        if self.bot_position:
            await self.highrise.teleport(session_metadata.user_id, self.bot_position)
        else:
            await self.highrise.teleport(session_metadata.user_id, Position(16.5, 0.0, 2.5, "FrontRight"))

        # Otomatik bilgi mesajları görevini başlat
        asyncio.create_task(self.auto_info_messages())

    async def on_user_join(self, user: User, position: Position | AnchorPosition) -> None:
        user_data = self.get_user_data(user.id)
        user_data["username"] = user.username
        self.save_data()

        formatted_name = self.format_user_title(user.username, user_data)
        welcome_msg = f"✨ Hoş geldiniz {formatted_name}! ✨\n🏹 Avlanmaya hazır mısınız?"
        await self.send_whisper_chunked(user.id, welcome_msg)

    async def on_tip(self, sender: User, receiver: User, tip: CurrencyItem | Item) -> None:
        """Tip handling - mega chest system"""
        try:
            # Bot'a tip gönderildi mi kontrol et
            if receiver.id == self.highrise.my_id:
                print(f"Tip alındı: {sender.username} -> Tip türü: {type(tip)}, {tip}")
                
                # CurrencyItem kontrolü
                if isinstance(tip, CurrencyItem):
                    if tip.type == "gold" and tip.amount >= 5:
                        user_data = self.get_user_data(sender.id)
                        user_data["username"] = sender.username

                        # Mega sandık ver
                        if "mega_sandık" in user_data["items"]:
                            user_data["items"]["mega_sandık"] += 1
                        else:
                            user_data["items"]["mega_sandık"] = 1

                        self.save_data()

                        await self.highrise.chat(f"🎁 {sender.username} bota {tip.amount} gold gönderdi ve Mega Sandık kazandı!")
                        await self.send_whisper_chunked(sender.id, "🎁 Mega Sandık kazandınız! !kullan mega_sandık ile açabilirsiniz.")
                    elif tip.type == "gold":
                        await self.send_whisper_chunked(sender.id, f"💡 Mega Sandık için en az 5 gold göndermeniz gerekiyor! (Gönderilen: {tip.amount})")
                
                # Item tipinde tip kontrolü
                elif isinstance(tip, Item):
                    # Item tipindeki tipler için farklı kontrol
                    if hasattr(tip, 'id') and 'gold' in tip.id:
                        await self.highrise.chat(f"🎁 {sender.username} bota item gönderdi ve Mega Sandık kazandı!")
                        
                        user_data = self.get_user_data(sender.id)
                        user_data["username"] = sender.username

                        if "mega_sandık" in user_data["items"]:
                            user_data["items"]["mega_sandık"] += 1
                        else:
                            user_data["items"]["mega_sandık"] = 1

                        self.save_data()
                        await self.send_whisper_chunked(sender.id, "🎁 Mega Sandık kazandınız! !kullan mega_sandık ile açabilirsiniz.")
                
        except Exception as e:
            print(f"Tip error: {e}")
            # Hata durumunda da mega sandık ver (debug için)
            try:
                user_data = self.get_user_data(sender.id)
                user_data["username"] = sender.username

                if "mega_sandık" in user_data["items"]:
                    user_data["items"]["mega_sandık"] += 1
                else:
                    user_data["items"]["mega_sandık"] = 1

                self.save_data()
                await self.highrise.chat(f"🎁 {sender.username} tip gönderdi ve Mega Sandık kazandı! (Debug mode)")
            except:
                pass

    async def on_message(self, user_id: str, conversation_id: str, is_new_conversation: bool) -> None:
        """DM mesaj işleme - slot oyunu, yardım ve bilgi"""
        try:
            response = await self.highrise.get_messages(conversation_id)
            if isinstance(response, GetMessagesRequest.GetMessagesResponse):
                message = response.messages[0].content.strip()
                message_parts = message.split()
                message_lower = message.lower()

                if message_parts[0].lower() == "!slot":
                    bet_amount = 50  # Default bahis

                    # Bahis miktarı belirtilmişse
                    if len(message_parts) > 1:
                        try:
                            bet_amount = int(message_parts[1])
                        except ValueError:
                            await self.highrise.send_message(conversation_id, "❌ Geçerli bir bahis miktarı girin!\nÖrnek: !slot 100")
                            return

                    await self.play_slot_dm(user_id, conversation_id, bet_amount)

                elif message_lower == "!daily":
                    await self.claim_daily_reward(user_id, conversation_id)

                elif message_lower == "!yardım" or message_lower == "!help":
                    help_text = """🎮 OYUN KOMUTLARI 🎮
!av - Avlanmaya çık (1 dakika cooldown)
!zoo - Hayvan koleksiyonunu görüntüle
!zoo ekle [hayvan] - Takıma hayvan ekle (max 5)
!zoo çıkar [hayvan] - Takımdan hayvan çıkar
!zoo sat [hayvan] [miktar] - Hayvan sat
!çanta - İtem çantanızı görün
!tak [item] [hayvan] - Hayvana item tak
!çıkar [item] [hayvan] - Hayvantan item çıkar
!kullan [item] - Sandık gibi özel itemleri kullan
!market - Market sistemini göster
!satın_al [kategori] [isim] - Satın alma
!profil - Profilini görüntüle
!profil @kullanıcı - Başkasının profilini gör
!ünvan - Sahip olduğunuz ünvanları göster
!ünvan_değiştir [ünvan] - Ünvanı değiştir
!puan_gönder @kullanıcı [miktar] - Puan gönder
!evlen @kullanıcı - Evlenme teklifi et
!kabul_et @kullanıcı - Evlenme teklifini kabul et
!ayrıl - Eşinizden boşanın
!cinsiyet erkek/kadın - Cinsiyetini ayarla
⚔️ DÜELLO SİSTEMİ ⚔️
!düello @kullanıcı [puan] - Düello teklif et
!onayla @kullanıcı - Düello kabul et
!reddet @kullanıcı - Düello reddet
!saldır - Düelloda saldır
!savun - Düelloda savun

🎰 SLOT OYUNU 🎰
DM'den !slot [bahis] yazarak slot oynayabilirsiniz!
• Min bahis: 50 puan, Max bahis: 10,000 puan
• Cooldown: 5 dakika
• Kazanç oranları:
  🎊 MEGA JACKPOT: 20x (%10 şans)
  🏆 ÜÇLÜ: 5x çarpan
  ✨ İKİLİ: 1.5x çarpan (%30 şans)
• Örnek: !slot 500

💰 GÜNLÜK ÖDÜL SİSTEMİ 💰
DM'den !daily yazarak günlük ödülünüzü alın!
• Günde bir kez 1000 puan kazanın
• 24 saat cooldown süresi
• Örnek: !daily

🎁 MEGA SANDIK SİSTEMİ 🎁
• Bota 100+ gold gönder = Mega Sandık kazan!
• !kullan mega_sandık ile aç
• İçinden: İmparator ünvanı, en pahalı item/yüzük veya 5M puan çıkar!
• !slist ile sandık fiyatlarını gör

💡 İTEMLER NASIL KULLANILIR?
!çanta komutu ile itemlerinizi görün
!tak [item] [hayvan] ile hayvanınıza item takın
!çıkar [item] [hayvan] ile itemı çıkarın
Takılan itemler hayvanın gücünü artırır

📊 ADMIN KOMUTLARI (Sadece adminler)
!admin_ekle @kullanıcı - Admin ekle
!puan_ekle @kullanıcı miktar - Puan ekle
!puan_sil @kullanıcı miktar - Puan sil
!gell - Botu yanına çağır
!restart - Botu yeniden başlat
!bwallet - Bot cüzdanını gör
!withdraw [miktar] - Bottan gold çek"""
                    await self.highrise.send_message(conversation_id, help_text)

                elif message_lower == "!bilgi":
                    info_text = """💡 BOT BİLGİLERİ 💡
Bu bot, @Atknz tarafından kodlanmış owo tarzı avcılık oyunu botudur.
Temel özellikleri şunlardır:
- Hayvan avlama ve toplama sistemi
- Takım yönetimi ve hayvanlara item takma/çıkarma
- Market sistemi ile item, ünvan ve yüzük satın alma
- Ünvan sistemi ve ünvan değiştirme
- Seviye sistemi ve deneyim kazanma
- Oyuncular arası puan transferi
- Evlilik ve boşanma sistemi (yüzük bilgisi ile)
- Düello sistemi ile oyuncular arası rekabet
- Puanlama sistemi ve profiller
- Admin komutları ile bot yönetimi
- Ünvana göre nadir hayvan yakalama bonusu
- MEGA SANDIK SİSTEMİ: 100+ gold gönder, mega sandık kazan!

Kullanabileceğiniz komutlar için !yardım yazın!
Seviye sistemi: Hayvan avlayarak deneyim kazanın!
Ünvan bonusu: Yüksek ünvanlar daha nadir hayvan yakalama şansı verir!
Mega Sandık: En değerli ödülleri içerir!"""
                    await self.highrise.send_message(conversation_id, info_text)

        except Exception as e:
            print(f"DM error: {e}")

    async def claim_daily_reward(self, user_id: str, conversation_id: str):
        """Günlük ödül talebi"""
        try:
            user_data = self.get_user_data(user_id)
            username = user_data.get("username", "Unknown")

            current_time = time.time()

            # Cooldown kontrolü (24 saat)
            if user_id in self.daily_cooldowns:
                time_left = 86400 - (current_time - self.daily_cooldowns[user_id])  # 24 saat = 86400 saniye
                if time_left > 0:
                    hours = int(time_left // 3600)
                    minutes = int((time_left % 3600) // 60)
                    seconds = int(time_left % 60)
                    await self.highrise.send_message(conversation_id, f"⏰ Günlük ödülünüz için lütfen {hours} saat, {minutes} dakika ve {seconds} saniye daha bekleyin!")
                    return

            # Ödülü ver
            reward_amount = 1000
            user_data["points"] += reward_amount
            self.save_data()

            # Cooldown'u güncelle
            self.daily_cooldowns[user_id] = current_time

            await self.highrise.send_message(conversation_id, f"💰 Günlük ödülünüz olan {reward_amount} puan hesabınıza eklendi! Yarın tekrar alabilirsiniz.")

        except Exception as e:
            print(f"Daily reward error: {e}")
            await self.highrise.send_message(conversation_id, "❌ Günlük ödülünüzü alırken bir hata oluştu!")

    async def play_slot_dm(self, user_id: str, conversation_id: str, bet_amount: int = 50):
        """DM'de slot oyunu oyna"""
        try:
            # Kullanıcı bilgilerini al
            user_info = await self.webapi.get_user(user_id)
            username = user_info.user.username

            user_data = self.get_user_data(user_id)
            user_data["username"] = username

            # Bahis kontrolü
            if bet_amount < 50:
                await self.highrise.send_message(conversation_id, "❌ Minimum bahis 50 puandır!")
                return

            if bet_amount > 10000:
                await self.highrise.send_message(conversation_id, "❌ Maksimum bahis 10,000 puandır!")
                return

            # Cooldown kontrolü
            current_time = time.time()
            if user_id in getattr(self, 'slot_cooldowns', {}):
                time_left = 300 - (current_time - self.slot_cooldowns[user_id])  # 5 dakika
                if time_left > 0:
                    minutes = int(time_left // 60)
                    seconds = int(time_left % 60)
                    await self.highrise.send_message(conversation_id, f"⏰ {minutes}:{seconds:02d} sonra tekrar slot oynayabilirsiniz!")
                    return

            # Puan kontrolü
            if user_data["points"] < bet_amount:
                await self.highrise.send_message(conversation_id, f"❌ Slot oynamak için en az {bet_amount} puanınız olmalı!")
                return

            # Slot cooldown'ları başlat
            if not hasattr(self, 'slot_cooldowns'):
                self.slot_cooldowns = {}
            self.slot_cooldowns[user_id] = current_time

            # Puan kes
            user_data["points"] -= bet_amount

            # Slot sembolleri ve ağırlıkları
            symbols = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣"]

            # 3 sembol çek
            slot1 = random.choice(symbols)
            slot2 = random.choice(symbols)
            slot3 = random.choice(symbols)

            # Kazanma oranlarını hesapla
            win_amount = 0
            result_msg = f"🎰 SLOT OYUNU 🎰\n💰 Bahis: {bet_amount} puan\n\n[ {slot1} | {slot2} | {slot3} ]\n\n"

            # %10 jackpot şansı kontrol et
            jackpot_chance = random.randint(1, 100)

            # Kazanma durumları
            if slot1 == slot2 == slot3:
                # Üçlü eşleşme - jackpot!
                if jackpot_chance <= 10:  # %10 jackpot şansı
                    win_amount = bet_amount * 20  # 20x çarpan
                    result_msg += f"🎉 MEGA JACKPOT! 🎉\n💎 {win_amount} puan kazandınız! (20x)"
                else:
                    win_amount = bet_amount * 5  # 5x çarpan
                    result_msg += f"🏆 ÜÇLÜ! {win_amount} puan kazandınız! (5x)"
            elif (slot1 == slot2 or slot2 == slot3 or slot1 == slot3):
                # İkili eşleşme - %30 şans
                double_chance = random.randint(1, 100)
                if double_chance <= 30:  # %30 ikili şansı
                    win_amount = int(bet_amount * 1.5)  # 1.5x çarpan
                    result_msg += f"✨ İKİLİ! {win_amount} puan kazandınız! (1.5x)"
                else:
                    result_msg += f"💔 Şanssızlık! {bet_amount} puan kaybedildi."
            else:
                result_msg += f"😞 Kaybettiniz! {bet_amount} puan kaybedildi."

            # Kazancı ekle
            user_data["points"] += win_amount
            self.save_data()

            result_msg += f"\n\n💰 Yeni bakiyeniz: {user_data['points']} puan"

            # Güzel emojiler ekle
            if win_amount > bet_amount * 10:
                result_msg += "\n🎊🎉🎊 BÜYÜK KAZANÇ! 🎊🎉🎊"
            elif win_amount > bet_amount:
                result_msg += "\n🎈 Tebrikler! 🎈"

            await self.highrise.send_message(conversation_id, result_msg)

        except Exception as e:
            print(f"Slot error: {e}")
            await self.highrise.send_message(conversation_id, "❌ Slot oynarken bir hata oluştu!")

    async def get_username(self, user_id):
        """Kullanıcı adını al"""
        try:
            user_info = await self.webapi.get_user(user_id)
            return user_info.user.username
        except:
            return "Unknown"

    async def restart_bot(self):
        """Bot'u yeniden başlat"""
        import os
        import sys
        os.execv(sys.executable, ['python'] + sys.argv)

    async def bot_wallet(self, user: User, message: str):
        """Bot cüzdanını göster"""
        if user.username in self.admins or user.username == "Atknz":
            wallet = await self.highrise.get_wallet()
            for item in wallet.content:
                if item.type == "gold":
                    gold = item.amount
                    await self.highrise.send_whisper(user.id, f"Efendim, mevcut bakiyem {gold} altın!")
                    return
            await self.highrise.send_whisper(user.id, f"Merhaba, {user.username}! Hiç altınım yok.")
        else:
            await self.highrise.send_whisper(user.id, "Bu komuta erişiminiz yok")

    async def on_chat(self, user: User, message: str) -> None:
        message_lower = message.strip().lower()
        user_data = self.get_user_data(user.id)
        user_data["username"] = user.username
        self.save_data()

        # Restart komutu
        if message == "!restart" and (user.username == "Atknz" or user.username in self.admins):
            try:
                await self.highrise.send_whisper(user.id, "Bot yeniden başlatılıyor...")
                await self.restart_bot()
            except Exception as e:
                print("Error in !restart command: ", e)

        # Bot wallet komutu
        elif message.startswith("!bwallet"):
            try:
                await self.bot_wallet(user, message)
            except:
                pass

        # Withdraw komutu
        elif message.startswith("!withdraw ") and (user.username in self.admins or user.username == "Atknz"):
            try:
                parts = message.split(" ")
                if len(parts) != 2:
                    await self.highrise.send_whisper(user.id, "\nKullanım: !withdraw [numara].")
                    return
                try:
                    amount = int(parts[1])
                except:
                    await self.highrise.send_whisper(user.id, "Ondalık sayılar ve kesirler kullanmayın, sadece tam sayılar [numara].")
                    return
                bot_wallet = await self.highrise.get_wallet()
                bot_amount = bot_wallet.content[0].amount
                if bot_amount <= amount:
                    await self.highrise.send_whisper(user.id, "Efendim, yeterli bakiyem yok.")
                    return

                bars_dictionary = {10000: "gold_bar_10k",
                               5000: "gold_bar_5000",
                               1000: "gold_bar_1k",
                               500: "gold_bar_500",
                               100: "gold_bar_100",
                               50: "gold_bar_50",
                               10: "gold_bar_10",
                               5: "gold_bar_5",
                               1: "gold_bar_1"}
                fees_dictionary = {10000: 1000,
                               5000: 500,
                               1000: 100,
                               500: 50,
                               100: 10,
                               50: 5,
                               10: 1,
                               5: 1,
                               1: 1}
                tip = []
                total = 0
                for bar in bars_dictionary:
                    if amount >= bar:
                        bar_amount = amount // bar
                        amount = amount % bar
                        for i in range(bar_amount):
                            tip.append(bars_dictionary[bar])
                            total = bar+fees_dictionary[bar]
                if total > bot_amount:
                    await self.highrise.send_whisper(user.id, "Efendim, yeterli fonlarım yok.")
                    return
                tip_string = ",".join(tip)
                await self.highrise.tip_user(user.id, tip_string)
            except Exception as e:
                print("Error in !withdraw:", e)

        # Sandık listesi komutu
        elif message_lower == "!slist":
            await self.show_chest_list(user)

        # Yardım komutu
        elif message_lower == "!yardım" or message_lower == "!help":
            help_text = """🎮 OYUN KOMUTLARI 🎮
!av - Avlanmaya çık (1 dakika cooldown)
!zoo - Hayvan koleksiyonunu görüntüle
!zoo ekle [hayvan] - Takıma hayvan ekle (max 5)
!zoo çıkar [hayvan] - Takımdan hayvan çıkar
!zoo sat [hayvan] [miktar] - Hayvan sat
!çanta - İtem çantanızı görün
!tak [item] [hayvan] - Hayvana item tak
!çıkar [item] [hayvan] - Hayvantan item çıkar
!kullan [item] - Sandık gibi özel itemleri kullan
!market - Market sistemini göster
!satın_al [kategori] [isim] - Satın alma
!profil - Profilini görüntüle
!profil @kullanıcı - Başkasının profilini gör
!ünvan - Sahip olduğunuz ünvanları göster
!ünvan_değiştir [ünvan] - Ünvanı değiştir
!puan_gönder @kullanıcı [miktar] - Puan gönder
!evlen @kullanıcı - Evlenme teklifi et
!kabul_et @kullanıcı - Evlenme teklifini kabul et
!ayrıl - Eşinizden boşanın
!cinsiyet erkek/kadın - Cinsiyetini ayarla
⚔️ DÜELLO SİSTEMİ ⚔️
!düello @kullanıcı [puan] - Düello teklif et
!onayla @kullanıcı - Düello kabul et
!reddet @kullanıcı - Düello reddet
!saldır - Düelloda saldır
!savun - Düelloda savun

🎰 SLOT OYUNU 🎰
DM'den !slot [bahis] yazarak slot oynayabilirsiniz!
• Min bahis: 50 puan, Max bahis: 10,000 puan
• Cooldown: 5 dakika
• Kazanç oranları:
  🎊 MEGA JACKPOT: 20x (%10 şans)
  🏆 ÜÇLÜ: 5x çarpan
  ✨ İKİLİ: 1.5x çarpan (%30 şans)
• Örnek: !slot 500

💰 GÜNLÜK ÖDÜL SİSTEMİ 💰
DM'den !daily yazarak günlük ödülünüzü alın!
• Günde bir kez 1000 puan kazanın
• 24 saat cooldown süresi
• Örnek: !daily

🎁 MEGA SANDIK SİSTEMİ 🎁
• Bota 100+ gold gönder = Mega Sandık kazan!
• !kullan mega_sandık ile aç
• İçinden: İmparator ünvanı, en pahalı item/yüzük veya 5M puan çıkar!
• !slist ile sandık fiyatlarını gör

💡 İTEMLER NASIL KULLANILIR?
!çanta komutu ile itemlerinizi görün
!tak [item] [hayvan] ile hayvanınıza item takın
!çıkar [item] [hayvan] ile itemı çıkarın
Takılan itemler hayvanın gücünü artırır

📊 ADMIN KOMUTLARI (Sadece adminler)
!admin_ekle @kullanıcı - Admin ekle
!puan_ekle @kullanıcı miktar - Puan ekle
!puan_sil @kullanıcı miktar - Puan sil
!gell - Botu yanına çağır
!restart - Botu yeniden başlat
!bwallet - Bot cüzdanını gör
!withdraw [miktar] - Bottan gold çek"""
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

        # Evlenme kabul etme
        elif message_lower.startswith("!kabul_et"):
            await self.accept_marriage(user, message)

        # Boşanma onayı
        elif message_lower.startswith("!evet") or message_lower.startswith("!hayır"):
            await self.divorce_confirmation(user, message)

        # Çanta komutu
        elif message_lower == "!çanta":
            await self.inventory_command(user)

        # Item takma komutu
        elif message_lower.startswith("!tak"):
            await self.equip_item_command(user, message)

        # Item çıkarma komutu
        elif message_lower.startswith("!çıkar"):
            await self.remove_item_command(user, message)

        # Item satma komutu
        elif message_lower.startswith("!sat"):
            await self.sell_item_command(user, message)

        # Kullan komutu (sandık açma)
        elif message_lower.startswith("!kullan"):
            await self.use_item_command(user, message)

        # Ünvan komutları
        elif message_lower == "!ünvan":
            await self.show_titles_command(user)

        elif message_lower.startswith("!ünvan_değiştir"):
            await self.change_title_command(user, message)

        # Puan gönderme
        elif message_lower.startswith("!puan_gönder"):
            await self.send_points_command(user, message)

        # Düello komutu
        elif message_lower.startswith("!düello"):
            await self.duel_command(user, message)

        # Düello kabul etme
        elif message_lower.startswith("!onayla"):
            await self.accept_duel(user, message)

        # Düello reddetme
        elif message_lower.startswith("!reddet"):
            await self.reject_duel(user, message)

        # Bilgi komutu
        elif message_lower == "!bilgi":
            await self.info_command(user)

        # Düello saldırı/savunma
        elif message_lower.startswith("!saldır") or message_lower.startswith("!savun"):
            await self.duel_action(user, message)

        # Admin komutları
        elif (message_lower.startswith("!admin_") or message_lower.startswith("!puan_") or message_lower == "!gell") and user.username in self.admins:
            await self.admin_commands(user, message)

    async def hunt_command(self, user: User):
        """Av komutu"""
        user_data = self.get_user_data(user.id)

        # Cooldown kontrolü (1 dakika)
        current_time = time.time()
        if user.id in self.hunt_cooldowns:
            time_left = 60 - (current_time - self.hunt_cooldowns[user.id])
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

        # Ünvan multiplikörü al
        title_multiplier = self.get_title_multiplier(user_data["title"])

        # Modifiye edilmiş drop rate'ler (ünvan bonusu ile)
        modified_rates = {
            "mitolojik": drop_rates["mitolojik"] * title_multiplier,
            "efsanevi": drop_rates["efsanevi"] * title_multiplier,
            "nadir": drop_rates["nadir"] * title_multiplier,
            "yaygın": drop_rates["yaygın"]
        }

        # Rastgele hayvan seç
        rarity_roll = random.randint(1, 100)
        selected_rarity = None

        if rarity_roll <= modified_rates["mitolojik"]:
            selected_rarity = "mitolojik"
        elif rarity_roll <= modified_rates["mitolojik"] + modified_rates["efsanevi"]:
            selected_rarity = "efsanevi"
        elif rarity_roll <= modified_rates["mitolojik"] + modified_rates["efsanevi"] + modified_rates["nadir"]:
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
            exp_earned = animal_data["power"]

            user_data["points"] += points_earned
            user_data["experience"] += exp_earned

            # Seviye atladı mı kontrol et
            level_up = self.calculate_level_up(user_data)

            # %5 şansla sandık bulma
            chest_found = False
            if random.randint(1, 100) <= 5:  # %5 şans
                chest_found = True
                if "basit_sandık" in user_data["items"]:
                    user_data["items"]["basit_sandık"] += 1
                else:
                    user_data["items"]["basit_sandık"] = 1

            self.save_data()

            result_msg = f"🎉 {formatted_name} {animal_name.upper()} yakaladı! (+{points_earned} puan)"
            whisper_msg = f"🎉 {animal_name.upper()} yakaladınız! +{points_earned} puan +{exp_earned} deneyim"

            if chest_found:
                result_msg += f" 📦 SANDIK BULDU!"
                whisper_msg += f"\n📦 Basit Sandık buldunuz! (!kullan basit_sandık ile açabilirsiniz)"

            if level_up:
                result_msg += f" 📈 LEVEL UP! Seviye {user_data['level']}!"
                whisper_msg += f"\n📈 LEVEL UP! Seviye {user_data['level']} oldunuz!"

            await self.send_whisper_chunked(user.id, whisper_msg)
        else:
            # Başarısız av
            result_msg = f"😞 {formatted_name} {animal_name.upper()} kaçırdı!"
            await self.send_whisper_chunked(user.id, f"😞 {animal_name.upper()} kaçtı!")

        await self.highrise.chat(result_msg)

    async def remove_item_command(self, user: User, message: str):
        """Item çıkarma komutu"""
        parts = message.split()
        if len(parts) < 3:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !çıkar [item] [hayvan]\nÖrnek: !çıkar kılıç aslan")
            return

        user_data = self.get_user_data(user.id)
        item_name = parts[1].lower()
        animal_name = " ".join(parts[2:]).lower()

        # Equipped items kontrolü
        if "equipped_items" not in user_data or animal_name not in user_data["equipped_items"]:
            await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} hayvanında hiç item yok!")
            return

        if item_name not in user_data["equipped_items"][animal_name]:
            await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} {animal_name.title()} hayvanında takılı değil!")
            return

        # Item çıkar
        user_data["equipped_items"][animal_name].remove(item_name)
        if not user_data["equipped_items"][animal_name]:
            del user_data["equipped_items"][animal_name]

        # Çantaya ekle
        if item_name in user_data["items"]:
            user_data["items"][item_name] += 1
        else:
            user_data["items"][item_name] = 1

        self.save_data()
        await self.send_whisper_chunked(user.id, f"✅ {item_name.title()} {animal_name.title()} hayvanından çıkarıldı ve çantaya eklendi!")

    async def show_titles_command(self, user: User):
        """Sahip olunan ünvanları göster"""
        user_data = self.get_user_data(user.id)

        titles_text = "👑 SAHİP OLDUĞUNUZ ÜNVANLAR 👑\n\n"
        current_title = user_data.get("title", "çırak")

        for title_key in user_data.get("owned_titles", ["çırak"]):
            if title_key in titles:
                title_info = titles[title_key]
                title_name = title_info["male"] if user_data["gender"] == "male" else title_info["female"]

                if title_key == current_title:
                    titles_text += f"👑 {title_name} ⭐ (Aktif)\n"
                else:
                    titles_text += f"👑 {title_name}\n"

        titles_text += f"\n💡 Ünvan değiştirmek için: !ünvan_değiştir [ünvan]\n"
        titles_text += f"Örnek: !ünvan_değiştir baron"

        await self.send_whisper_chunked(user.id, titles_text)

    async def change_title_command(self, user: User, message: str):
        """Ünvan değiştirme"""
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !ünvan_değiştir [ünvan]\nÖrnek: !ünvan_değiştir baron")
            return

        user_data = self.get_user_data(user.id)
        new_title = " ".join(parts[1:]).lower()

        if new_title not in user_data.get("owned_titles", []):
            await self.send_whisper_chunked(user.id, f"❌ {new_title.title()} ünvanına sahip değilsiniz!")
            return

        if new_title not in titles:
            await self.send_whisper_chunked(user.id, f"❌ {new_title.title()} geçerli bir ünvan değil!")
            return

        user_data["title"] = new_title
        self.save_data()

        title_info = titles[new_title]
        title_name = title_info["male"] if user_data["gender"] == "male" else title_info["female"]
        await self.send_whisper_chunked(user.id, f"✅ Ünvanınız {title_name} olarak değiştirildi!")

    async def send_points_command(self, user: User, message: str):
        """Puan gönderme komutu"""
        parts = message.split()
        if len(parts) < 3 or "@" not in parts[1]:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !puan_gönder @kullanıcı [miktar]\nÖrnek: !puan_gönder @Asterace 500")
            return

        target_username = parts[1].replace("@", "")
        try:
            amount = int(parts[2])
        except ValueError:
            await self.send_whisper_chunked(user.id, "❌ Geçerli bir puan miktarı girin!")
            return

        if amount <= 0:
            await self.send_whisper_chunked(user.id, "❌ Puan miktarı 0'dan büyük olmalı!")
            return

        user_data = self.get_user_data(user.id)
        if user_data["points"] < amount:
            await self.send_whisper_chunked(user.id, f"❌ Yeterli puanınız yok! (Sahip olduğunuz: {user_data['points']})")
            return

        # Hedef kullanıcıyı bul
        target_user_data = None
        for uid, data in self.data["users"].items():
            if data.get("username", "").lower() == target_username.lower():
                target_user_data = data
                break

        if not target_user_data:
            await self.send_whisper_chunked(user.id, f"❌ {target_username} kullanıcısı bulunamadı!")
            return

        # Puan transferi
        user_data["points"] -= amount
        target_user_data["points"] += amount
        self.save_data()

        await self.send_whisper_chunked(user.id, f"✅ {target_username} kullanıcısına {amount} puan gönderildi!")
        await self.highrise.chat(f"💰 @{user.username}, @{target_username} kullanıcısına {amount} puan gönderdi!")

        # Alıcıya bildirim (eğer çevrimiçiyse)
        try:
            room_users = await self.highrise.get_room_users()
            for room_user, position in room_users.content:
                if room_user.username.lower() == target_username.lower():
                    await self.send_whisper_chunked(room_user.id, f"💰 @{user.username} size {amount} puan gönderdi!")
                    break
        except:
            pass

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
            team_power = 0

            for animal_name, count in user_data["animals"].items():
                animal_power = animals[animal_name]["power"]
                sell_price = int(animal_power * 1.5)

                # Hayvan takımda mı ve item takılmış mı kontrol et
                if animal_name in user_data.get("team", []):
                    total_animal_power = self.calculate_animal_power(user_data, animal_name)
                    team_power += total_animal_power

                    equipped_info = ""
                    if "equipped_items" in user_data and animal_name in user_data["equipped_items"]:
                        items = user_data["equipped_items"][animal_name]
                        if items:
                            item_powers = []
                            for item in items:
                                if item in market_items:
                                    item_powers.append(f"{item} (+{market_items[item]['power_boost']})")
                            if item_powers:
                                equipped_info = f" [🛡️ {', '.join(item_powers)}]"

                    zoo_text += f"🐾 {animal_name.title()}: {count}x ({sell_price} puan){equipped_info}\n"
                else:
                    zoo_text += f"🐾 {animal_name.title()}: {count}x ({sell_price} puan)\n"

            zoo_text += f"\n💪 Takım gücü: {team_power}\n"
            zoo_text += f"👥 Takım: {', '.join(user_data['team']) if user_data['team'] else 'Boş'}\n\n"
            zoo_text += "📝 Komutlar:\n"
            zoo_text += "!zoo ekle [hayvan] - Takıma ekle\n"
            zoo_text += "!zoo çıkar [hayvan] - Takımdan çıkar\n"
            zoo_text += "!zoo sat [hayvan] [miktar] - Hayvan sat\n\n"
            zoo_text += "💡 Örnekler:\n"
            zoo_text += "!zoo ekle aslan\n"
            zoo_text += "!zoo sat tavuk 3\n"
            zoo_text += "!çanta - İtem çantanızı görün\n"
            zoo_text += "!tak [item] [hayvan] - Item tak\n"
            zoo_text += "!çıkar [item] [hayvan] - Item çıkar"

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
                # Miktar kontrolü
                amount = 1
                animal_parts = parts[2:]

                # Son kısmın sayı olup olmadığını kontrol et
                if len(animal_parts) > 1:
                    try:
                        amount = int(animal_parts[-1])
                        animal_name = " ".join(animal_parts[:-1]).lower()
                    except ValueError:
                        animal_name = " ".join(animal_parts).lower()
                else:
                    animal_name = " ".join(animal_parts).lower()

                if animal_name not in user_data["animals"] or user_data["animals"][animal_name] < amount:
                    await self.send_whisper_chunked(user.id, f"❌ Yeterli {animal_name.title()} hayvanınız yok! (Sahip olduğunuz: {user_data['animals'].get(animal_name, 0)})")
                    return

                animal_power = animals[animal_name]["power"]
                sell_price = int(animal_power * 1.5 * amount)

                user_data["animals"][animal_name] -= amount
                if user_data["animals"][animal_name] <= 0:
                    del user_data["animals"][animal_name]
                    if animal_name in user_data["team"]:
                        user_data["team"].remove(animal_name)

                user_data["points"] += sell_price
                self.save_data()
                await self.send_whisper_chunked(user.id, f"💰 {amount}x {animal_name.title()} {sell_price} puana satıldı!")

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

            # Ünvanı owned_titles listesine ekle
            if item_name not in user_data.get("owned_titles", []):
                user_data["owned_titles"].append(item_name)

            user_data["points"] -= title_data["price"]
            user_data["title"] = item_name
            self.save_data()
            await self.send_whisper_chunked(user.id, f"✅ {item_name.title()} ünvanını satın aldınız ve aktif ettiniz!")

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
        profile_text += f"📊 Seviye: {target_data.get('level', 1)} (Deneyim: {target_data.get('experience', 0)})\n"
        profile_text += f"👑 Ünvan: {titles[target_data['title']]['male' if target_data['gender'] == 'male' else 'female']}\n"
        profile_text += f"🚻 Cinsiyet: {'Erkek' if target_data['gender'] == 'male' else 'Kadın'}\n"
        profile_text += f"🦘 Hayvan sayısı: {len(target_data['animals'])}\n"

        # Evlilik durumu
        married_to = None
        marriage_ring = None
        is_divorced = False

        # Aktif evlilik kontrol et
        for marriage in self.data["marriages"].values():
            if (target_data.get("username") and target_data["username"].lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()] 
                and marriage.get("status") == "active"):
                partner = marriage["user2"] if marriage["user1"].lower() == target_data["username"].lower() else marriage["user1"]
                married_to = partner
                marriage_ring = target_data.get("marriage_ring")
                break

        # Boşanmış mı kontrol et
        if not married_to:
            for marriage in self.data["marriages"].values():
                if (target_data.get("username") and target_data["username"].lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()] 
                    and marriage.get("status") == "divorced"):
                    is_divorced = True
                    break

        if married_to:
            profile_text += f"💕 Evli: {married_to}"
            if marriage_ring:
                profile_text += f" 💍 ({marriage_ring.title()})"
            profile_text += "\n"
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
        has_ring = None
        for ring in rings.keys():
            if ring in user_data.get("items", {}) and user_data["items"][ring] > 0:
                has_ring = ring
                break

        if not has_ring:
            await self.send_whisper_chunked(user.id, "❌ Evlenmek için önce yüzük satın almalısınız! (!market yüzük)")
            return

        # Zaten evli mi kontrol et
        for marriage in self.data["marriages"].values():
            if (user.username.lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()] 
                and marriage.get("status") == "active"):
                await self.send_whisper_chunked(user.id, "❌ Zaten evlisiniz!")
                return

        # Hedef kullanıcı evli mi kontrol et
        for marriage in self.data["marriages"].values():
            if (target_username.lower() in [marriage.get("user1", "").lower(), marriage.get("user2", "").lower()]
                and marriage.get("status") == "active"):
                await self.send_whisper_chunked(user.id, f"❌ {target_username} zaten evli!")
                return

        # Evlenme teklifi gönder
        marriage_id = f"{user.username}_{target_username}_{int(time.time())}"
        self.data["marriages"][marriage_id] = {
            "user1": user.username,
            "user2": target_username,
            "status": "pending",
            "timestamp": time.time(),
            "ring": has_ring
        }
        self.save_data()

        await self.highrise.chat(f"💍 {user.username}, {target_username} kullanıcısına {has_ring.title()} ile evlenme teklifi etti!\n{target_username}, kabul etmek için !kabul_et {user.username} yazın!")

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

        await self.send_whisper_chunked(user.id, f"💔 {married_to} ile boşanmak istediğinizden emin misiniz?\n!evet veya !hayır yazın!")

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

            # Her iki kullanıcının da divorced durumunu temizle ve marriage_ring sil
            for uid, data in self.data["users"].items():
                if data.get("username", "").lower() in [user.username.lower(), partner_name.lower()]:
                    if "divorced" in data:
                        del data["divorced"]
                    data["marriage_ring"] = None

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
                response = await self.highrise.get_room_users()
                user_position = None

                for room_user, position in response.content:
                    if room_user.id == user.id:
                        user_position = position
                        break

                if user_position:
                    # Pozisyonu kaydet
                    self.bot_position = user_position

                    # Bot'u kullanıcının yanına ışınla
                    await self.highrise.teleport(self.highrise.my_id, user_position)
                    await self.send_whisper_chunked(user.id, "✅ Yanınıza geldim ve pozisyonunu kaydettim!")
                else:
                    await self.send_whisper_chunked(user.id, "❌ Pozisyonunuz algılanamadı!")
            except Exception as e:
                await self.send_whisper_chunked(user.id, f"❌ Teleport başarısız: {str(e)}")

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

    async def accept_marriage(self, user: User, message: str):
        """Evlenme kabul etme"""
        parts = message.split()
        if len(parts) < 2 or "@" not in parts[1]:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !kabul_et @kullanıcı")
            return

        proposer_username = parts[1].replace("@", "")

        # Kullanıcıya gelen evlenme teklifini bul
        marriage_to_accept = None
        for marriage_id, marriage in self.data["marriages"].items():
            if (marriage.get("status") == "pending" and 
                marriage.get("user2").lower() == user.username.lower() and
                marriage.get("user1").lower() == proposer_username.lower()):
                marriage_to_accept = marriage_id
                break

        if not marriage_to_accept:
            await self.send_whisper_chunked(user.id, f"❌ {proposer_username} kullanıcısından evlenme teklifiniz bulunamadı!")
            return

        marriage_data = self.data["marriages"][marriage_to_accept]
        ring_used = marriage_data.get("ring", "gümüş yüzük")

        # Evliliği aktif yap
        self.data["marriages"][marriage_to_accept]["status"] = "active"

        # Her iki kullanıcının da divorced durumunu temizle, yüzük sil ve marriage_ring ekle
        for uid, data in self.data["users"].items():
            if data.get("username", "").lower() == proposer_username.lower():
                if "divorced" in data:
                    del data["divorced"]
                data["marriage_ring"] = ring_used
                # Yüzük sil
                if ring_used in data.get("items", {}) and data["items"][ring_used] > 0:
                    data["items"][ring_used] -= 1
                    if data["items"][ring_used] <= 0:
                        del data["items"][ring_used]
            elif data.get("username", "").lower() == user.username.lower():
                if "divorced" in data:
                    del data["divorced"]
                data["marriage_ring"] = ring_used

        self.save_data()

        await self.highrise.chat(f"💕 {proposer_username} ve {user.username} {ring_used.title()} ile evlendi! Tebrikler! 🎉")

    async def inventory_command(self, user: User):
        """Çanta komutu"""
        user_data = self.get_user_data(user.id)

        if not user_data.get("items"):
            await self.send_whisper_chunked(user.id, "🎒 Çantanız boş! Market'ten item satın alabilirsiniz.")
            return

        inventory_text = "🎒 ÇANTANIZ 🎒\n\n"
        has_items = False

        for item_name, count in user_data["items"].items():
            if count > 0:  # Sadece 0'dan fazla olan itemleri göster
                has_items = True
                item_data = None

                # Sandık kontrolü
                if item_name == "basit_sandık":
                    inventory_text += f"📦 {item_name.title()}: {count}x\n"
                    inventory_text += f"   Avlanırken %5 şansla bulunur\n"
                    inventory_text += f"   !kullan basit_sandık ile aç\n"
                    inventory_text += f"   Efsanevi hayvan, item, ünvan, yüzük veya 10K puan çıkar!\n\n"
                    continue
                elif item_name == "mega_sandık":
                    inventory_text += f"🎁 {item_name.title()}: {count}x\n"
                    inventory_text += f"   Bota 100+ gold gönder = Mega Sandık kazan!\n"
                    inventory_text += f"   !kullan mega_sandık ile aç\n"
                    inventory_text += f"   İmparator ünvanı, en pahalı item/yüzük veya 5M puan çıkar!\n\n"
                    continue

                # Item türünü bul
                if item_name in market_items:
                    item_data = market_items[item_name]
                elif item_name in rings:
                    item_data = rings[item_name]

                if item_data:
                    sell_price = int(item_data["price"] * 0.7)
                    inventory_text += f"🛡️ {item_name.title()}: {count}x (Satış: {sell_price})\n"
                    if "power_boost" in item_data:
                        inventory_text += f"   Güç bonusu: +{item_data['power_boost']}\n"
                    inventory_text += f"   {item_data['description']}\n\n"

        if not has_items:
            await self.send_whisper_chunked(user.id, "🎒 Çantanız boş! Market'ten item satın alabilirsiniz.")
            return

        inventory_text += "💡 Kullanım: !tak [item] [hayvan] | !çıkar [item] [hayvan] | !sat [item]"
        await self.send_whisper_chunked(user.id, inventory_text)

    async def equip_item_command(self, user: User, message: str):
        """Item takma komutu"""
        parts = message.split()
        if len(parts) < 3:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !tak [item] [hayvan]\nÖrnek: !tak kılıç aslan")
            return

        user_data = self.get_user_data(user.id)
        item_name = parts[1].lower()
        animal_name = " ".join(parts[2:]).lower()

        # Item kontrolü
        if item_name not in user_data.get("items", {}) or user_data["items"][item_name] <= 0:
            await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} itemin yok!")
            return

        # Hayvan kontrolü
        if animal_name not in user_data.get("team", []):
            await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} takımınızda değil!")
            return

        # Equipped items sistemi ekle
        if "equipped_items" not in user_data:
            user_data["equipped_items"] = {}

        if animal_name not in user_data["equipped_items"]:
            user_data["equipped_items"][animal_name] = []

        # Maksimum item sayısı kontrolü
        if len(user_data["equipped_items"][animal_name]) >= 3:
            await self.send_whisper_chunked(user.id, f"❌ {animal_name.title()} hayvanına maksimum 3 item takabilirsiniz!")
            return

        # Zaten takılmış mı kontrol et
        if item_name in user_data["equipped_items"][animal_name]:
            await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} zaten {animal_name.title()} hayvanına takılmış!")
            return

        # Item tak
        user_data["equipped_items"][animal_name].append(item_name)
        user_data["items"][item_name] -= 1
        if user_data["items"][item_name] <= 0:
            del user_data["items"][item_name]

        self.save_data()
        await self.send_whisper_chunked(user.id, f"✅ {item_name.title()} {animal_name.title()} hayvanına takıldı!")

    async def sell_item_command(self, user: User, message: str):
        """Item satma komutu"""
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !sat [item]\nÖrnek: !sat kılıç")
            return

        user_data = self.get_user_data(user.id)
        item_name = " ".join(parts[1:]).lower()

        # Sandık satılamaz kontrolü
        if item_name == "basit_sandık":
            await self.send_whisper_chunked(user.id, "❌ Sandıklar satılamaz! !kullan basit_sandık ile açabilirsiniz.")
            return

        # Item kontrolü
        if item_name not in user_data.get("items", {}) or user_data["items"][item_name] <= 0:
            await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} itemin yok!")
            return

        # Fiyat hesaplama (%70 geri alma)
        sell_price = 0
        if item_name in market_items:
            sell_price = int(market_items[item_name]["price"] * 0.7)
        elif item_name in rings:
            sell_price = int(rings[item_name]["price"] * 0.7)

        if sell_price <= 0:
            await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} satılamaz!")
            return

        # Item sat
        user_data["items"][item_name] -= 1
        if user_data["items"][item_name] <= 0:
            del user_data["items"][item_name]

        user_data["points"] += sell_price
        self.save_data()

        await self.send_whisper_chunked(user.id, f"💰 {item_name.title()} {sell_price} puana satıldı!")

    async def use_item_command(self, user: User, message: str):
        """Item kullanma komutu (sandık açma)"""
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !kullan [item]\nÖrnek: !kullan basit_sandık veya !kullan mega_sandık")
            return

        user_data = self.get_user_data(user.id)
        item_name = " ".join(parts[1:]).lower()

        # Sandık kontrolü
        if item_name not in ["basit_sandık", "mega_sandık"]:
            await self.send_whisper_chunked(user.id, "❌ Sadece sandıkları kullanabilirsiniz! (basit_sandık, mega_sandık)")
            return

        # Sandık var mı kontrolü
        if item_name not in user_data.get("items", {}) or user_data["items"][item_name] <= 0:
            if item_name == "basit_sandık":
                await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} yok! Avlanarak bulabilirsiniz (%5 şans)")
            else:
                await self.send_whisper_chunked(user.id, f"❌ {item_name.title()} yok! Bota 100+ gold göndererek kazanabilirsiniz!")
            return

        # Sandık türüne göre aç
        if item_name == "basit_sandık":
            await self.open_basic_chest(user, user_data)
        elif item_name == "mega_sandık":
            await self.open_mega_chest(user, user_data)

    async def open_basic_chest(self, user: User, user_data: dict):
        """Basit sandık açma"""
        # Sandığı sil
        user_data["items"]["basit_sandık"] -= 1
        if user_data["items"]["basit_sandık"] <= 0:
            del user_data["items"]["basit_sandık"]

        # Rastgele kategori seç
        categories = ["hayvan", "item", "ünvan", "yüzük", "puan"]
        selected_category = random.choice(categories)

        result_msg = "📦 BASIT SANDIK AÇILDI! 📦\n\n"

        if selected_category == "hayvan":
            # Efsanevi hayvanlar
            legendary_animals = [name for name, data in animals.items() if data["rarity"] == "efsanevi"]
            selected_animal = random.choice(legendary_animals)

            if selected_animal in user_data["animals"]:
                user_data["animals"][selected_animal] += 1
            else:
                user_data["animals"][selected_animal] = 1

            result_msg += f"🐾 Efsanevi Hayvan: {selected_animal.title()}!\nHayvan koleksiyonunuza eklendi!"

        elif selected_category == "item":
            # İlk 5 item
            first_5_items = list(market_items.keys())[:5]
            selected_item = random.choice(first_5_items)

            if selected_item in user_data["items"]:
                user_data["items"][selected_item] += 1
            else:
                user_data["items"][selected_item] = 1

            result_msg += f"⚔️ İtem: {selected_item.title()}!\nÇantanıza eklendi!"

        elif selected_category == "ünvan":
            # İlk 2 ünvan (çırak hariç)
            available_titles = ["soylu", "baron"]  # İlk 2 ünvan
            selected_title = random.choice(available_titles)

            if selected_title not in user_data.get("owned_titles", []):
                user_data["owned_titles"].append(selected_title)
                result_msg += f"👑 Ünvan: {titles[selected_title]['male']}/{titles[selected_title]['female']}!\nÜnvan koleksiyonunuza eklendi!"
            else:
                # Zaten sahipse puan ver
                bonus_points = 5000
                user_data["points"] += bonus_points
                result_msg += f"👑 Ünvan: {titles[selected_title]['male']}/{titles[selected_title]['female']}!\nZaten sahipsiniz! +{bonus_points} bonus puan!"

        elif selected_category == "yüzük":
            # İlk 3 yüzük
            first_3_rings = list(rings.keys())[:3]
            selected_ring = random.choice(first_3_rings)

            if selected_ring in user_data["items"]:
                user_data["items"][selected_ring] += 1
            else:
                user_data["items"][selected_ring] = 1

            result_msg += f"💍 Yüzük: {selected_ring.title()}!\nÇantanıza eklendi!"

        elif selected_category == "puan":
            # 10,000 puan
            bonus_points = 10000
            user_data["points"] += bonus_points
            result_msg += f"💰 Puan: {bonus_points} puan!\nHesabınıza eklendi!"

        result_msg += f"\n\n💎 Yeni bakiyeniz: {user_data['points']} puan"

        self.save_data()
        await self.send_whisper_chunked(user.id, result_msg)
        await self.highrise.chat(f"📦 {user.username} bir Basit Sandık açtı!")

    async def open_mega_chest(self, user: User, user_data: dict):
        """Mega sandık açma"""
        # Sandığı sil
        user_data["items"]["mega_sandık"] -= 1
        if user_data["items"]["mega_sandık"] <= 0:
            del user_data["items"]["mega_sandık"]

        # Rastgele kategori seç (en pahalı olanlar)
        categories = ["ünvan", "item", "yüzük", "puan"]
        selected_category = random.choice(categories)

        result_msg = "🎁 MEGA SANDIK AÇILDI! 🎁\n\n"

        if selected_category == "ünvan":
            # İmparator ünvanı ver
            if "imparator" not in user_data.get("owned_titles", []):
                user_data["owned_titles"].append("imparator")
                result_msg += f"👑 İMPARATOR ÜNVANI!\nÜnvan koleksiyonunuza eklendi!"
            else:
                # Zaten sahipse 5M puan ver
                bonus_points = 5000000
                user_data["points"] += bonus_points
                result_msg += f"👑 İmparator Ünvanı!\nZaten sahipsiniz! +{bonus_points:,} bonus puan!"

        elif selected_category == "item":
            # En pahalı item (son item)
            item_names = list(market_items.keys())
            selected_item = item_names[-1]  # En son item en pahalısı

            if selected_item in user_data["items"]:
                user_data["items"][selected_item] += 1
            else:
                user_data["items"][selected_item] = 1

            result_msg += f"⚔️ Premium İtem: {selected_item.title()}!\nÇantanıza eklendi!"

        elif selected_category == "yüzük":
            # En pahalı yüzük (son yüzük)
            ring_names = list(rings.keys())
            selected_ring = ring_names[-1]  # En son yüzük en pahalısı

            if selected_ring in user_data["items"]:
                user_data["items"][selected_ring] += 1
            else:
                user_data["items"][selected_ring] = 1

            result_msg += f"💍 Premium Yüzük: {selected_ring.title()}!\nÇantanıza eklendi!"

        elif selected_category == "puan":
            # 5 milyon puan
            bonus_points = 5000000
            user_data["points"] += bonus_points
            result_msg += f"💰 MEGA PUAN: {bonus_points:,} puan!\nHesabınıza eklendi!"

        result_msg += f"\n\n💎 Yeni bakiyeniz: {user_data['points']:,} puan"

        self.save_data()
        await self.send_whisper_chunked(user.id, result_msg)
        await self.highrise.chat(f"🎁 {user.username} bir MEGA SANDIK açtı!")

    def calculate_animal_power(self, user_data, animal_name):
        """Hayvanın toplam gücünü hesapla (item bonusları dahil)"""
        base_power = animals[animal_name]["power"]
        total_power = base_power

        # Equipped itemler kontrolü
        if "equipped_items" in user_data and animal_name in user_data["equipped_items"]:
            for item_name in user_data["equipped_items"][animal_name]:
                if item_name in market_items:
                    total_power += market_items[item_name]["power_boost"]

        return total_power

    async def duel_command(self, user: User, message: str):
        """Düello komutu"""
        parts = message.split()
        if len(parts) < 3 or "@" not in parts[1]:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !düello @kullanıcı [puan]\nÖrnek: !düello @Asterace 500")
            return

        # Aktif düello kontrolü
        if self.active_duels:
            await self.send_whisper_chunked(user.id, "❌ Şu anda başka bir düello devam ediyor! Lütfen bekleyin.")
            return

        # Cooldown kontrolü
        current_time = time.time()
        if user.id in self.duel_cooldowns:
            time_left = 300 - (current_time - self.duel_cooldowns[user.id])  # 5 dakika = 300 saniye
            if time_left > 0:
                minutes = int(time_left // 60)
                seconds = int(time_left % 60)
                await self.send_whisper_chunked(user.id, f"⏰ Henüz düello yapamazsınız! {minutes}:{seconds:02d} bekleyin.")
                return

        target_username = parts[1].replace("@", "")
        try:
            bet_amount = int(parts[2])
        except ValueError:
            await self.send_whisper_chunked(user.id, "❌ Geçerli bir puan miktarı girin!")
            return

        if bet_amount <= 0:
            await self.send_whisper_chunked(user.id, "❌ Puan miktarı 0'dan büyük olmalı!")
            return

        user_data = self.get_user_data(user.id)

        # Puan kontrolü
        if user_data["points"] < bet_amount:
            await self.send_whisper_chunked(user.id, f"❌ Yeterli puanınız yok! (Sahip olduğunuz: {user_data['points']})")
            return

        # Takım kontrolü
        if not user_data.get("team"):
            await self.send_whisper_chunked(user.id, "❌ Düello için takımınızda en az 1 hayvan olmalı!")
            return

        # Hedef kullanıcı kontrolü
        target_user_data = None
        for uid, data in self.data["users"].items():
            if data.get("username", "").lower() == target_username.lower():
                target_user_data = data
                break

        if not target_user_data:
            await self.send_whisper_chunked(user.id, f"❌ {target_username} kullanıcısı bulunamadı!")
            return

        if target_user_data["points"] < bet_amount:
            await self.send_whisper_chunked(user.id, f"❌ {target_username} kullanıcısının yeterli puanı yok!")
            return

        if not target_user_data.get("team"):
            await self.send_whisper_chunked(user.id, f"❌ {target_username} kullanıcısının takımında hayvan yok!")
            return

        # Düello isteği oluştur
        duel_id = f"{user.username}_{target_username}_{int(time.time())}"
        self.duel_requests[duel_id] = {
            "challenger": user.username,
            "target": target_username,
            "bet": bet_amount,
            "timestamp": time.time()
        }

        await self.highrise.chat(f"⚔️ {user.username}, {target_username} kullanıcısına {bet_amount} puanlık düello teklif etti!\n{target_username}, kabul etmek için !onayla - reddetmek için !reddet yazın!")

    async def accept_duel(self, user: User, message: str):
        """Düello kabul etme"""
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !onayla @kullanıcı")
            return

        challenger_username = parts[1].replace("@", "")

        # Kullanıcıya gelen düello teklifini bul
        duel_to_accept = None
        for duel_id, duel in list(self.duel_requests.items()):
            if duel["target"].lower() == user.username.lower() and duel["challenger"].lower() == challenger_username.lower():
                duel_to_accept = duel_id
                break

        if not duel_to_accept:
            await self.send_whisper_chunked(user.id, f"❌ {challenger_username} kullanıcısından size düello teklifi yapılmamış!")
            return

        duel_data = self.duel_requests[duel_to_accept]
        del self.duel_requests[duel_to_accept]

        # Düelloyu başlat
        await self.start_duel(duel_data["challenger"], user.username, duel_data["bet"])

    async def reject_duel(self, user: User, message: str):
        """Düello reddetme"""
        parts = message.split()
        if len(parts) < 2:
            await self.send_whisper_chunked(user.id, "❌ Kullanım: !reddet @kullanıcı")
            return

        challenger_username = parts[1].replace("@", "")

        # Kullanıcıya gelen düello teklifini bul
        duel_to_reject = None
        for duel_id, duel in list(self.duel_requests.items()):
            if duel["target"].lower() == user.username.lower() and duel["challenger"].lower() == challenger_username.lower():
                duel_to_reject = duel_id
                break

        if not duel_to_reject:
            await self.send_whisper_chunked(user.id, f"❌ {challenger_username} kullanıcısından size düello teklifi yapılmamış!")
            return

        del self.duel_requests[duel_to_reject]
        await self.highrise.chat(f"❌ @{user.username}, @{challenger_username} kullanıcısının düello teklifini reddetti!")

    async def start_duel(self, challenger_username, target_username, bet_amount):
        """Düello başlatma"""
        # Kullanıcı verilerini al
        challenger_data = None
        target_data = None
        challenger_id = None
        target_id = None

        for uid, data in self.data["users"].items():
            if data.get("username", "").lower() == challenger_username.lower():
                challenger_data = data
                challenger_id = uid
            elif data.get("username", "").lower() == target_username.lower():
                target_data = data
                target_id = uid

        # Hayvan canlarını hesapla
        challenger_team = {}
        target_team = {}

        for animal in challenger_data["team"]:
            power = self.calculate_animal_power(challenger_data, animal)
            challenger_team[animal] = {"hp": power * 3, "max_hp": power * 3, "power": power}

        for animal in target_data["team"]:
            power = self.calculate_animal_power(target_data, animal)
            target_team[animal] = {"hp": power * 3, "max_hp": power * 3, "power": power}

        # Aktif düello oluştur
        duel_id = f"duel_{challenger_username}_{target_username}_{int(time.time())}"
        self.active_duels[duel_id] = {
            "challenger": {
                "username": challenger_username,
                "user_id": challenger_id,
                "team": challenger_team,
                "turn": True
            },
            "target": {
                "username": target_username,
                "user_id": target_id,
                "team": target_team,
                "turn": False
            },
            "bet": bet_amount,
            "turn_start": time.time()
        }

        # Düello mesajı (kısa versiyon)
        duel_msg = f"⚔️ DÜELLO BAŞLADI! ⚔️\n{challenger_username} vs {target_username}\n💰 Bahis: {bet_amount} puan"
        await self.highrise.chat(duel_msg)

        # Takım bilgilerini ayrı mesajlarda gönder
        challenger_msg = f"🔴 {challenger_username} Takımı: {len(challenger_team)} hayvan"
        target_msg = f"🔵 {target_username} Takımı: {len(target_team)} hayvan"
        turn_msg = f"🎯 Sıra: {challenger_username}\n!saldır veya !savun yazın! (40 saniye)"

        await asyncio.sleep(0.5)
        await self.highrise.chat(challenger_msg)
        await asyncio.sleep(0.5)  
        await self.highrise.chat(target_msg)
        await asyncio.sleep(0.5)
        await self.highrise.chat(turn_msg)

    async def duel_action(self, user: User, message: str):
        """Düello aksiyonu"""
        action = message.split()[0].lower()

        # Aktif düello bul
        user_duel = None
        for duel_id, duel in self.active_duels.items():
            if ((duel["challenger"]["username"].lower() == user.username.lower() and duel["challenger"]["turn"]) or
                (duel["target"]["username"].lower() == user.username.lower() and duel["target"]["turn"])):
                user_duel = duel_id
                break

        if not user_duel:
            await self.send_whisper_chunked(user.id, "❌ Aktif düellonuz yok veya sıranız değil!")
            return

        duel = self.active_duels[user_duel]

        # Turn timeout kontrolü
        if time.time() - duel["turn_start"] > 40:
            await self.end_duel_timeout(user_duel, user.username)
            return

        # Aksiyon işle
        if action == "!saldır":
            await self.process_attack(user_duel, user.username)
        elif action == "!savun":
            await self.process_defend(user_duel, user.username)

    async def process_attack(self, duel_id, attacker_username):
        """Saldırı işleme"""
        duel = self.active_duels[duel_id]

        if duel["challenger"]["username"].lower() == attacker_username.lower():
            attacker = duel["challenger"]
            defender = duel["target"]
        else:
            attacker = duel["target"]
            defender = duel["challenger"]

        # Saldıran hayvanları seç (ilk hayvan)
        attacking_animal = list(attacker["team"].keys())[0]
        defending_animal = list(defender["team"].keys())[0]

        # Hasar hesapla
        damage = attacker["team"][attacking_animal]["power"] + random.randint(-5, 15)
        damage = max(1, damage)  # Minimum 1 hasar

        # Hasar uygula
        defender["team"][defending_animal]["hp"] -= damage
        defender["team"][defending_animal]["hp"] = max(0, defender["team"][defending_animal]["hp"])

        result_msg = f"⚔️ {attacker['username']} saldırdı!\n"
        result_msg += f"{attacking_animal.title()} → {defending_animal.title()}: {damage} hasar!\n"
        result_msg += f"{defending_animal.title()}: {defender['team'][defending_animal]['hp']}/{defender['team'][defending_animal]['max_hp']} HP"

        # Hayvan öldü mü?
        if defender["team"][defending_animal]["hp"] <= 0:
            result_msg += f"\n💀 {defending_animal.title()} öldü!"
            del defender["team"][defending_animal]

        await self.highrise.chat(result_msg)

        # Düello bitti mi kontrol et
        if not defender["team"]:
            await self.end_duel(duel_id, attacker["username"])
        else:
            await self.switch_turn(duel_id)

    async def process_defend(self, duel_id, defender_username):
        """Savunma işleme"""
        duel = self.active_duels[duel_id]

        result_msg = f"🛡️ {defender_username} savunmaya geçti! Bir sonraki tura %25 daha az hasar alacak."
        await self.highrise.chat(result_msg)

        # Turn değiştir
        await self.switch_turn(duel_id)

    async def switch_turn(self, duel_id):
        """Sıra değiştirme"""
        duel = self.active_duels[duel_id]

        # Sıra değiştir
        duel["challenger"]["turn"] = not duel["challenger"]["turn"]
        duel["target"]["turn"] = not duel["target"]["turn"]
        duel["turn_start"] = time.time()

        current_player = duel["challenger"]["username"] if duel["challenger"]["turn"] else duel["target"]["username"]

        turn_msg = f"🎯 Sıra: {current_player}\n!saldır veya !savun yazın! (40 saniye)"
        await self.highrise.chat(turn_msg)

    async def end_duel(self, duel_id, winner_username):
        """Düello bitirme"""
        duel = self.active_duels[duel_id]
        loser_username = duel["target"]["username"] if winner_username == duel["challenger"]["username"] else duel["challenger"]["username"]

        # Cooldown'ları başlat
        current_time = time.time()
        self.duel_cooldowns[duel["challenger"]["user_id"]] = current_time
        self.duel_cooldowns[duel["target"]["user_id"]] = current_time

        # Puanları güncelle
        for uid, data in self.data["users"].items():
            if data.get("username", "").lower() == winner_username.lower():
                data["points"] += duel["bet"]
                # Deneyim ekle
                data["experience"] += 50
                if self.calculate_level_up(data):
                    await self.highrise.chat(f"📈 {winner_username} seviye atladı! Yeni seviye: {data['level']}")
            elif data.get("username", "").lower() == loser_username.lower():
                data["points"] -= duel["bet"]
                data["points"] = max(0, data["points"])

        self.save_data()
        del self.active_duels[duel_id]

        await self.highrise.chat(f"🏆 DÜELLO BİTTİ!\n🥇 Kazanan: {winner_username}\n💰 {duel['bet']} puan kazandı!")

    async def end_duel_timeout(self, duel_id, timeout_username):
        """Zaman aşımı ile düello bitirme"""
        duel = self.active_duels[duel_id]
        winner_username = duel["target"]["username"] if timeout_username == duel["challenger"]["username"] else duel["challenger"]["username"]

        await self.end_duel(duel_id, winner_username)
        await self.highrise.chat(f"⏰ {timeout_username} zaman aşımına uğradı! Düello kaybetti.")

    async def auto_info_messages(self):
        """50 saniyede bir otomatik bilgi mesajları gönder"""
        info_messages = [
            "🎮 !yardım yazarak tüm komutları görebilirsiniz!",
            "🏹 !av komutu ile avlanıp hayvan toplayabilirsiniz! (1 dakika cooldown)",
            "🦁 !zoo komutu ile hayvan koleksiyonunuzu yönetebilirsiniz!",
            "⚔️ !düello komutu ile diğer oyuncularla düello yapabilirsiniz!",
            "🎰 DM'den !slot [bahis] yazarak slot oynayabilirsiniz! (50-10,000 puan)",
            "💰 DM'den !daily yazarak günlük ödülünüzü alın! (24 saat cooldown)",
            "💍 !market yüzük ile evlilik yüzüğü satın alabilirsiniz!",
            "👑 !market ünvan ile farklı ünvanlar satın alabilirsiniz!",
            "🛡️ !çanta ile itemlerinizi görüp hayvanlarınıza takabilirsiniz!",
            "💸 !puan_gönder ile diğer oyunculara puan gönderebilirsiniz!",
            "📈 Hayvan avlayarak deneyim kazanın ve seviye atlayın!",
            "⚡ !çıkar komutu ile hayvanlarınızdan item çıkarabilirsiniz!",
            "🎯 Slot'ta %10 jackpot şansı! MEGA JACKPOT için şansınızı deneyin!",
            "📦 Avlanırken %5 şansla Basit Sandık bulabilirsiniz!",
            "🎁 !kullan basit_sandık ile sandığınızı açıp ödülünüzü alın!",
            "💎 MEGA SANDIK: Bota 100+ gold gönder ve mega sandık kazan!",
            "🎁 Mega Sandık'tan imparator ünvanı, en pahalı itemler veya 5M puan çıkar!",
            "📋 !slist ile sandık fiyatlarını ve özelliklerini görün!",
            "💰 DM'den !yardım ve !bilgi komutlarını da kullanabilirsiniz!"
        ]

        while True:
            await asyncio.sleep(50)  # 50 saniye bekle
            try:
                message = random.choice(info_messages)
                await self.highrise.chat(f"💡 {message}")
            except Exception:
                pass  # Hata durumunda devam et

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

    async def show_chest_list(self, user: User):
        """Sandık listesi ve fiyatlarını göster"""
        chest_text = """🎁 SANDIK LİSTESİ VE FİYATLARI 🎁

📦 Basit Sandık: ÜCRETSİZ
• Avlanırken %5 şansla bulunur
• İçerik: Efsanevi hayvan, item, ünvan, yüzük veya 10K puan

🎁 Mega Sandık: 100 GOLD
• Bota 100+ gold gönder = Mega Sandık kazan!
• İçerik: İmparator ünvanı, en pahalı item/yüzük veya 5M puan

💡 Sandıkları !kullan [sandık_ismi] ile açabilirsiniz!
Örnek: !kullan mega_sandık"""
        await self.send_whisper_chunked(user.id, chest_text)

    async def info_command(self, user: User):
        """Bilgi komutu"""
        info_text = """💡 BOT BİLGİLERİ 💡
Bu bot, @Atknz tarafından kodlanmış owo tarzı avcılık oyunu botudur.
Temel özellikleri şunlardır:
- Hayvan avlama ve toplama sistemi
- Takım yönetimi ve hayvanlara item takma/çıkarma
- Market sistemi ile item, ünvan ve yüzük satın alma
- Ünvan sistemi ve ünvan değiştirme
- Seviye sistemi ve deneyim kazanma
- Oyuncular arası puan transferi
- Evlilik ve boşanma sistemi (yüzük bilgisi ile)
- Düello sistemi ile oyuncular arası rekabet
- Puanlama sistemi ve profiller
- Admin komutları ile bot yönetimi
- Ünvana göre nadir hayvan yakalama bonusu
- MEGA SANDIK SİSTEMİ: 100+ gold gönder, mega sandık kazan!

Kullanabileceğiniz komutlar için !yardım yazın!
Seviye sistemi: Hayvan avlayarak deneyim kazanın!
Ünvan bonusu: Yüksek ünvanlar daha nadir hayvan yakalama şansı verir!
Mega Sandık: En değerli ödülleri içerir!"""
        await self.send_whisper_chunked(user.id, info_text)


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
    room_id = "685fe9208ab075915779c70e"
    bot_token = "96ecd496bcd8e8b3e75f54c9598dee120bb1cb0e28f8e7bcba0fc9ba274679dd"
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