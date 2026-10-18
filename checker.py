import os
import re
import json
import logging
import ssl

# Support both requests and standard library urllib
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

# Keywords & Root Stems (covering BX, UX, and the new CX lines)
PRODUCT_PATTERN = re.compile(
    r"\b(beyblade|bx-\d+|ux-\d+|cx-\d+|valkyrievolt|crocotread|drake|dragoon|silver\s*wolf|samurai\s*saber|phoenix|wizard\s*rod)\b",
    re.IGNORECASE
)
ACTION_PATTERN = re.compile(
    r"\b(restock|stock|new|arriv|drop|release|order|pre-?order|po|promo|available)\b",
    re.IGNORECASE
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
}

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logging.warning(f"Could not read state file: {e}")
    return {"seen_shopee_ids": [], "seen_fb_posts": []}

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

def send_telegram_alert(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logging.warning("Telegram Bot Token or Chat ID not set.")
        return False
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }
    
    if HAS_REQUESTS:
        try:
            resp = requests.post(url, json=payload, timeout=15)
            if resp.status_code == 200:
                logging.info("Telegram notification sent successfully.")
                return True
            else:
                logging.error(f"Telegram error {resp.status_code}: {resp.text}")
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
        except Exception as e:
            logging.error(f"Failed to send Telegram message via urllib: {e}")
        return False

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
            # Handle potential challenge error from Shopee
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
        msg = f"🛒 *Shopee Takara Tomy Store Update!*\nFound {len(new_items)} new/updated item(s):\n\n"
        for it in new_items[:5]:
            msg += f"• *{it['name']}*\n  💰 {it['price']} | Stock: {it['stock']}\n  🔗 [View on Shopee]({it['url']})\n\n"
        send_telegram_alert(msg)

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
        msg = f"📢 *New Facebook Beyblade Alert!*\n\n"
        for alert in new_alerts[:3]:
            msg += f"📍 *{alert['page']}*\n\"{alert['snippet']}...\"\n🔗 [Open Facebook Page]({alert['url']})\n\n"
        send_telegram_alert(msg)

def main():
    logging.info("Starting Beyblade monitor check...")
    state = load_state()
    check_shopee(state)
    check_facebook(state)
    save_state(state)
    logging.info("Check complete.")

if __name__ == "__main__":
    main()
