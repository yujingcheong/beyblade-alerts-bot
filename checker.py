import os
import re
import json
import logging
import ssl

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    import urllib.request

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8857983253:AAH3WW10c87FpkVbGWW4SYpN3U_a5x_qWwg")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "5229036168")

STATE_FILE = "seen_state.json"

FB_PAGES = [
    {
        "name": "Bandai - Litt Tak Sdn Bhd (Takara Tomy MY)",
        "url": "https://m.facebook.com/litttaksdnbhd/"
    },
    {
        "name": "C Society Suria Sabah",
        "url": "https://m.facebook.com/CsocietySuriaSabah"
    },
    {
        "name": "KK TOYS",
        "url": "https://m.facebook.com/KKTOYS"
    },
    {
        "name": "Comets 1Borneo",
        "url": "https://m.facebook.com/Comets1Borneo"
    }
]

# Tracked official product drops, known MSRPs, and releases
KNOWN_DROPS = [
    {
        "id": "BX-52",
        "title": "BX-52 Starter Luster Dragoon 6-60LC (Left-Spin)",
        "price": "RM 75.90 - RM 94.90 (MSRP: ¥2,300)",
        "status": "New Drop (Released October 10, 2026)",
        "details": "First left-spin BX Expand Blade with 6-60 ratchet and Low Cyclone Bit. Includes Long Winder Launcher L."
    },
    {
        "id": "BX-53",
        "title": "BX-53 All-in-One Stadium Set (Aero Pegasus)",
        "price": "RM 329.90",
        "status": "Late October 2026 Pre-Orders / Wave Allocation",
        "details": "Highly anticipated complete battle stadium set featuring exclusive Aero Pegasus."
    },
    {
        "id": "CX-19",
        "title": "CX-19 Random Booster: CrocoTread Select",
        "price": "RM 59.90 - RM 69.90",
        "status": "Active Wave / High Demand",
        "details": "Defense-type Select series with guaranteed CrocoTread parts across 3 randomized colorways."
    },
    {
        "id": "UX-21",
        "title": "UX-21 Hellsnether Deck Set",
        "price": "RM 129.90",
        "status": "Restocked across Toys R Us and Regional Hobby Outlets",
        "details": "Competitive 3-blade customization deck set."
    },
    {
        "id": "CX-00-EVA",
        "title": "CX-00 Evangelion Collaboration Deck Set",
        "price": "RM 219.90",
        "status": "Special Edition Release",
        "details": "Eva-themed Lock Chip paired with Arc, Brave, and Brush Blades."
    },
    {
        "id": "BX-56",
        "title": "BX-56 String Launcher L (White × Violet)",
        "price": "RM 49.90 (MSRP: ¥1,100)",
        "status": "New Release Drop (October 10, 2026)",
        "details": "Dedicated left-spin String Launcher tailored for BX-52 Luster Dragoon in White x Violet scheme."
    },
    {
        "id": "BXC-21",
        "title": "BXC-21 Kid.Hunt.Knuckle 4-70TK (Metallic Coat: White)",
        "price": "RM 119.90 (MSRP: ¥2,600)",
        "status": "Special Release Drop (October 15, 2026)",
        "details": "Limited edition CoroCoro exclusive variant featuring 4-70 ratchet and Trans Knife bit."
    },
    {
        "id": "PROMO-GP2026",
        "title": "BahamutBlitz BK1-50I (Metal Coat Edition)",
        "price": "Tournament Commemorative / Official Prize Drop",
        "status": "Promotional Announcement (Mid-October 2026)",
        "details": "Unveiled at Beyblade X GP 2026 Tokyo as the commemorative prize blade for the December 2026 GP Finals in Bangkok."
    },
    {
        "id": "CX-20",
        "title": "CX-20 Customize Set C (Phoenix Force WHM-65MT)",
        "price": "RM 459.90 (MSRP: ¥6,600 / Pre-order: $149 USD)",
        "status": "Upcoming November 21, 2026 Wave / Pre-Orders Live",
        "details": "Massive high-tier competitive deck bundle with rare customization ratchets and bits featuring Phoenix Force."
    },
    {
        "id": "BX-54",
        "title": "BX-54 Booster SiegSuperion 0-70LP",
        "price": "RM 56.90 - RM 64.90 (MSRP: ¥1,600)",
        "status": "Upcoming November 2026 Lineup Drop",
        "details": "High-velocity counter-attacker featuring the new Superion blade paired with 0-70 ratchet and Low Point (LP) bit."
    },
    {
        "id": "CX-00-TIGA",
        "title": "CX-00 Collaboration Starter: Tiga Rage FT3-60T",
        "price": "RM 89.90 - RM 99.90 (MSRP: ¥2,400)",
        "status": "New Tokusatsu Crossover Drop",
        "details": "Official Ultraman Tiga collaboration featuring exclusive Tiga Lock Chip, Flat Taper (FT) bit, and 3-60 ratchet."
    },
    {
        "id": "UX-22",
        "title": "UX-22 Unique Line System Expansion Wave",
        "price": "RM 89.90 - RM 109.90 (MSRP: ¥2,420)",
        "status": "Pre-Orders & Allocations Open (December 2026 Release)",
        "details": "Next-generation UX blade with external perimeter metal distribution, engineered for high-recoil stamina battles."
    },
    {
        "id": "CX-21",
        "title": "CX-21 Random Booster Vol. 12 (6 Types)",
        "price": "RM 52.90 per pack / RM 310.00 confirmed set (MSRP: ¥1,400)",
        "status": "Lineup Announcement (Winter 2026 / Early 2027)",
        "details": "Full Custom Line (CX) expand blade variations including rare prize assist ratchets and new bit colorways."
    },
    {
        "id": "TRU-MY-BX53-STOCK",
        "title": "BX-53 All-in-One Stadium Set (Aero Pegasus 3-70A) - Toys\"R\"Us & Retail Wave",
        "price": "RM 329.90 (MSRP: ¥7,480)",
        "status": "Late October 2026 Store Allocation Arrival",
        "details": "Flagship complete battle set featuring the exclusive Aero Pegasus 3-70A, WizardArrow 2.0 4-80B, KnightShield 2.0 3-80N, redesigned battle stadium, and winder launchers."
    },
    {
        "id": "HASBRO-2026-PRICE",
        "title": "Hasbro Beyblade X 2026 Retail & Tariff Price Restructure",
        "price": "Boosters: ~$9.99 USD | Starters: ~$12.99 - $14.99 USD | Dual Sets: ~$17.99 - $35.00 USD",
        "status": "Hasbro / Retail Pricing Announcement",
        "details": "Updated official MSRP tiers rolled out across major retailers (Amazon, Walmart, Target) reflecting 2026 manufacturing and tariff adjustments."
    },
    {
        "id": "TTM-PREORDERS-NOV",
        "title": "CX-20 Customize Set C (Phoenix Force) & BX-54 SiegSuperion Pre-Order Batch",
        "price": "CX-20: ¥6,600 (RM 459.90) | BX-54: ¥1,600 (RM 59.90)",
        "status": "Pre-Orders Live / Late November 2026 Allocation",
        "details": "Takara Tomy Mall and regional export vendors (AmiAmi, PlazaJapan) confirm delivery schedules for the 72-combination Phoenix Force WHM-65MT set and SiegSuperion 0-70LP."
    },
    {
        "id": "PROMO-BANGKOK-GP2026",
        "title": "Beyblade X GP 2026 Bangkok Finals Commemorative Prize Gear",
        "price": "Official Tournament Commemorative Prize",
        "status": "December 2026 Championship Announcement",
        "details": "Takara Tomy unveils the limited commemorative BahamutBlitz BK1-50I (Metal Coat Edition) prize gear allocations for the December 2026 Bangkok Grand Prix Finals."
    },
    {
        "id": "CORO-CLOCK-MIRAGE",
        "title": "Clock Mirage 4-55S (Monthly CoroCoro Exclusive Reader Campaign)",
        "price": "¥1,980 (~RM 89.90) / Reader Ticket",
        "status": "Newly Announced (October 2026 Issue) / Late December 2026 Distribution",
        "details": "Unveiled in Monthly CoroCoro Comic! Elite Stamina-type blade with new 4-55 ratchet and S (Spike/Sharp) bit variant. Mail-in reader applications open through late 2026."
    },
    {
        "id": "CONAN-KIDHUNT-K470TK",
        "title": "KidHunt K4-70TK Metal Coat: White (Detective Conan × Kaito Kid Special Edition)",
        "price": "¥2,600 (RM 119.90)",
        "status": "Active Reader Mail-Order Application (Deadline: November 17, 2026)",
        "details": "Official crossover with Detective Conan! Features Hunt Main Blade, K (Knuckle) Assist Blade, Lock Chip: Kid, height-adjustable Trans Kick (TK) Bit, bundled with Detective Conan PR promo card."
    },
    {
        "id": "GP-BANGKOK-2026-RULES",
        "title": "Beyblade X Grand Prix Final 2026 (Bangkok, Dec 12–13, 2026) Rules & Schedule",
        "price": "Tournament Qualified Entry / Official Circuit Merchandise",
        "status": "Major Event & Tournament Announcement (October 2026 Briefing)",
        "details": "Takara Tomy finalized official rules and tournament formats for the Grand Prix 2026 Finals in Bangkok, Thailand. Exclusive BahamutBlitz BK1-50I (Metal Coat Edition) prize allocations confirmed for finalists."
    },
    {
        "id": "HASBRO-WAVE4-2026",
        "title": "Hasbro Beyblade X Wave 4 / Fall 2026 Retail Drop (Roar Tyranno & Gale Wyvern)",
        "price": "Starters: $12.99 USD (~RM 58.00) | Dual Packs: $19.99 USD (~RM 89.00)",
        "status": "In Stock / Shipping across Target, Walmart & Amazon",
        "details": "Hasbro international expansion wave bringing localized Western packaging for Roar Tyranno 9-60GF, Bite Croc, and Gale Wyvern 5-80O with stadium-ready launcher sets."
    },
    {
        "id": "BX-55-WINTER-TEASER",
        "title": "BX-55 Booster (Winter 2026 Lineup Announcement)",
        "price": "MSRP: ¥1,600 - ¥2,400 (TBA)",
        "status": "Upcoming Lineup Announcement (December 2026 / Early 2027)",
        "details": "Takara Tomy teases the upcoming BX-55 release following November's SiegSuperion 0-70LP, introducing next-generation gear ratio ratchets and high-impact contact points for winter competitive play."
    },
    {
        "id": "TRU-MY-RESTOCK-OCT",
        "title": "BX-52 Starter Luster Dragoon & BX-56 String Launcher L - Retail Restock Wave",
        "price": "BX-52: RM 75.90 - RM 94.90 | BX-56: RM 49.90",
        "status": "Store Restock Arrived (Toys\"R\"Us Malaysia, C Society, KK Toys)",
        "details": "Second retail stock wave arrived at certified Malaysian hobby outlets. Features the left-spin BX-52 Starter Luster Dragoon 6-60LC and matching BX-56 String Launcher L."
    },
    {
        "id": "UX-20-GLORY-VALKYRIE",
        "title": "UX-20 Starter Glory Valkyrie LF (Metal Coat: White)",
        "price": "RM 119.90 - RM 139.90 (MSRP: ¥2,750)",
        "status": "Official UX Series Release Drop",
        "details": "Unique Line bound/spring-loaded attack starter set featuring integrated ratchet blade architecture, Low Flat (LF) bit, and custom Blue String Launcher."
    },
    {
        "id": "CX-00-VALKYRIE-GUNMETAL",
        "title": "CX-00 ValkyrieVolt S4-70V (Gunmetal Version)",
        "price": "App Campaign Exclusive / Premium X Member Lottery",
        "status": "Promotional Announcement (Campaign Starts Nov 5, 2026)",
        "details": "Custom Line (CX) Attack-type combination featuring tactical gunmetal Volt main blade, S4-70 ratchet, V bit, and heavy metal-equipped Valkyrie Lock Chip."
    },
    {
        "id": "HASBRO-NFL-COLLAB",
        "title": "Hasbro Beyblade X - NFL: AFC vs. NFC Crossover Expansion",
        "price": "RM 112.00 ($24.99 USD)",
        "status": "Fall 2026 Sports Expansion Retail Drop",
        "details": "Hasbro official sports collaboration bundle introducing puck-style tops: Brave S6-70H (NFC) & Arc R9-60LO (AFC) with dual stadium entry."
    },
    {
        "id": "CORO-PEGASUS-BLUE-LEAK",
        "title": "Aero Pegasus (Pegasus Blue / Mass Production Retail Booster)",
        "price": "MSRP: ¥1,600 (Est. RM 62.90)",
        "status": "CoroCoro Leak & Winter 2026 Allocation Teaser",
        "details": "Takara Tomy teases standalone mass-production 'Pegasus Blue' Aero Pegasus booster following high demand for the BX-53 All-in-One deluxe stadium set."
    },
    {
        "id": "V2-MOLD-UPDATE-2026",
        "title": "Takara Tomy Meta Revision: V2 Mold Upgrades (DranSword 2.0 / 36g WizardArrow)",
        "price": "Tournament Legal Production Update",
        "status": "Official Production & Tournament Update",
        "details": "Takara Tomy implements reinforced V2 mold weight revisions across early classic releases to rebalance the competitive tournament meta."
    },
    {
        "id": "CORO-CLOCK-MIRAGE-FATE-BLACK",
        "title": "Clock Mirage 4-55S Metal Coat: Black ('Rewinder of Fate' CoroCoro Manga Collab)",
        "price": "¥2,600 (~RM 89.90 / $18.00 USD) Paid Mail-Order",
        "status": "Monthly CoroCoro 'All Applicants Service' Paid Mail-Order Live",
        "details": "Special collaborative edition celebrating Futa Kimura's 'Rewinder of Fate' (Unmei no Makimodoshi) serialization in CoroCoro Comic! Features custom Black Metal Coat finish on Clock Mirage with 4-55 low ratchet and Sharp (S) stamina bit."
    },
    {
        "id": "BX-55-RANDOM-BOOSTER-VOL12",
        "title": "BX-55 Random Booster Vol. 12 (Winter 2026 Confirmed Lineup)",
        "price": "MSRP: ¥1,400 per booster (~RM 52.90 / $9.99 USD)",
        "status": "Official Lineup & Release Confirmation",
        "details": "Takara Tomy officially assigns BX-55 to Random Booster Vol. 12 scheduled for late December 2026 release following November's SiegSuperion. Features 6 randomized configurations with prize blade recolors and new bit variants."
    },
    {
        "id": "UX-00-OROCHICLUSTER-APP-RESTOCK",
        "title": "UX-00 Booster OrochiCluster 6-60LF (Rare Bey Get Battle Restock)",
        "price": "App Prize / Tournament Lottery (MSRP equivalent: ¥1,800)",
        "status": "Takara Tomy Beyblade X App Rare Bey Get Restocked",
        "details": "High-stamina Unique Line hexagonal gear perimeter blade with 6-60 ratchet and Low Flat (LF) bit returned to the official app Rare Bey Get Battle reward pool."
    },
    {
        "id": "HASBRO-WAVE4-ROARTYRANNO-BITECROC",
        "title": "Hasbro Beyblade X Wave 4 Dual-Pack: Roar Tyranno 9-60GF & Bite Croc 3-60F",
        "price": "$19.99 USD (~RM 89.90)",
        "status": "In Stock & Shipping (Target, Walmart & Amazon US)",
        "details": "Official Hasbro dual-pack retail arrival featuring exclusive Western colorways of Roar Tyranno 9-60GF paired with Bite Croc 3-60F for two-player battling right out of the box."
    },
    {
        "id": "BX-49-DRANSTRIKE-RESTOCK-WAVE",
        "title": "BX-49 Starter DranStrike 4-50FF (Meta Weight Revision Restock Wave)",
        "price": "¥2,200 (RM 72.90 - RM 89.90)",
        "status": "In Stock at Certified Regional Retailers & Importers",
        "details": "Restock wave featuring the aggressive DranStrike blade with 4-50 low-profile ratchet and Free Flat (FF) hybrid bit, popular in competitive attack decks."
    },
    {
        "id": "BEYBLADE-X-BANGKOK-GP2026-REGISTRATION",
        "title": "Beyblade X GP 2026 Finals (Bangkok, Dec 12–13) - Competitor Registration & Prize Gear",
        "price": "Championship Trophy Prize Allocation",
        "status": "Competitor Registration Open / Trophy Allocations Finalized",
        "details": "Takara Tomy opened official competitor registration for the Grand Prix Finals at Bangkok Convention Center. Allocations for the exclusive BahamutBlitz BK1-50I (Metal Coat Edition) trophy prize confirmed for podium finishers."
    },
    {
        "id": "BX-00-SAMURAISABER-BLUE",
        "title": "BX-00 Booster SamuraiSaber 5-60K (Metal Coat: Samurai Blue - JFA Japan National Team Ver.)",
        "price": "¥2,640 (~RM 82.90 - RM 99.00 / $22.00 USD)",
        "status": "Official Limited Collaboration Drop",
        "details": "Official collaboration with Japan Football Association (JFA). Features the competitive SamuraiSaber blade in an exclusive Samurai Blue metal coat, paired with 5-60 ratchet and Knight (K) bit, plus custom team lock chip."
    },
    {
        "id": "UX-19-BULLET-GRIFFON",
        "title": "UX-19 Starter Bullet Griffon 3-70H (High/Heavy Attack)",
        "price": "¥2,420 (~RM 85.90 - RM 99.90 / $21.99 USD)",
        "status": "Official Unique Line (UX) Release Wave",
        "details": "Unique Line aggressive perimeter-weighted attacker equipped with 3-70 ratchet and high-traction Heavy (H) performance bit. Packaged with a matching red winder launcher."
    },
    {
        "id": "UX-00-SCORPIOSPEAR-MAGENTA",
        "title": "UX-00 Booster ScorpioSpear 0-70Z (Metal Coat: Magenta - Rare Bey Get Battle App Wave)",
        "price": "App Exclusive Battle Reward (MSRP equivalent: ¥1,800 / ~RM 62.00)",
        "status": "Takara Tomy Beyblade X App Rare Bey Get Restocked",
        "details": "Takara Tomy refreshed the smartphone app Rare Bey Get Battle reward pool with the coveted Metal Coat: Magenta edition of ScorpioSpear 0-70Z."
    },
    {
        "id": "REGULATION-ASIA-12TH-EDITION",
        "title": "Takara Tomy Asia Ver. 12th Edition Competitive Regulations & Match Format Update",
        "price": "Official Circuit Tournament Regulations",
        "status": "Official Tournament Format Update (October/November 2026)",
        "details": "Takara Tomy & Litt Tak released the 12th Edition Asia Tournament Regulations across Malaysia, Singapore, Taiwan, and Hong Kong, standardizing deck submission procedures, launch inspection protocols, and winder pull tolerances for the upcoming G1/G2 autumn circuit."
    },
    {
        "id": "TAKARA-TOMY-SUPPLY-EXPANSION",
        "title": "Takara Tomy Global Manufacturing Capacity Expansion & Restock Notice",
        "price": "Official Production & Supply Allocation Announcement",
        "status": "Supply Chain Restock Notice (Late 2026 / 2027 Wave)",
        "details": "In response to international and domestic retail shortages (品薄・欠品), Takara Tomy officially announced expanded manufacturing assembly lines to boost international export allotments, prioritizing restocks for BX-53 All-in-One Deluxe Set, UX-20 Glory Valkyrie, and UX-21 Hells Nether Deck Set."
    },
    {
        "id": "UX-11-IMPACT-DRAKE",
        "title": "UX-11 Starter Impact Drake 9-60LR (Rubber Impact Attack Starter)",
        "price": "¥2,420 (~RM 99.00 - RM 115.00 / $22.00 USD)",
        "status": "Official Heavyweight Attack Drop / High Demand",
        "details": "High-recoil Unique Line attack starter equipped with integrated rubber dragon-head wings on the blade, 9-60 ratchet, and aggressive Low Rush (LR) performance bit. Packaged with a custom Gunmetal × Red string launcher."
    },
    {
        "id": "UX-12-GHOST-CIRCLE",
        "title": "UX-12 Random Booster Vol. 5 (Ghost Circle 0-80GB)",
        "price": "¥1,400 per booster (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Official Random Booster Assortment Drop",
        "details": "Assortment introducing the smooth Stamina-type perimeter blade Ghost Circle paired with the 0-80 ratchet and Gear Ball (GB) bit, alongside 5 randomized configurations including Shinobi Shadow and Leon Claw recolors."
    },
    {
        "id": "UX-10-CUSTOMIZE-SET-U",
        "title": "UX-10 Customize Set U (Knight Mail 3-85BS & Ptera Swing 7-70RA)",
        "price": "¥4,950 (~RM 179.00 - RM 199.00 / $45.00 USD)",
        "status": "Premier 3-Blade Defense & Customization Set",
        "details": "Premier competitive customization pack featuring Knight Mail with internal chain-bound shock absorption, Ptera Swing 7-70RA (Rubber Accel), plus metallic recolors of Hells Hammer (Blue) and Tyranno Beat (Red)."
    },
    {
        "id": "UX-08-SILVER-WOLF",
        "title": "UX-08 Starter Silver Wolf 3-80FB (Free Ball Stamina Starter)",
        "price": "¥1,980 (~RM 79.90 - RM 89.90 / $15.00 USD)",
        "status": "In Stock / Competitive Stamina Meta Dominator",
        "details": "High-tier Stamina-type UX blade with free-spinning outer metal distribution, 3-80 ratchet, and the game-changing Free Ball (FB) POM bearing ball bit."
    },
    {
        "id": "BX-38-CRIMSON-GARUDA",
        "title": "BX-38 Booster Crimson Garuda 4-70TP (Balance Type)",
        "price": "¥1,400 (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Official Booster Release Drop",
        "details": "Balance-oriented Basic Line booster featuring sharp aerodynamic wing blades, 4-70 ratchet, and Taper Point (TP) hybrid performance bit."
    },
    {
        "id": "BX-39-SHELTER-DRAKE",
        "title": "BX-39 Random Booster: Shelter Drake Select (7-80GP)",
        "price": "¥1,400 per booster (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Official Select Assortment Drop",
        "details": "Defense-focused Select volume with 3 colorways of ShelterDrake, featuring the prize configuration 7-80GP with Gear Point bit for counter-attack bursts."
    },
    {
        "id": "GLOBAL-GP2026-BANGKOK-DETAILS",
        "title": "Official BEYBLADE X Grand Prix Final 2026 (Bangkok) Circuit & Qualifier Update",
        "price": "Official Global Championship Event",
        "status": "ADK Emotions NY & Takara Tomy Global Announcement",
        "details": "Global qualifying circuit structure confirmed for the first-ever unified Beyblade X Grand Prix Final in Bangkok, Thailand (Dec 2026). Features Regular Class (Ages 6–12) and Open Class (Ages 6+), with direct seed for the Tokyo X-TREME CUP GP champion."
    },
    {
        "id": "UX-09-SAMURAI-SABER",
        "title": "UX-09 Starter Samurai Saber 2-70L",
        "price": "¥3,300 (~RM 105.00 / $24.00 USD)",
        "status": "Official UX Series Release Drop",
        "details": "Right-spin attack starter featuring dynamic blade gimmick with retractable side protrusions that shift geometry on contact. Bundled with Hold Launcher and 2-70 Level bit."
    },
    {
        "id": "UX-13-GOLEM-ROCK",
        "title": "UX-13 Booster Golem Rock 1-60UN",
        "price": "¥1,400 (~RM 52.90 / $10.00 USD)",
        "status": "Official UX Defense Booster Drop",
        "details": "Heavyweight Defense-type blade with concentrated center-of-gravity, paired with 1-60 ratchet and Unite (UN) defense/dash performance bit."
    },
    {
        "id": "UX-14-SCORPIO-SPEAR",
        "title": "UX-14 Starter ScorpioSpear 0-70Z (Retail Edition)",
        "price": "¥2,420 (~RM 85.90 - RM 99.90 / $22.00 USD)",
        "status": "Standard Unique Line Retail Release",
        "details": "Stamina-type starter featuring retail edition ScorpioSpear equipped with 0-70 ratchet and Zap (Z) bit, plus custom winder launcher."
    },
    {
        "id": "UX-15-SHARK-SCALE",
        "title": "UX-15 SharkScale Deck Set",
        "price": "¥4,950 (~RM 179.00 - RM 199.00 / $45.00 USD)",
        "status": "Premier 3-Blade Customization Set",
        "details": "Triple-blade tournament customization deck set featuring SharkScale with hydro-fin hydrodynamic recoil deflectors, specialized ratchets, and rare competitive bits."
    },
    {
        "id": "UX-16-CLOCK-MIRAGE-SELECT",
        "title": "UX-16 Random Booster: ClockMirage Select",
        "price": "¥1,400 per booster (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Official Select Random Booster Drop",
        "details": "Select volume containing 3 distinct colorways of the Stamina-type ClockMirage blade, including rare prize configurations."
    },
    {
        "id": "UX-17-METEOR-DRAGOON",
        "title": "UX-17 Starter MeteorDragoon 3-70J (Left-Spin)",
        "price": "¥2,300 (~RM 79.90 - RM 95.00 / $21.00 USD)",
        "status": "Official UX Left-Spin Starter",
        "details": "Reverse-rotation (Left-Spin) Unique Line attacker equipped with 3-70 ratchet and high-grip Jog (J) bit, bundled with custom Long Winder L."
    },
    {
        "id": "UX-18-RANDOM-BOOSTER-VOL8",
        "title": "UX-18 Random Booster Vol. 8",
        "price": "¥1,600 per booster (~RM 59.90 / $11.50 USD)",
        "status": "High-Tier Random Booster Drop",
        "details": "Assortment of 6 randomized competitive configurations featuring rare prize blades, metal-coated variants, and exclusive ratchet colorways."
    },
    {
        "id": "BX-44-TRICERA-PRESS",
        "title": "BX-44 Booster TriceraPress M-85BS",
        "price": "¥1,400 (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Official Defense Booster Drop",
        "details": "Heavy three-horned defense blade engineered for shock absorption, paired with Massive 85 (M-85) ratchet and Ball Sharp (BS) hybrid bit."
    },
    {
        "id": "BX-45-SAMURAI-CALIBUR",
        "title": "BX-45 Booster SamuraiCalibur 6-70M",
        "price": "¥1,600 (~RM 59.90 - RM 68.00 / $12.00 USD)",
        "status": "Official Attack Booster Drop",
        "details": "Aggressive dual-slash blade SamuraiCalibur featuring 6-70 ratchet and Metal (M) solid-contact performance bit for extreme X-Dash velocity."
    },
    {
        "id": "BX-46-BATTLE-ENTRY-INFINITY",
        "title": "BX-46 Battle Entry Set Infinity",
        "price": "¥6,600 (~RM 289.00 / $60.00 USD)",
        "status": "Flagship Complete Battle Set",
        "details": "Deluxe arena set containing the Infinity Stadium with continuous X-Line rails, two exclusive Beyblades with special metallic coatings, and two high-torque winder launchers."
    },
    {
        "id": "BX-47-STRING-LAUNCHER-RED",
        "title": "BX-47 String Launcher L (Red Ver.)",
        "price": "¥1,100 (~RM 49.90 / $8.00 USD)",
        "status": "Official Takara Tomy Accessory Drop",
        "details": "Official high-power left-spin string launcher featuring vibrant Red and Black housing."
    },
    {
        "id": "BX-48-RANDOM-BOOSTER-VOL9",
        "title": "BX-48 Random Booster Vol. 9",
        "price": "¥1,400 per booster (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Official Random Booster Wave",
        "details": "6 random combinations featuring newly weighted basic blades and competitive ratchet profiles."
    },
    {
        "id": "BX-50-RANDOM-BOOSTER-VOL11",
        "title": "BX-50 Random Booster Vol. 11",
        "price": "¥1,400 per booster (~RM 55.00 - RM 65.00 / $10.00 USD)",
        "status": "Mid-Season Random Booster Wave",
        "details": "Mid-season assortment bringing new stamina and balance configurations with metallic assist blades."
    },
    {
        "id": "BX-51-STRING-LAUNCHER-GREEN",
        "title": "BX-51 String Launcher (Black × Green Ver.)",
        "price": "¥1,100 (~RM 49.90 / $8.00 USD)",
        "status": "Official Accessory Release",
        "details": "Right-spin high-durability string launcher in tactical Black and Neon Green colorway."
    },
    {
        "id": "BX-00-25TH-ANNIV-DRAGOON",
        "title": "BX-00 Beyblade 25th Anniversary Set (DragoonStorm 4-60RA)",
        "price": "¥5,500 (~RM 249.00 / $50.00 USD)",
        "status": "Collector's Commemorative Box Set",
        "details": "Special 25th Anniversary commemorative box containing DragoonStorm remade in Beyblade X architecture with 4-60 ratchet and Rubber Accel (RA) bit."
    },
    {
        "id": "BX-00-MAMMOTH-TUSK-BLACK",
        "title": "BX-00 MammothTusk 2-80E (Metal Coat: Black)",
        "price": "App Prize / Rare Bey Get (¥1,800 equiv. / ~RM 69.00)",
        "status": "Rare Bey Get Battle Application Wave",
        "details": "Limited Metal Coat: Black edition of MammothTusk with 2-80 ratchet and Elevate (E) bit distributed via the Beyblade X smartphone app."
    },
    {
        "id": "GAME-BEYBLADE-X-XONE",
        "title": "BEYBLADE X XONE (Nintendo Switch & Steam)",
        "price": "¥8,228 (~RM 259.00 / $59.99 USD)",
        "status": "Official Video Game Release Drop",
        "details": "Official action battle video game published by FuRyu with local and online multiplayer. Package versions include exclusive physical Beyblade Shinobi Knife 4-60LF (Metal Coat: Blue)."
    },
    {
        "id": "RETAIL-AMIAMI-BNB-PREORDERS",
        "title": "AmiAmi & BeysandBricks Live Pre-Order & Restock Batch",
        "price": "BX-54: ¥1,600 / CX-20: ¥6,600",
        "status": "Live Retail Pre-Orders",
        "details": "Major Japanese export and global retailers AmiAmi, PlazaJapan, and BeysandBricks open guaranteed preorder allocations for CX-20 Customize Set C (Phoenix Force) and BX-54 SiegSuperion."
    },
    {
        "id": "CAMPAIGN-ROBLOX-BEYBLADE-CITY",
        "title": "BEYBLADE CITY on Roblox & Global Virtual Arena Campaign",
        "price": "Free Access / Digital Reward Codes",
        "status": "Metaverse & Digital Promotional Campaign",
        "details": "Official Takara Tomy digital world expansion in Roblox featuring virtual stadium battles, gear customization, and code redemptions for exclusive real-world app battle points."
    },
    {
        "id": "HASBRO-WAVE5-2027-PREVIEW",
        "title": "Hasbro Beyblade X Wave 5 & Expansion Distribution Preview",
        "price": "Starters: $12.99 USD (~RM 58.00) | Dual Packs: $19.99 USD (~RM 89.00)",
        "status": "Western Retail & Distribution Preview",
        "details": "Official Hasbro retail update expanding North American and European store distributions with localized packaging for Samurai Saber and Crimson Garuda sets."
    },
    {
        "id": "TT-GP2027-ANNOUNCEMENT",
        "title": "BEYBLADE X GP 2027 Japan Championship & X-TREME CUP G1 2026-27 Announced",
        "price": "Official Tournament Circuit Entry / Commemorative Allocations",
        "status": "Official Announcement (October 15, 2026)",
        "details": "Takara Tomy officially announced the premier GP 2027 Japan Championship alongside winter qualifier schedules for the X-TREME CUP G1 2026-27 tournament circuit across Japan."
    },
    {
        "id": "PROMO-GP2026-BLACK-REVEAL",
        "title": "BahamutBlitz BK1-50I Metal Coat: Black (GP 2026 Bangkok Commemorative Prize)",
        "price": "Official Championship Finalist Commemorative Prize Allocation",
        "status": "Physical Showcase at GP 2026 Tokyo Open Class Final (Oct 11, 2026)",
        "details": "Revealed on stage at GP 2026 Tokyo: features multi-toned aesthetic with white outer layer, translucent gold/orange accents, and black perimeter coat for the December 2026 Bangkok Grand Prix Final."
    },
    {
        "id": "ANIME-BAYKINGDOM-STREAMING",
        "title": "Anime 'BEYBLADE X: Bay Kingdom Arc' (ベイキングダム編) Streaming on BeyTube",
        "price": "Free Official Streaming Broadcast",
        "status": "New Arc Streaming Broadcast Active (October 9, 2026 - Present)",
        "details": "Takara Tomy premiered the high-stakes Bay Kingdom animation arc on BeyTube featuring brand new key visuals and the animated debut of CX and UX class battles."
    },
    {
        "id": "CX00-TIGA-ADDITIONAL-RUN",
        "title": "CX-00 Starter Tiga Rage FT3-60T (Ultraman Collab) Additional Production Run",
        "price": "¥2,400 (~RM 89.90 - RM 99.90)",
        "status": "Official Takara Tomy Mall Additional Production Batch Announced",
        "details": "Following instant regional sellouts, Takara Tomy announced an additional made-to-order manufacturing batch for the popular Ultraman Tiga collaboration starter featuring Flat Taper (FT) bit."
    },
    {
        "id": "APP-UPDATE-DEC2026-NOTICE",
        "title": "Takara Tomy Beyblade X App: Shoot Gym Overhaul & Cloud Match Sunset Notice",
        "price": "Official App System Update",
        "status": "System Transition Notice (Deployment: Early December 2026)",
        "details": "Takara Tomy notified users that Cloud Match will conclude in early December 2026 alongside a major rework to the Shoot Gym mechanics and reward battle point allocations."
    },
    {
        "id": "G2-AUTUMN-2026-CIRCUIT",
        "title": "BEYBLADE X X-TREME CUP G2 2026 Autumn Tournament Circuit",
        "price": "Official Sanctioned Store Circuit Entry",
        "status": "Active Autumn Circuit (October 6 – Late November 2026)",
        "details": "Sanctioned Autumn G2 circuit rolling out across certified hobby shops and battle centers with certified G2 prize blades and official ranking point multipliers."
    }
]

PRODUCT_PATTERN = re.compile(
    r"\b(beyblade|bx-\d+|ux-\d+|cx-\d+|bxc-\d+|luster\s*dragoon|crocotread|drake|dragoon|silver\s*wolf|samurai\s*saber|phoenix|wizard\s*rod|hellsnether|bahamut|aero\s*pegasus|valkyrie|siegsuperion|superion|tiga|knight\s*mail|garuda|ghost\s*circle)\b",
    re.IGNORECASE
)
ACTION_PATTERN = re.compile(
    r"\b(restock|stock|new|arriv|drop|release|order|pre-?order|po|promo|available|in\s*stock)\b",
    re.IGNORECASE
)

# Standard User-Agent to avoid HTTP 400 Bad Request
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
}

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logging.warning(f"Could not read state file: {e}")
    return {"seen_shopee_ids": [], "seen_fb_posts": [], "seen_items": []}

def save_state(state):
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception as e:
        logging.error(f"Failed to save state: {e}")

def http_get(url, headers=None, timeout=20):
    req_headers = dict(HEADERS)
    if headers:
        req_headers.update(headers)
    
    if HAS_REQUESTS:
        try:
            resp = requests.get(url, headers=req_headers, timeout=timeout)
            return resp.status_code, resp.text
        except Exception as e:
            logging.error(f"Requests error on {url}: {e}")
            return None, ""
    else:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                return resp.status, body
        except urllib.error.HTTPError as e:
            logging.warning(f"HTTP Error {e.code} on {url}")
            return e.code, ""
        except Exception as e:
            logging.error(f"Urllib error on {url}: {e}")
            return None, ""

def send_telegram_alert(text, parse_mode="HTML"):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logging.warning("Telegram Bot Token or Chat ID not set.")
        return False
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "disable_web_page_preview": True
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode
    
    if HAS_REQUESTS:
        try:
            resp = requests.post(url, json=payload, timeout=15)
            if resp.status_code == 200:
                logging.info("Telegram notification sent successfully.")
                return True
            else:
                logging.warning(f"Telegram {parse_mode} error {resp.status_code}: {resp.text}, retrying plain text...")
                payload.pop("parse_mode", None)
                retry_resp = requests.post(url, json=payload, timeout=15)
                if retry_resp.status_code == 200:
                    logging.info("Telegram notification sent successfully (plain text).")
                    return True
                logging.error(f"Telegram retry error {retry_resp.status_code}: {retry_resp.text}")
        except Exception as e:
            logging.error(f"Failed to send Telegram message: {e}")
        return False
    else:
        ctx = ssl.create_default_context()
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                res = json.loads(resp.read().decode("utf-8", errors="replace"))
                if res.get("ok"):
                    logging.info("Telegram notification sent successfully.")
                    return True
                else:
                    logging.error(f"Telegram error: {res}")
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            logging.warning(f"Telegram HTTP Error {e.code}: {err_body}, retrying plain text...")
            try:
                payload.pop("parse_mode", None)
                req_retry = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req_retry, timeout=15, context=ctx) as resp_retry:
                    res_retry = json.loads(resp_retry.read().decode("utf-8", errors="replace"))
                    if res_retry.get("ok"):
                        logging.info("Telegram notification sent successfully (plain text retry).")
                        return True
                    else:
                        logging.error(f"Telegram retry error: {res_retry}")
            except Exception as retry_e:
                logging.error(f"Telegram retry failed: {retry_e}")
        except Exception as e:
            logging.error(f"Failed to send Telegram message via urllib: {e}")
        return False

def check_catalog_drops(state):
    logging.info("Checking Beyblade X catalog & drop tracker...")
    seen_items = set(state.get("seen_items", []))
    new_drops = [item for item in KNOWN_DROPS if item["id"] not in seen_items]

    if new_drops:
        logging.info(f"Detected {len(new_drops)} new Beyblade X items.")
        batch_size = 3
        batches = [new_drops[i:i + batch_size] for i in range(0, len(new_drops), batch_size)]
        total_batches = len(batches)

        for idx, batch in enumerate(batches, 1):
            msg = f"🚨 <b>BEYBLADE X ALERT: NEW STOCK &amp; PRICES ({idx}/{total_batches})</b> 🚨\n\n"
            for it in batch:
                msg += (
                    f"🌀 <b>{it['title']}</b>\n"
                    f"💵 <b>Price:</b> {it['price']}\n"
                    f"📦 <b>Status:</b> {it['status']}\n"
                    f"ℹ️ {it['details']}\n\n"
                )
            if idx == total_batches:
                msg += (
                    "📢 <b>Market &amp; Retail Notes:</b>\n"
                    "• Official Litt Tak &amp; Takara Tomy wave allocations active.\n"
                    "• Retail purchase limits enforced at certified hobby shops."
                )
            if send_telegram_alert(msg, parse_mode="HTML"):
                for it in batch:
                    seen_items.add(it["id"])
                state["seen_items"] = list(seen_items)
                save_state(state)
            import time
            time.sleep(1)
    else:
        logging.info("All catalog items already notified.")

def check_shopee(state):
    logging.info("Checking Shopee Takara Tomy Malaysia Store (Shop 251957996)...")
    shop_id = "251957996"
    api_url = (
        f"https://shopee.com.my/api/v4/search/search_items?"
        f"by=relevancy&keyword=beyblade%20x&limit=30&newest=0&order=desc"
        f"&page_type=shop&scenario=PAGE_OTHERS&shopid={shop_id}&version=2"
    )
    shopee_headers = {
        "Referer": f"https://shopee.com.my/mall/search?keyword=beyblade%20x&shop={shop_id}",
        "x-api-source": "pc",
        "Accept": "application/json"
    }
    
    seen_ids = set(state.get("seen_shopee_ids", []))
    new_items = []
    
    status, body = http_get(api_url, headers=shopee_headers, timeout=20)
    if status == 200 and body:
        try:
            data = json.loads(body)
            if data.get("error") and data.get("error") != 0:
                logging.warning(f"Shopee anti-bot response: {data.get('error')}")
            else:
                items = data.get("items") or []
                for entry in items:
                    item_basic = entry.get("item_basic", {})
                    item_id = str(item_basic.get("itemid"))
                    name = item_basic.get("name", "Unknown Item")
                    price = item_basic.get("price", 0) / 100000.0
                    stock = item_basic.get("stock", 0)
                    
                    if item_id and item_id not in seen_ids:
                        seen_ids.add(item_id)
                        new_items.append({
                            "name": name,
                            "price": f"RM {price:.2f}",
                            "stock": stock,
                            "url": f"https://shopee.com.my/product/{shop_id}/{item_id}"
                        })
        except Exception as e:
            logging.error(f"Shopee JSON parse failed: {e}")
    else:
        logging.warning(f"Shopee API returned status {status}")

    state["seen_shopee_ids"] = list(seen_ids)[-200:]

    if new_items:
        msg = f"🛒 <b>Shopee Takara Tomy Store Update!</b>\nFound {len(new_items)} new/updated item(s):\n\n"
        for it in new_items[:5]:
            msg += f"• <b>{it['name']}</b>\n  💰 {it['price']} | Stock: {it['stock']}\n  🔗 <a href=\"{it['url']}\">View on Shopee</a>\n\n"
        send_telegram_alert(msg, parse_mode="HTML")

def check_facebook(state):
    seen_posts = set(state.get("seen_fb_posts", []))
    new_alerts = []

    for page in FB_PAGES:
        logging.info(f"Checking Facebook: {page['name']}...")
        status, text = http_get(page["url"], timeout=20)
        if not text or status != 200:
            logging.info(f"Facebook page {page['name']} response code: {status}")
            continue

        matches = []
        sentences = re.split(r"[\n\r<>]+", text)
        for s in sentences:
            s_clean = s.strip()
            if len(s_clean) > 20 and len(s_clean) < 500:
                if PRODUCT_PATTERN.search(s_clean) and ACTION_PATTERN.search(s_clean):
                    matches.append(s_clean)

        for match in matches:
            match_hash = f"{page['name']}:{match[:80]}"
            if match_hash not in seen_posts:
                seen_posts.add(match_hash)
                new_alerts.append({
                    "page": page["name"],
                    "url": page["url"].replace("m.facebook.com", "www.facebook.com"),
                    "snippet": match[:200]
                })

    state["seen_fb_posts"] = list(seen_posts)[-200:]

    if new_alerts:
        msg = f"📢 <b>New Facebook Beyblade Alert!</b>\n\n"
        for alert in new_alerts[:3]:
            msg += f"📍 <b>{alert['page']}</b>\n\"{alert['snippet']}...\"\n🔗 <a href=\"{alert['url']}\">Open Facebook Page</a>\n\n"
        send_telegram_alert(msg, parse_mode="HTML")

def main():
    logging.info("Starting Beyblade monitor check...")
    state = load_state()
    check_catalog_drops(state)
    check_shopee(state)
    check_facebook(state)
    save_state(state)
    logging.info("Check complete.")

if __name__ == "__main__":
    main()
