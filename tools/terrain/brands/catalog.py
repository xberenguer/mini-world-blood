"""Conservative business identities. Keep the evidence for each spelling.

A family label groups sites for review. It never transfers an operator's
brand to another shop, a property, or the other tenants on a parcel.
"""

import re
import unicodedata
from collections import Counter, defaultdict

from .source import LIFE

TARGETS = ("mcdonalds", "starbucks", "best_buy", "home_depot", "target", "walmart")
# Observed brand:wikidata on the registered extract. The two Walmart
# formats stay under one family while the original QID and name survive.
FAMILIES = {
    "Q38076": "mcdonalds",
    "Q37158": "starbucks",
    "Q533415": "best_buy",
    "Q864407": "home_depot",
    "Q1046951": "target",
    "Q483551": "walmart",
    "Q7963529": "walmart",
}
ALIASES = {
    "mcdonalds": r"mc_?donalds(?:_restaurant)?",
    "starbucks": r"star_?bucks(?:_coffee|_reserve|_coffee_company)?",
    "best_buy": r"best_?buy(?:_express|_mobile|_outlet)?",
    "home_depot": r"(?:the_)?home_?depot",
    "target": r"(?:super_?)?target(?:_express)?",
    "walmart": r"wal_?mart(?:_super_?cent(?:er|re)|_neighbou?rhood_market|_market)?",
    "fedex": r"fed_?ex(?:_office.*|_ground|_freight|_express|_(?:ship_?)?cent(?:er|re)|_on_?site)?",
    "ups": r"(?:the_)?ups(?:_store|_customer_cent(?:er|re)|_access_point)?|united_parcel_service",
    "usps": r"usps|united_states_post(?:al_service|_office)|us_post_office",
    "dhl": r"dhl(?:_express|_supply_chain|_global_forwarding)?",
    "amazon": r"amazon(?:_hub|_locker|_delivery_station|_fulfil{1,2}ment_cent(?:er|re))?(?:_[a-z]{3}\d)?",
    "7_eleven": r"7_?eleven",
    "in_n_out_burger": r"in_?n_?out(?:_burger)?",
    "lowes": r"lowes(?:_home_improvement)?",
    "costco": r"costco(?:_wholesale)?",
    "walgreens": r"walgreens(?:_pharmacy)?",
    "cvs": r"cvs(?:_pharmacy)?",
    "kfc": r"kfc|kentucky_fried_chicken",
    "dunkin": r"dunkin(?:_donuts)?",
    "chick_fil_a": r"chick_?fil_?a",
    "dominos": r"dominos(?:_pizza)?",
    "ross": r"ross(?:_dress_for_less)?",
    "carls_jr": r"carls_jr",
}
PATTERNS = [(key, re.compile(pattern)) for key, pattern in ALIASES.items()]
DEPARTMENT = re.compile(
    r"_(?:pharmacy|vision|photo|optical|garden|auto|tire|liquor|money|tool|rental|"
    r"returns|pickup|pick_up|fuel|gas|playplace|play_place|atm|express_vending|"
    r"distribution|fulfillment|fulfilment|warehouse|logistics|shipping|supply_chain|"
    r"delivery_station|locker|hub_locker|supercenter_pharmacy)(?:_|$)"
)
WAREHOUSE = {"warehouse", "distribution_centre", "distribution_center", "logistics"}
FACTORY = {"industrial", "manufacture", "manufacturing", "factory", "works"}
BUSINESS_BUILDINGS = {
    "commercial",
    "office",
    "retail",
    "supermarket",
    "hotel",
    "restaurant",
    "fast_food",
    "mall",
    "kiosk",
    "shop",
    "store",
    "bank",
    "service",
    "gas_station",
    "storage",
    "brewery",
}
FOOD = {
    "restaurant",
    "fast_food",
    "cafe",
    "bar",
    "pub",
    "ice_cream",
    "biergarten",
    "food_court",
    "nightclub",
    "juice_bar",
}
SERVICES = {
    "bank",
    "pharmacy",
    "cinema",
    "car_rental",
    "car_wash",
    "car_repair",
    "money_transfer",
    "dentist",
    "clinic",
    "doctors",
    "hospital",
    "casino",
    "veterinary",
    "theatre",
    "bureau_de_change",
    "vehicle_inspection",
    "spa",
    "driving_school",
    "childcare",
    "language_school",
    "arts_centre",
    "events_venue",
    "conference_centre",
    "gambling",
    "animal_boarding",
    "medical_centre",
}
DEVICES = {
    "vending_machine",
    "atm",
    "parcel_locker",
    "post_box",
    "charging_station",
    "bicycle_rental",
    "payment_terminal",
    "ticket_machine",
    "fuel_pump",
}
SHIPPING = {
    "post_office",
    "postal_service",
    "courier",
    "shipping",
    "parcel_service",
    "parcel",
    "freight_forwarder",
    "post_depot",
    "mailbox",
    "mail_boxes",
    "logistics",
}
SHIP_NAME = re.compile(
    r"\b(?:fed\s?ex|ups|dhl|usps|shipping|parcel service|united parcel|"
    r"postal service|post office|pack (?:and |n )?ship|freight (?:terminal|"
    r"forward|lines|services)|air cargo|mail (?:boxes|center|services))\b",
    re.IGNORECASE,
)
DISTRIBUTION = re.compile(
    r"\b(?:distribution (?:cent(?:er|re)|warehouse|facility|services)|"
    r"fulfil{1,2}ment|delivery station|sort(?:ing|ation) cent(?:er|re)|"
    r"logistics|freight terminal|cross.dock)\b",
    re.IGNORECASE,
)
NON_BUSINESS = {
    "parking",
    "parking_space",
    "parking_entrance",
    "loading_dock",
    "bench",
    "waste_basket",
    "waste_disposal",
    "drinking_water",
    "bicycle_parking",
    "recycling",
    "toilets",
    "water_point",
    "shelter",
    "fountain",
    "clock",
}
PRIVATE_HOMES = {
    "residential",
    "house",
    "detached",
    "apartments",
    "terrace",
    "semidetached_house",
    "bungalow",
    "dormitory",
    "static_caravan",
    "cabin",
    "farm",
    "hut",
    "duplex",
}
EXCLUDE_ROOF = {
    "no",
    "roof",
    "canopy",
    "gazebo",
    "carport",
    "parking",
    "parking_garage",
    "ruins",
    "demolished",
    "destroyed",
    "construction",
    "proposed",
    "tent",
    "greenhouse",
}
LOT_USES = {"retail", "commercial", "industrial", "warehouse", "depot"}


def slug(s):
    stem = unicodedata.normalize("NFKD", s.casefold().replace("&", " and "))
    stem = "".join(c for c in stem if not unicodedata.combining(c) and c not in "'’‘`")
    return re.sub(r"[^\w]+|_+", "_", stem).strip("_")


def alias(label):
    base = re.sub(r"_\d{1,6}$", "", slug(label))
    match = DEPARTMENT.search(base)
    if match:
        base = base[: match.start()]
    for key, pattern in PATTERNS:
        if pattern.fullmatch(base):
            return key
    return ""


def historical(t):
    for key in LIFE:
        if t.get(key, "").casefold() not in ("", "no", "false", "0"):
            return key
    if t.get("opening_hours", "").lower() in ("off", "closed"):
        return "closed"
    for key in ("shop", "building", "office", "amenity"):
        if t.get(key) in LIFE:
            return t[key]
    active = any(
        t.get(k) not in (None, "no", "")
        for k in ("shop", "amenity", "office", "industrial")
    )
    if not active:
        return next((k for k in LIFE if any(a.startswith(k + ":") for a in t)), "")
    return ""


def effective(t):
    """Expose an explicitly historic use in the review stream only."""
    if not any(":" in k and k.partition(":")[0] in LIFE for k in t) or not historical(
        t
    ):
        return t
    out = t.copy()
    for k, value in t.items():
        prefix, sep, part = k.partition(":")
        if sep and prefix in LIFE and part not in out:
            out[part] = value
    return out


def building(t):
    return bool(t.get("building")) and t["building"] not in EXCLUDE_ROOF


def lot(t):
    if t.get("amenity") == "parking" and not building(t):
        return "parking"
    if t.get("shop") in ("mall", "shopping_centre", "shopping_center") and not building(
        t
    ):
        return "mall"
    if t.get("amenity") == "fuel" and not building(t):
        return "fuel"
    if t.get("landuse") in LOT_USES and not building(t):
        return t["landuse"]
    return ""


def identity(t, names):
    """Canonical family, basis, original value, conflict flag."""
    q = t.get("brand:wikidata", "")
    brand = t.get("brand") or t.get("brand:en", "")
    if q in FAMILIES:
        label = FAMILIES[q]
        return (
            label,
            "brand:wikidata",
            q,
            bool(brand and alias(brand) not in ("", label)),
        )
    if brand:
        return alias(brand) or names.get(q) or slug(brand), "brand", brand, False
    if q:
        return names.get(q, slug(q)), "brand:wikidata", q, False
    # A tenant's name outranks an operator (e.g. a parent retail group).
    for key in ("name", "name:en", "official_name", "short_name", "alt_name"):
        for value in t.get(key, "").split(";"):
            if value and (label := alias(value)):
                return label, key + "_alias", value, False
    name = (
        t.get("name")
        or t.get("name:en")
        or t.get("official_name")
        or t.get("short_name")
    )
    if name:
        return slug(name), "name_only", name, False
    op = t.get("operator")
    if op:
        return alias(op) or slug(op), "operator_only", op, False
    return "", "unbranded", "", False


def label_table(items):
    # A shared Wikidata ID, never spatial proximity, reconciles spellings.
    table = defaultdict(Counter)
    for t in items:
        if (
            (qid := t.get("brand:wikidata"))
            and (brand := t.get("brand"))
            and re.fullmatch(r"Q\d+", qid)
        ):
            table[qid][alias(brand) or slug(brand)] += 1
    return {q: min(keys, key=lambda k: (-keys[k], k)) for q, keys in table.items()}


def category(t):
    shop, a, b = t.get("shop", ""), t.get("amenity", ""), t.get("building", "")
    ind, land, office = (
        t.get("industrial", ""),
        t.get("landuse", ""),
        t.get("office", ""),
    )
    label = " ".join(
        t.get(k, "") for k in ("name", "name:en", "brand", "operator", "official_name")
    ).strip()
    if (
        t.get("highway")
        or t.get("public_transport")
        or t.get("military")
        or t.get("man_made")
        in ("surveillance", "advertising", "flagpole", "mast", "tower")
        or a in NON_BUSINESS
        or land in {"military", "residential", "construction"}
        and not building(t)
    ):
        return ""
    if a in DEVICES:
        return a if label or a in ("parcel_locker", "post_box") else ""
    if a == "fuel":
        return "fuel"
    if a in FOOD:
        return a
    if (
        ind
        in {
            "distribution",
            "distribution_center",
            "distribution_centre",
            "logistics",
            "freight",
        }
        or b in WAREHOUSE - {"warehouse"}
        or shop == "distribution"
        or a == "post_depot"
        and b in WAREHOUSE | FACTORY
        or DISTRIBUTION.search(label)
    ):
        return "distribution"
    if b == "warehouse" or ind == "warehouse" or land == "warehouse":
        return "warehouse"
    if (
        a in SHIPPING
        or office in SHIPPING
        or shop in SHIPPING
        or SHIP_NAME.search(label)
        and not re.search(r"\b(?:harbor|american) freight\b", label, re.IGNORECASE)
    ):
        return "shipping"
    if (
        b in FACTORY
        or (ind and ind != "no")
        or t.get("man_made") in ("works", "factory")
    ):
        return "industrial"
    if shop in ("mall", "shopping_centre", "shopping_center") or b == "mall":
        return "mall"
    if shop and shop not in ("no", "vacant"):
        return "retail"
    if not label and not t.get("brand:wikidata"):
        return "industrial_lot" if land == "industrial" else ""
    if a in SERVICES or t.get("healthcare"):
        return a if a in SERVICES else "healthcare"
    if t.get("tourism") in (
        "hotel",
        "motel",
        "resort",
        "hostel",
        "guest_house",
        "apartment",
    ):
        return "lodging"
    if t.get("leisure") in (
        "fitness_centre",
        "sports_centre",
        "bowling_alley",
        "amusement_arcade",
        "escape_game",
        "dance",
        "trampoline_park",
        "golf_course",
        "water_park",
    ):
        return "leisure"
    if office and office not in ("no", "vacant", "government"):
        return "office"
    if t.get("craft"):
        return "craft"
    if land in LOT_USES:
        return land + "_lot"
    if t.get("indoor") in ("room", "area") and not b:
        return "room_label"
    if (
        b in BUSINESS_BUILDINGS
        or b == "yes"
        or t.get("building:part")
        or (t.get("building") and t.get("brand") and b not in PRIVATE_HOMES)
    ):
        return "building_label"
    if (
        t.get("brand")
        or t.get("brand:wikidata")
        or (
            not a
            and not t.get("tourism")
            and not t.get("leisure")
            and alias(t.get("name", ""))
        )
    ):
        return "brand_label"
    return ""


def role(t, key, category):
    if category in DEVICES:
        return "device"
    if category == "fuel":
        return "fuel"
    if category in ("shipping", "warehouse", "distribution", "industrial"):
        return category
    if (
        category.endswith("_lot")
        or category == "mall"
        or t.get("leisure") == "golf_course"
    ):
        return "complex"
    if category in ("building_label", "brand_label", "room_label"):
        return "label"
    if key in TARGETS:
        expected = {
            "mcdonalds": ("fast_food", "restaurant"),
            "starbucks": ("cafe", "fast_food"),
            "home_depot": ("doityourself", "hardware"),
            "best_buy": ("electronics", "computer"),
            "walmart": ("supermarket", "department_store", "superstore", "discount"),
            "target": ("department_store", "supermarket", "superstore", "discount"),
        }
        if (
            t.get("shop") not in expected[key] and t.get("amenity") not in expected[key]
        ) or (DEPARTMENT.search(slug(t.get("name", "")))):
            return "department"
    return "business"


def categories(t, primary):
    """Nonexclusive uses. Preserve e.g. a warehouse with a postal depot."""
    tags = {primary}
    text = " ".join(t.get(k, "") for k in ("name", "brand", "operator", "name:en"))
    if "warehouse" in (t.get("building"), t.get("industrial"), t.get("landuse")):
        tags.add("warehouse")
    if (
        t.get("building") in FACTORY
        or t.get("landuse") == "industrial"
        or t.get("industrial") not in (None, "no")
    ):
        tags.add("industrial")
    if (
        t.get("amenity") in SHIPPING | {"parcel_locker"}
        or t.get("shop") in SHIPPING
        or t.get("office") in SHIPPING
        or DISTRIBUTION.search(text)
        or SHIP_NAME.search(text)
        and not re.search(r"\b(?:harbor|american) freight\b", text, re.IGNORECASE)
    ):
        tags.add("shipping")
    if (
        t.get("shop") == "distribution"
        or DISTRIBUTION.search(text)
        or re.search(r"\bdistribution\b", text, re.IGNORECASE)
    ):
        tags.add("distribution")
    return sorted(tags)
