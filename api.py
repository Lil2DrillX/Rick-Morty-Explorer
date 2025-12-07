import requests
import random

API_BASE = "https://rickandmortyapi.com/api"

def safe_request(url, params=None):
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(f"❌ HTTP Error: {e} ({url})")
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection Error: {e}")
    except ValueError:
        print("❌ JSON decode error")
    return None

def find_character_by_name(name):
    data = safe_request(f"{API_BASE}/character", params={"name": name})
    if not data or "results" not in data:
        return None
    return data["results"][0]

def get_character_by_id(char_id):
    return safe_request(f"{API_BASE}/character/{char_id}")

def random_character():
    meta = safe_request(f"{API_BASE}/character")
    max_id = meta.get("info", {}).get("count", 826) if meta else 826
    rid = random.randint(1, max_id)
    return get_character_by_id(rid)

def get_episode_by_number(number):
    try:
        eid = int(number)
    except ValueError:
        return None
    return safe_request(f"{API_BASE}/episode/{eid}")

def list_all_episodes():
    url = f"{API_BASE}/episode"
    episodes = []
    data = safe_request(url)
    if not data:
        return episodes
    episodes.extend(data.get("results", []))
    info = data.get("info", {})
    pages = info.get("pages", 1)
    for p in range(2, pages + 1):
        page_data = safe_request(url, params={"page": p})
        if page_data and "results" in page_data:
            episodes.extend(page_data["results"])
    return episodes

def find_location_by_name(name):
    data = safe_request(f"{API_BASE}/location", params={"name": name})
    if not data or "results" not in data:
        return None
    return data["results"][0]
