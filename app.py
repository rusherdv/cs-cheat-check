import requests
from bs4 import BeautifulSoup
import telebot
import os

STEAM_API_KEY = ""
TELEGRAM_TOKEN = ""

# Create the bot
bot = telebot.TeleBot(TELEGRAM_TOKEN)

def extract_steamid(profile_url: str) -> str:
    """Extracts SteamID from a Steam profile URL"""
    if "steamcommunity.com/id/" in profile_url:
        vanity = profile_url.split("steamcommunity.com/id/")[1].strip("/")
        url = f"http://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/?key={STEAM_API_KEY}&vanityurl={vanity}"
        try:
            data = requests.get(url).json()
            return data["response"].get("steamid")
        except:
            return None
    elif "steamcommunity.com/profiles/" in profile_url:
        return profile_url.split("steamcommunity.com/profiles/")[1].strip("/")
    else:
        return None

def scrape_csst_stats(steamid: str):
    """Gets CS2 statistics from csst.at/leetify"""
    url = f"https://csst.at/{steamid}/leetify"
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=10)
        
        if resp.status_code != 200:
            print(f"HTTP Error: {resp.status_code}")
            return None

        soup = BeautifulSoup(resp.text, "html.parser")
        
        # Debug: save HTML to see the structure
        debug_file = "debug.html"
        with open(debug_file, "w", encoding="utf-8") as f:
            f.write(resp.text)

        stats = {}
        
        # Find the div with statistics grid
        grid_div = soup.find("div", class_="grid grid-rows-4 3xl:grid-rows-3 grid-flow-col gap-x-4 gap-y-2 justify-start")
        
        if not grid_div:
            print("Statistics grid not found")
            # Remove debug file before returning
            if os.path.exists(debug_file):
                os.remove(debug_file)
            return None
        
        # Search for each specific statistic
        for div in grid_div.find_all("div"):
            p_label = div.find("p", class_="text-xs")
            if not p_label:
                continue
                
            label = p_label.get_text().strip()
            
            # Search for the corresponding value
            if label == "AIM":
                value_p = div.find("p", class_=lambda x: x and ("text-orange-500" in x or "text-white" in x or "text-red-500" in x))
                if value_p:
                    stats["aim"] = float(value_p.get_text().strip())
                    
            elif label == "KD":
                value_p = div.find("p", class_=lambda x: x and ("text-orange-500" in x or "text-white" in x or "text-red-500" in x))
                if value_p:
                    stats["kd"] = float(value_p.get_text().strip())
                    
            elif label == "RATING":
                span_elem = div.find("span", class_="tooltip text-white")
                if span_elem:
                    # Extract the number, can have + or -
                    rating_text = span_elem.get_text().strip()
                    stats["rating"] = float(rating_text.replace("+", ""))
                    
            elif label == "PREAIM":
                value_p = div.find("p", class_=lambda x: x and ("text-red-500" in x or "text-orange-500" in x or "text-white" in x))
                if value_p:
                    # Extract the angle number (example: "4.43°")
                    preaim_text = value_p.get_text().strip().replace("°", "")
                    stats["preaim"] = float(preaim_text)
                    
            elif label == "TIME TO DMG":
                value_p = div.find("p", class_=lambda x: x and ("text-red-500" in x or "text-orange-500" in x or "text-white" in x))
                if value_p:
                    # Extract milliseconds number (example: "423ms")
                    ttd_text = value_p.get_text().strip().replace("ms", "")
                    stats["time_to_dmg"] = float(ttd_text)
                    
            elif label == "WINRATE":
                # For winrate, we look for the first percentage (all-time)
                spans = div.find_all("span")
                for span in spans:
                    text = span.get_text().strip()
                    if "%" in text and text != "/":
                        stats["winrate"] = float(text.replace("%", ""))
                        break
                        
            elif label == "MATCHES":
                # Find the button with the number of matches
                button = div.find("button", class_="link text-white")
                if button:
                    stats["matches"] = int(button.get_text().strip())
                    
            elif label == "BANNED MATES":
                value_p = div.find("p", class_="text-white")
                if value_p:
                    banned_text = value_p.get_text().strip().replace("%", "")
                    stats["banned_mates"] = float(banned_text)
        
        # Verify we got at least some important data
        if not any(key in stats for key in ["kd", "aim", "rating"]):
            print("Could not extract valid statistics")
            # Remove debug file before returning
            if os.path.exists(debug_file):
                os.remove(debug_file)
            return None
        
        # Remove debug file after successful processing
        if os.path.exists(debug_file):
            os.remove(debug_file)
            
        return stats
        
    except Exception as e:
        print(f"Error scraping stats from csst.at: {e}")
        # Remove debug file in case of error
        debug_file = "debug.html"
        if os.path.exists(debug_file):
            os.remove(debug_file)
        return None

def analyze_stats(stats):
    """Analyzes statistics to detect possible cheaters based on csst.at data"""
    cheat_score = 0
    reasons = []
    
    # Check AIM (weight: 35 points max - very important)
    if "aim" in stats:
        if stats["aim"] > 99:
            cheat_score += 35
            reasons.append(f"🎯 AIM extremely high ({stats['aim']} - almost impossible naturally)")
        elif stats["aim"] > 98:
            cheat_score += 30
            reasons.append(f"🎯 AIM suspiciously high ({stats['aim']})")
        elif stats["aim"] > 96:
            cheat_score += 25
            reasons.append(f"🎯 AIM very high ({stats['aim']})")
        elif stats["aim"] > 93:
            cheat_score += 15
        elif stats["aim"] > 90:
            cheat_score += 10
    
    # Check PREAIM (weight: 50 points max - EXTREMELY important)
    if "preaim" in stats:
        if stats["preaim"] < 1.5:
            cheat_score += 50
            reasons.append(f"🚨 PREAIM impossibly low ({stats['preaim']}° - 100% aimbot)")
        elif stats["preaim"] < 3.0:
            cheat_score += 45
            reasons.append(f"🚨 PREAIM extremely low ({stats['preaim']}° - clear aimbot)")
        elif stats["preaim"] < 5.0:
            cheat_score += 35
            reasons.append(f"🚨 PREAIM very low ({stats['preaim']}° - highly indicative of aimbot)")
        elif stats["preaim"] < 8.0:
            cheat_score += 25
            reasons.append(f"⚠️ PREAIM low ({stats['preaim']}° - suspicious)")
        elif stats["preaim"] < 12.0:
            cheat_score += 15
    
    # Check TIME TO DAMAGE (weight: 45 points max - EXTREMELY important)
    if "time_to_dmg" in stats:
        if stats["time_to_dmg"] < 300:
            cheat_score += 45
            reasons.append(f"⚡ Time to Damage impossible ({stats['time_to_dmg']}ms - 100% triggerbot)")
        elif stats["time_to_dmg"] < 380:
            cheat_score += 40
            reasons.append(f"⚡ Time to Damage extremely fast ({stats['time_to_dmg']}ms - clear triggerbot)")
        elif stats["time_to_dmg"] < 430:
            cheat_score += 30
            reasons.append(f"⚡ Time to Damage very fast ({stats['time_to_dmg']}ms - highly indicative of triggerbot)")
        elif stats["time_to_dmg"] < 480:
            cheat_score += 20
            reasons.append(f"⚡ Time to Damage fast ({stats['time_to_dmg']}ms - suspicious)")
        elif stats["time_to_dmg"] < 520:
            cheat_score += 10
    
    # Check K/D (weight: 25 points max)
    if "kd" in stats:
        if stats["kd"] > 5.0:
            cheat_score += 25
            reasons.append(f"💀 K/D impossibly high ({stats['kd']})")
        elif stats["kd"] > 4.0:
            cheat_score += 20
            reasons.append(f"💀 K/D extremely high ({stats['kd']})")
        elif stats["kd"] > 3.0:
            cheat_score += 15
            reasons.append(f"💀 K/D very high ({stats['kd']})")
        elif stats["kd"] > 2.5:
            cheat_score += 10
        elif stats["kd"] > 2.0:
            cheat_score += 5
    
    # Check Winrate (weight: 20 points max)
    if "winrate" in stats:
        if stats["winrate"] > 95:
            cheat_score += 20
            reasons.append(f"🏆 Winrate impossible ({stats['winrate']}%)")
        elif stats["winrate"] > 90:
            cheat_score += 15
            reasons.append(f"🏆 Winrate extremely high ({stats['winrate']}%)")
        elif stats["winrate"] > 85:
            cheat_score += 10
            reasons.append(f"🏆 Winrate very high ({stats['winrate']}%)")
        elif stats["winrate"] > 80:
            cheat_score += 5
    
    # Check if played with cheaters (weight: 15 points max)
    if "banned_mates" in stats:
        if stats["banned_mates"] > 20.0:
            cheat_score += 15
            reasons.append(f"👥 Extreme percentage of banned teammates ({stats['banned_mates']}%)")
        elif stats["banned_mates"] > 10.0:
            cheat_score += 10
            reasons.append(f"👥 High percentage of banned teammates ({stats['banned_mates']}%)")
        elif stats["banned_mates"] > 5.0:
            cheat_score += 5
    
    # Bonus for combination of suspicious factors
    suspicious_count = len(reasons)
    if suspicious_count >= 4:
        cheat_score += 20  # Bonus for multiple indicators
    elif suspicious_count >= 3:
        cheat_score += 15
    elif suspicious_count >= 2:
        cheat_score += 10
    
    # Limit score to maximum 100
    cheat_percentage = min(cheat_score, 100)
    
    return cheat_percentage, reasons

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Welcome command"""
    welcome_text = """
🤖 Hello! I'm a bot to detect cheaters in CS2.

📋 Available commands:
/check <steam_profile_url> - Analyze Steam profile
/help - Show this help

📌 Example:
/check https://steamcommunity.com/id/yourprofile
"""
    bot.reply_to(message, welcome_text)

@bot.message_handler(commands=['help'])
def send_help(message):
    """Help command"""
    help_text = """
🔍 **CS2 CHEAT DETECTOR** 

🤖 I analyze Steam profiles using Leetify data to detect possible cheaters.

📊 **What I analyze:**
• 🎯 AIM - Aiming precision
• 💀 K/D - Kills/deaths ratio  
• ⭐ RATING - General score
• 🎪 PREAIM - Pre-aiming angle
• ⚡ TIME TO DAMAGE - Reaction speed
• 🏆 WINRATE - Win percentage
• 👥 BANNED MATES - Banned teammates

🚨 **Cheat Percentage:**
• 0-19%: ✅ CLEAN
• 20-39%: 🟡 CAUTION  
• 40-69%: ⚠️ SUSPICIOUS
• 70-100%: 🚨 HIGH RISK

⚠️ Accepted URL formats:
• https://steamcommunity.com/id/username
• https://steamcommunity.com/profiles/76561198...
"""
    bot.reply_to(message, help_text)

@bot.message_handler(commands=['check'])
def check_profile(message):
    """Command to verify a Steam profile"""
    try:
        # Get URL from command
        command_parts = message.text.split()
        if len(command_parts) < 2:
            bot.reply_to(message, "❌ Incorrect usage. Example:\n/check https://steamcommunity.com/id/yourprofile")
            return

        profile_url = command_parts[1]
        
        # Send "processing" message
        processing_msg = bot.reply_to(message, "🔄 Analyzing profile...")

        # Extract SteamID
        steamid = extract_steamid(profile_url)
        if not steamid:
            bot.edit_message_text("❌ Couldn't get SteamID. Verify that the URL is correct.", 
                                message.chat.id, processing_msg.message_id)
            return

        # Get statistics
        stats = scrape_csst_stats(steamid)
        if not stats:
            error_msg = f"❌ Couldn't get statistics from csst.at\n\n"
            error_msg += f"🔍 SteamID found: {steamid}\n"
            error_msg += f"🌐 URL verified: https://csst.at/{steamid}/leetify\n\n"
            error_msg += f"Possible causes:\n"
            error_msg += f"• Player has no CS2 matches registered in Leetify\n"
            error_msg += f"• csst.at is temporarily inaccessible\n"
            error_msg += f"• Profile doesn't have enough data"
            
            bot.edit_message_text(error_msg, message.chat.id, processing_msg.message_id)
            return

        # Analyze statistics
        cheat_percentage, suspicious_reasons = analyze_stats(stats)

        # Create response message with improved format
        response = f"📊 **CS2 CHEAT DETECTOR ANALYSIS**\n"
        
        # Show cheat percentage with emojis according to level
        if cheat_percentage >= 70:
            cheat_emoji = "🚨"
            cheat_status = "HIGH RISK"
        elif cheat_percentage >= 40:
            cheat_emoji = "⚠️"
            cheat_status = "SUSPICIOUS"
        elif cheat_percentage >= 20:
            cheat_emoji = "🟡"
            cheat_status = "CAUTION"
        else:
            cheat_emoji = "✅"
        command_parts = message.text.split()
        if len(command_parts) < 2:
            bot.reply_to(message, "❌ Uso incorrecto. Ejemplo:\n/check https://steamcommunity.com/id/tuperfil")
            return

        profile_url = command_parts[1]
        
        # Enviar mensaje de "procesando"
        processing_msg = bot.reply_to(message, "🔄 Analizando perfil...")

        # Extraer SteamID
        steamid = extract_steamid(profile_url)
        if not steamid:
            bot.edit_message_text("❌ No pude obtener el SteamID. Verifica que la URL sea correcta.", 
                                message.chat.id, processing_msg.message_id)
            return

        # Obtener estadísticas
        stats = scrape_csst_stats(steamid)
        if not stats:
            error_msg = f"❌ No pude obtener estadísticas de csst.at\n\n"
            error_msg += f"🔍 SteamID encontrado: {steamid}\n"
            error_msg += f"🌐 URL verificada: https://csst.at/{steamid}/leetify\n\n"
            error_msg += f"Posibles causas:\n"
            error_msg += f"• El jugador no tiene partidas de CS2 registradas en Leetify\n"
            error_msg += f"• csst.at está temporalmente inaccesible\n"
            error_msg += f"• El perfil no tiene datos suficientes"
            
            bot.edit_message_text(error_msg, message.chat.id, processing_msg.message_id)
            return

        # Analizar estadísticas
        cheat_percentage, suspicious_reasons = analyze_stats(stats)

        # Crear mensaje de respuesta con formato mejorado
        response = f"📊 **ANÁLISIS CS2 CHEAT DETECTOR**\n"
        response += f"━━━━━━━━━━\n\n"
        
        # Mostrar porcentaje de cheat con emojis según el nivel
        if cheat_percentage >= 70:
            cheat_emoji = "🚨"
            cheat_status = "ALTO RIESGO"
        elif cheat_percentage >= 40:
            cheat_emoji = "⚠️"
            cheat_status = "SOSPECHOSO"
        elif cheat_percentage >= 20:
            cheat_emoji = "🟡"
            cheat_status = "PRECAUCIÓN"
        else:
            cheat_emoji = "✅"
            cheat_status = "CLEAN"
            
        response += f"{cheat_emoji} **CHEAT PERCENTAGE: {cheat_percentage}%** ({cheat_status})\n\n"
        
        # Main statistics with averages
        response += f"📈 **DETAILED STATISTICS:**\n"

        if "aim" in stats:
            response += f"🎯 **AIM:** {stats['aim']}\n"
        
        if "kd" in stats:
            response += f"💀 **K/D:** {stats['kd']}\n"
        
        if "rating" in stats:
            response += f"⭐ **RATING:** {stats['rating']:+.1f}\n"
        
        if "preaim" in stats:
            response += f"🎪 **PREAIM:** {stats['preaim']}° (average: ~15°)\n"
        
        if "winrate" in stats:
            response += f"🏆 **WINRATE:** {stats['winrate']}%\n"
        
        if "time_to_dmg" in stats:
            response += f"⚡ **TIME TO DAMAGE:** {stats['time_to_dmg']}ms (average: ~500ms)\n"
        
        if "matches" in stats:
            response += f"🎮 **MATCHES:** {stats['matches']}\n"
        
        if "banned_mates" in stats:
            response += f"👥 **BANNED MATES:** {stats['banned_mates']}%\n"
        
        response += f"\n🔗 **Profile:** {profile_url}"

        # Edit the processing message with the result
        bot.edit_message_text(response, message.chat.id, processing_msg.message_id, parse_mode='Markdown')

    except Exception as e:
        print(f"Error in check_profile: {e}")
        bot.reply_to(message, f"❌ Unexpected error: {str(e)}")

@bot.message_handler(func=lambda message: True)
def handle_other_messages(message):
    """Handles messages that are not commands"""
    bot.reply_to(message, "🤔 I don't understand that message. Use /help to see available commands.")

if __name__ == "__main__":
    print("🤖 Starting CS2 Cheat Checker bot...")
    print("✅ Bot started successfully!")
    print("🔄 Waiting for messages... (Ctrl+C to stop)")
    
    try:
        bot.polling(non_stop=True)
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        print("👋 Closing application...")
