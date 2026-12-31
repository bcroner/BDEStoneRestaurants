from collections import defaultdict
from typing import Any

# Appliance electrical profile: (watts, voltage, phase_leg, priority_1_is_highest, deferrable)
APPLIANCE_LOADS: dict[str, tuple[int, int, str, int, bool]] = {
    "commercial-convection-deck-oven": (4800, 240, "L1+L2", 1, False),
    "infrared-salamander-broiler": (3600, 240, "L1+L2", 1, False),
    "heavy-gauge-cast-iron-skillet": (3200, 240, "L1+L2", 1, False),
    "immersion-circulator-sous-vide": (1500, 120, "L1", 3, True),
    "high-velocity-air-fryer": (1800, 120, "L2", 2, False),
    "pellet-offset-smoker": (450, 120, "L1", 2, True),
    "planetary-stand-mixer": (850, 120, "L2", 2, True),
    "chamber-vacuum-sealer": (600, 120, "L1", 3, True),
    "commercial-espresso-machine-grinder": (1650, 120, "L1", 1, False),
    "heavy-duty-frozen-drink-blender": (1500, 120, "L2", 1, False),
    "centrifugal-citrus-juicer": (700, 120, "L1", 3, True),
    "kold-draft-large-cube-ice-maker": (480, 120, "L2", 4, True),
    "pacojet-or-batch-ice-cream-freezer": (1200, 120, "L1", 3, True),
    "digital-chocolate-tempering-melter": (500, 120, "L2", 3, True),
    "binchotan-konro-hibachi-grill": (900, 120, "L1", 1, False),
    "carbon-steel-induction-wok": (3500, 240, "L1+L2", 1, False),
    "induction-saucepot-set": (1800, 240, "L1+L2", 2, False),
    "bamboo-steamer-stack": (1800, 240, "L1+L2", 2, False),
    "cast-iron-griddle-press": (3200, 240, "L1+L2", 1, False),
}

# Exact matches, checked before the keyword rules below
ACTION_GEAR: dict[str, list[str]] = {
    "wok_toss": ["carbon-steel-induction-wok"],
    "boil_pasta": ["induction-saucepot-set"],
    "boil_and_mash": ["induction-saucepot-set"],
    "simmer_sauce": ["induction-saucepot-set"],
    "steam_basket": ["bamboo-steamer-stack"],
    "griddle_press": ["cast-iron-griddle-press"],
    "char_grill": ["binchotan-konro-hibachi-grill"],
    "braise_low": ["commercial-convection-deck-oven"],
    "water_bath_bake": ["commercial-convection-deck-oven"],
    "fold_dumplings": [],
    "toss_salad": [],
}

def _active_gear_for_action(action: str, recipe_gear: list[str]) -> list[str]:
    if action in ACTION_GEAR:
        return ACTION_GEAR[action]
    if any(k in action for k in ("cold", "chill", "dry_brine", "marinate", "hydrate")):
        return ["chamber-vacuum-sealer"] if "marinate" in action else []
    if "sous_vide" in action or "steam_artichoke" in action:
        return ["immersion-circulator-sous-vide"]
    if "churn" in action or "spin" in action:
        return ["pacojet-or-batch-ice-cream-freezer"]
    if "temper" in action:
        return ["digital-chocolate-tempering-melter"]
    if "mix" in action or "roll_and_shape" in action or "whip" in action:
        return ["planetary-stand-mixer"]
    if "press" in action:
        return ["centrifugal-citrus-juicer"]
    if "dial_espresso" in action:
        return ["commercial-espresso-machine-grinder"]
    if "blend" in action:
        return ["heavy-duty-frozen-drink-blender"]
    if "smoke" in action:
        return ["pellet-offset-smoker"]
    if "binchotan" in action:
        return ["binchotan-konro-hibachi-grill"]
    if "salamander" in action:
        return ["infrared-salamander-broiler"]
    if "air_fry" in action:
        return ["high-velocity-air-fryer"]
    if "skillet" in action or "sear" in action:
        return ["heavy-gauge-cast-iron-skillet"]
    if "bake" in action:
        return ["commercial-convection-deck-oven"]
    return recipe_gear[:1]

def _step_watts_and_amps(gear_list: list[str]) -> tuple[int, float, float]:
    l1_w = 0
    l2_w = 0
    for g in gear_list:
        w, _, leg, _, _ = APPLIANCE_LOADS.get(g, (300, 120, "L1", 3, True))
        if leg == "L1+L2":
            l1_w += w // 2
            l2_w += w // 2
        elif leg == "L1":
            l1_w += w
        else:
            l2_w += w
    return l1_w + l2_w, round(l1_w / 120.0, 2), round(l2_w / 120.0, 2)

def schedule_breaker_loads(
    courses: list[dict[str, Any]],
    subpanel_amps: int = 100,
) -> dict[str, Any]:
    nec_safe_amps = round(subpanel_amps * 0.80, 2)
    buckets: dict[int, list[dict[str, Any]]] = defaultdict(list)

    for c in courses:
        for step in c["execution_schedule"]:
            active_gear = _active_gear_for_action(step["bot_action"], c["required_gear"])
            w, a_l1, a_l2 = _step_watts_and_amps(active_gear)
            deferrable = bool(active_gear) and all(
                APPLIANCE_LOADS.get(g, (0, 120, "L1", 3, True))[4] for g in active_gear
            )
            buckets[step["t_minus_h"]].append({
                "t_minus_h": step["t_minus_h"],
                "course_role": c["course_role"],
                "dish": c["dish"],
                "bot_action": step["bot_action"],
                "gear": active_gear,
                "watts": w,
                "amps_l1": a_l1,
                "amps_l2": a_l2,
                "deferrable": deferrable,
                "load_shed_shifted_from_h": None,
            })

    for h in sorted(buckets.keys(), reverse=True):
        while True:
            tot_l1 = sum(ev["amps_l1"] for ev in buckets[h])
            tot_l2 = sum(ev["amps_l2"] for ev in buckets[h])
            if max(tot_l1, tot_l2) <= nec_safe_amps:
                break
            candidate = next((ev for ev in buckets[h] if ev["deferrable"]), None)
            if not candidate:
                break
            buckets[h].remove(candidate)
            target_h = h + 1
            candidate["load_shed_shifted_from_h"] = h
            candidate["t_minus_h"] = target_h
            buckets[target_h].append(candidate)

    timeline_report = []
    peak_l1 = 0.0
    peak_l2 = 0.0
    shifted_count = 0

    for h in sorted(buckets.keys(), reverse=True):
        evs = buckets[h]
        l1 = round(sum(e["amps_l1"] for e in evs), 2)
        l2 = round(sum(e["amps_l2"] for e in evs), 2)
        watts = sum(e["watts"] for e in evs)
        peak_l1 = max(peak_l1, l1)
        peak_l2 = max(peak_l2, l2)
        shifted_count += sum(1 for e in evs if e["load_shed_shifted_from_h"] is not None)
        timeline_report.append({
            "t_minus_h": h,
            "total_watts": watts,
            "leg_l1_amps": l1,
            "leg_l2_amps": l2,
            "within_nec_80pct_limit": max(l1, l2) <= nec_safe_amps,
            "active_tasks": evs,
        })

    return {
        "subpanel_rating_amps": subpanel_amps,
        "nec_continuous_limit_amps": nec_safe_amps,
        "peak_leg_l1_amps": peak_l1,
        "peak_leg_l2_amps": peak_l2,
        "load_shed_events_shifted": shifted_count,
        "breaker_trip_risk": max(peak_l1, peak_l2) > subpanel_amps,
        "windows": timeline_report,
    }
