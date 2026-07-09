import os, json, random, re

IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Images")

TEAM_KEYWORDS = {
    "red bull": "RedBull", "verstappen": "RedBull", "bearman": "RedBull", "horner": "RedBull",
    "ferrari": "Ferrari", "leclerc": "Ferrari", "piastri": "Ferrari", "vasseur": "Ferrari", "maranello": "Ferrari",
    "audi": "Audi", "antonelli": "Audi", "pin": "Audi", "almeida": "Audi",
    "mclaren": "McLaren", "pourchaire": "McLaren", "dai": "McLaren",
    "mercedes": "Mercedes", "tsunoda": "Mercedes", "vesti": "Mercedes",
    "williams": "Williams", "russell": "Williams", "sainz": "Williams",
    "aston martin": "AstonMartin", "ocon": "AstonMartin", "lindblad": "AstonMartin",
    "kick sauber": "KickSauber", "sargeant": "KickSauber", "gasly": "KickSauber",
    "haas": "Haas", "lawson": "Haas", "schumacher": "Haas",
    "alpine": "Alpine", "colapinto": "Alpine", "maloney": "Alpine",
    "vcarb": "VCARB", "stroll": "VCARB", "hadjar": "VCARB",
    "racing bulls": "VCARB",
}

DRIVER_KEYWORDS = {
    "antonelli": "Antonelli", "pin": "Pin", "almeida": "Almeida",
    "leclerc": "Leclerc", "piastri": "Piastri", "vasseur": "Vasseur",
    "verstappen": "Verstappen", "bearman": "Bearman", "horner": "Horner",
    "tsunoda": "Tsunoda", "vesti": "Vesti",
    "russell": "Russell", "sainz": "Sainz",
    "pourchaire": "Pourchaire", "dai": "Dai",
    "ocon": "Ocon", "lindblad": "Lindblad",
    "sargeant": "Sargeant", "gasly": "Gasly",
    "lawson": "Lawson", "schumacher": "Schumacher",
    "colapinto": "Colapinto", "maloney": "Maloney",
    "stroll": "Stroll", "hadjar": "Hadjar",
}

# Track used images per session to avoid repeats
_used_images = set()

def reset_used_images():
    _used_images.clear()

SECTIONS_WITH_TEAM_SUBFOLDERS = {"Latest", "Behind The Scenes", "Interviews"}

def _normalize(text):
    """Lowercase, punctuation → spaces, collapse whitespace."""
    t = re.sub(r'[^a-z0-9 ]', ' ', text.lower())
    return re.sub(r'\s+', ' ', t).strip()

def _match_keyword(norm, keyword):
    """Check if keyword appears as a whole word in normalized text."""
    if ' ' in keyword:
        return keyword in norm
    return bool(re.search(r'\b' + re.escape(keyword) + r'\b', norm))

def _list_files(folder):
    """Return sorted list of image filenames in a folder."""
    if not os.path.isdir(folder):
        return []
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(('.png','.jpg','.jpeg','.webp')))

def choose_image(article):
    section = article.get("section", "Latest")
    norm = _normalize(article.get("title", "") or "")

    # Determine team + driver
    team = None
    driver = None
    for kw, t in TEAM_KEYWORDS.items():
        if _match_keyword(norm, kw):
            team = t
            break
    for kw, d in DRIVER_KEYWORDS.items():
        if _match_keyword(norm, kw):
            driver = d
            break

    # Pick target folder
    target = None
    if section in SECTIONS_WITH_TEAM_SUBFOLDERS and team:
        tp = os.path.join(IMAGES_DIR, section, team)
        if _list_files(tp):
            target = tp

    if not target:
        gp = os.path.join(IMAGES_DIR, section, "Generic")
        if _list_files(gp):
            target = gp

    if not target:
        for entry in sorted(os.scandir(IMAGES_DIR), key=lambda e: e.name):
            if entry.is_dir():
                gp = os.path.join(entry.path, "Generic")
                if _list_files(gp):
                    target = gp
                    break

    if not target:
        return None

    # Filter images
    images = _list_files(target)
    if section == "Interviews" and driver and team:
        # Only images matching the specific driver
        images = [f for f in images if f.lower().startswith(driver.lower() + "interview")]

    if not images:
        # Fallback: use all images in folder
        images = _list_files(target)
    if not images:
        return None

    # Prefer unused images; fall back to any if all used
    available = [f for f in images if f not in _used_images]
    if not available:
        available = images
    chosen = random.choice(available)
    _used_images.add(chosen)
    rel = os.path.relpath(target, IMAGES_DIR).replace(os.sep, "/")
    return f"Images/{rel}/{chosen}"
