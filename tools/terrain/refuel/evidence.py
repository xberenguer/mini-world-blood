"""Turn explicit tags into evidence rows without filling unknowns."""
import json
import re

from .source import LIFE

POWER = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*(W|kW|MW)", re.I)
POWER_RANGE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*[-–]\s*([0-9]+(?:\.[0-9]+)?)\s*(W|kW|MW)", re.I)
RATINGS = ("charging_station:output", "charging_station:max_power", "charging_station:power",
           "charging_station:maxpower", "max_power", "maxpower", "max_output", "output")
SPEED = ("charging_station:speed", "charging_speed", "charge_speed", "charging:speed")
ACCESS = ("access", "charging_station:access", "vehicle", "motor_vehicle", "motorcar")
PRIVATE = {"no", "private", "employees", "permit", "military", "delivery", "agricultural",
           "restricted", "residents", "destination", "emergency", "forestry"}
DEF = {"adblue", "ad_blue", "def", "diesel_exhaust_fluid", "diesel_exhaust_fluid_adblue"}


def quantity(raw):
    """Only an explicit, unambiguous power and unit can be normalized."""
    m = POWER.fullmatch(raw.strip())
    if not m:
        return None
    amount = float(m.group(1))
    return round(amount*{"w": .001, "kw": 1., "mw": 1000.}[m.group(2).lower()], 6)


def first(t, keys):
    key = next((k for k in keys if t.get(k)), "")
    return key, t.get(key, "")


def access(t):
    values = {t[k].lower() for k in ACCESS if t.get(k)}
    if values & PRIVATE or t.get("private") == "yes":
        return "restricted"
    if t.get("membership") == "yes" or values & {"members", "membership", "club"}:
        return "members"
    if any(t.get(k+":conditional") for k in ACCESS):
        return "conditional"
    if values & {"customers", "customer", "guests"}:
        return "customers"
    general = {t[k].lower() for k in ("access", "charging_station:access") if t.get(k)}
    if not general:
        return "unspecified"
    if general <= {"yes", "public", "permissive"}:
        return "permissive" if "permissive" in general else "explicit_yes"
    return "other"


def limits(t):
    reasons = set()
    for word in LIFE:
        if t.get(word, "no").lower() not in ("", "0", "no", "false") or any(
                word+":"+k in t for k in ("amenity", "man_made", "charging_station")):
            reasons.add("lifecycle_"+word)
    if t.get("opening_hours", "").lower() in ("closed", "off"):
        reasons.add("closed")
    if access(t) in ("members", "restricted", "conditional", "other"):
        reasons.add("access_"+access(t))
    if ("school buses" in t.get("description", "").lower() or
            "cardlock" in t.get("name", "").lower()):
        reasons.add("fleet_review")
    if t.get("amenity") == "bicycle_charging_station" or (
            t.get("bicycle") == "yes" and t.get("motorcar") != "yes"):
        reasons.add("vehicle_class_review")
    if t.get("boat") == "yes" or t.get("aeroway") or any(
            k.lower() in {"fuel:100ll", "fuel:jet_a", "fuel:avgas"} and v == "yes" for k, v in t.items()):
        reasons.add("marine_or_aviation")
    return reasons


def bank_evidence(t, count, output):
    """Match an explicitly labelled set of banks to parallel tag values."""
    if not count or ";" not in count or ";" not in output:
        return []
    numbers = [x.strip() for x in count.split(";")]
    watts = [x.strip() for x in output.split(";")]
    rows = re.findall(r"\b([0-9]+) (?:expansion )?(?:posts|chargers|stalls) (?:are|at) "
                      r"([0-9]+(?:\.[0-9]+)?)\s*kW\b", t.get("description", ""), re.I)
    if len(rows) != len(numbers) or len(rows) != len(watts):
        return []
    if rows != list(zip(numbers, watts)):
        return []
    return [(int(a), float(b)) for a, b in rows]


def connectors(t):
    names = sorted({k.split(":")[1] for k in t if k.startswith("socket:") and k.split(":")[1]})
    for sock in names:
        key = "socket:"+sock
        evidence = {k: v for k, v in t.items() if k == key or k.startswith(key+":")}
        raw = t.get(key, "").strip()
        count = int(raw) if re.fullmatch("[0-9]{1,5}", raw) else None
        presence = "yes" if raw.lower() == "yes" or (count or 0) > 0 else (
            "no" if raw.lower() == "no" or count == 0 else "unspecified")
        rating, output = first(t, (key+":output", key+":max_power", key+":power", key+":maxpower"))
        kw = quantity(output)
        low = None
        split = bank_evidence(t, raw, output) if len(names) == 1 else []
        basis = "explicit_unit" if kw is not None else ""
        span = POWER_RANGE.fullmatch(output.strip())
        if span and float(span[1]) <= float(span[2]):
            low, kw = quantity(span[1]+span[3]), quantity(span[2]+span[3])
            basis = "explicit_range_max"
        if split:
            count = sum(n for n, _ in split)
            presence = "yes"
            kw = max(k for _, k in split)
            basis = "tag_and_description_max"
        issues = []
        if output and kw is None:
            issues.append("no_output_unit" if re.fullmatch(r"[\d.; ]+", output) else "unparsed_output")
        if presence == "no" and output:
            issues.append("conflicting_output")
        if sock == "type" and re.fullmatch(r"[a-z]+[0-9]+(?:_[a-z]+)?", raw):
            # A type in the value carries no information about port count.
            sock = raw
            issues.append("type_in_value")
        elif raw and presence == "unspecified":
            issues.append("unparsed_count")
        yield dict(socket=sock, tag=key, value=t.get(key, ""), availability=presence,
                   count=count, output_tag=rating, output_raw=output, power_kw=kw, power_basis=basis,
                   range_min_kw=low, banks_kw=json.dumps(split) if split else "",
                   current_raw=t.get(key+":current", ""), voltage_raw=t.get(key+":voltage", ""),
                   speed_raw=t.get(key+":speed", ""), evidence=json.dumps(evidence, sort_keys=True),
                   flags="|".join(issues))


def fuels(t):
    for key, value in sorted(t.items()):
        k = key.lower()
        if not (k.startswith("fuel:") or k in ("fuel", "adblue", "def")):
            continue
        product = k.removeprefix("fuel:")
        grade = re.fullmatch("octane_([0-9]+)", product)
        family = product.split(":")[0]
        if family in DEF:
            group = "def"
        elif grade:
            group = "octane_tag"
        elif family in ("discount", "price", "payment", "brand", "ref", "operator", "fuel", "service"):
            group = "other_tag"
        else:
            group = "fuel_tag"
        yield dict(tag=key, value=value, group=group, product=product,
                   availability=value.lower() if value.lower() in ("yes", "no") else "other",
                   octane_literal=grade[1] if grade else "")


def ratings(t):
    sockets = list(connectors(t))
    known = [s["power_kw"] for s in sockets if s["power_kw"] is not None and s["availability"] != "no"]
    key, output = first(t, RATINGS)
    speed_tag, speed = first(t, SPEED)
    if not speed and t.get("charging_station") in ("slow", "fast", "rapid", "ultra_fast"):
        speed_tag, speed = "charging_station", t["charging_station"]
    return dict(output_tag=key, output_raw=output, power_kw=quantity(output),
                max_socket_kw=max(known, default=None), speed_tag=speed_tag, speed_raw=speed,
                capacity_raw=t.get("capacity", ""), charging_capacity_raw=t.get("capacity:charging", ""),
                socket_families=len(sockets), voltage_raw=t.get("voltage", ""), current_raw=t.get("current", ""))


def gaps(t, kind):
    """Hold unsupported attributes separately from location reliability."""
    missing = set()
    if kind in ("fuel", "charging_station") and access(t) == "unspecified":
        missing.add("no_general_access_tag")
    if kind == "fuel" and not any(p["availability"] == "yes" and p["group"] != "other_tag"
                                  for p in fuels(t)):
        missing.add("no_affirmative_fuel_tag")
    if kind in ("charging_station", "charge_point"):
        info = ratings(t)
        if not info["socket_families"]:
            missing.add("no_socket_family")
        if info["max_socket_kw"] is None and info["power_kw"] is None:
            missing.add("no_unit_verified_power")
        if not t.get("network"):
            missing.add("no_network_tag")
        for entry in connectors(t):
            if entry["flags"]:
                missing.update(entry["flags"].split("|"))
    return sorted(missing)
