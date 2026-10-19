import json
import urllib.request
from datetime import datetime

bot_token = "8857983253:AAH3WW10c87FpkVbGWW4SYpN3U_a5x_qWwg"
chat_id = "5229036168"
url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

msg = f"""🌀 <b>BEYBLADE X: MONITOR & STOCK STATUS REPORT</b> 🌀
<i>Timestamp: {now_str} (Asia/Singapore)</i>

📦 <b>Latest Products, Drops & Pricing:</b>
• <b>UX-11 Starter Impact Drake 9-60LR</b>
  💰 ¥2,420 (~RM 99.00 - RM 115.00) | Integrated rubber dragon impact wings + Gunmetal string launcher
• <b>UX-12 Random Booster Vol. 5 (Ghost Circle 0-80GB)</b>
  💰 ¥1,400 (~RM 55.00 - RM 65.00) | Smooth Stamina perimeter blade + Gear Ball bit
• <b>UX-10 Customize Set U (Knight Mail 3-85BS & Ptera Swing 7-70RA)</b>
  💰 ¥4,950 (~RM 179.00 - RM 199.00) | 3-Blade competitive set with chain-bound shock absorption
• <b>UX-08 Starter Silver Wolf 3-80FB (Free Ball Stamina)</b>
  💰 ¥1,980 (~RM 79.90 - RM 89.90) | Free-spinning POM bearing ball bit stamina dominator
• <b>BX-00 SamuraiSaber 5-60K (Metal Coat: Samurai Blue)</b>
  💰 ¥2,640 (~RM 82.90 - RM 99.00) | JFA Japan National Team Special Edition
• <b>UX-19 Starter Bullet Griffon 3-70H (High/Heavy)</b>
  💰 ¥2,420 (~RM 85.90 - RM 99.90) | Unique Line perimeter attack starter
• <b>BX-38 Booster Crimson Garuda 4-70TP</b>
  💰 ¥1,400 (~RM 55.00 - RM 65.00) | Aerodynamic wing blade + Taper Point hybrid bit
• <b>BX-39 Random Booster: Shelter Drake Select (7-80GP)</b>
  💰 ¥1,400 (~RM 55.00 - RM 65.00) | 3-colorway Select defense series with Gear Point bit
• <b>UX-00 ScorpioSpear 0-70Z (Metal Coat: Magenta)</b>
  💰 App Battle Prize (¥1,800 equiv.) | Rare Bey Get Battle App Wave
• <b>BXC-21 KidHunt K4-70TK (Metal Coat: White)</b>
  💰 ¥2,600 (~RM 119.90) | CoroCoro × Detective Conan Kaito Kid Mail-Order (Deadline: Nov 17, 2026)
• <b>BX-52 Starter Luster Dragoon 6-60LC (Left-Spin)</b>
  💰 ¥2,300 (~RM 75.90 - RM 94.90) | Retail wave active with Low Cyclone bit & Long Winder L
• <b>BX-53 All-in-One Deluxe Set (Aero Pegasus 3-70A)</b>
  💰 ¥7,480 (~RM 329.90) | In stock at certified retail outlets & Toys"R"Us
• <b>CX-20 Customize Set C (Phoenix Force WHM-65MT)</b>
  💰 ¥6,600 (~RM 459.90) | Pre-orders open (Release: Nov 21, 2026)
• <b>BX-54 Booster SiegSuperion 0-70LP</b>
  💰 ¥1,600 (~RM 56.90 - RM 64.90) | November 2026 Release Lineup

🏆 <b>Promotional & Tournament Announcements:</b>
• <b>BEYBLADE X GP Final 2026 (Bangkok, Dec 2026):</b> Unified worldwide championship confirmed; Regular Class (6–12) & Open Class (6+). Tokyo GP winner seeded directly; commemorative prize BahamutBlitz BK1-50I Metal Coat.
• <b>Takara Tomy Asia Ver. 12th Edition Regulations:</b> Updated tournament format across MY/SG/TW/HK for G1/G2 autumn circuit.
• <b>Takara Tomy Supply & Restock Expansion:</b> Priority manufacturing surge to alleviate shortages on BX-53 and UX series.
• <b>GP 2027 Japan Championship & G1 Circuit:</b> Official circuit qualifiers announced for winter 2026.
• <b>Competitive Rules Meeting (Nov 1, 2026):</b> Takara Tomy testing competitive format updates.

🏪 <b>Sabah Store & Marketplace Status:</b>
• <b>Shopee (Litt Tak Shop 251957996):</b> Active stock for BX-52, BX-53, BX-56, CX-19.
• <b>Comets 1Borneo:</b> Ground floor store active with regular bi-weekly tournaments & G3 battles.
• <b>KK Toys & C Society:</b> Retail stocking available across KK outlets.
"""

payload = {
    "chat_id": chat_id,
    "text": msg,
    "parse_mode": "HTML",
    "disable_web_page_preview": True
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print("Telegram Send Status:", res.get("ok"))
except Exception as e:
    print("Telegram Send Error:", e)
