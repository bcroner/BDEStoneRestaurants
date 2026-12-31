from typing import Any

HOUSEHOLD_CAPACITY = 8

SOPHIES_BAKERIES_STANDARD: dict[str, Any] = {
    "standard_id": "bcroner/SophiesBakeries-Entry-v1.5",
    "target_household_size": HOUSEHOLD_CAPACITY,
    "robotic_executor": "bcroner/GrabABot",
    "facility_utilities": {
        "electrical_service": "240V Split-Phase 100A Dedicated Culinary Subpanel (Bus A 240V / Bus B 120V load-balanced)",
        "ventilation_cfr": "900 CFM Variable-Speed Make-Up Air Hood + Activated Carbon Binchotan Scrubber",
        "water_filtration": "0.5-Micron Remineralized Reverse-Osmosis Manifold (90 ppm TDS for espresso, ice, and sourdough)",
        "cold_chain_zones": "Dual-Zone 2C Dry-Aging/Retard Chamber + -22C Blast/Custard Curing Drawer",
    },
    "culinary_capabilities": [
        {
            "domain": "1. Overnight Wild-Levain Fermentation & Steam-Deck Baking",
            "menu_coverage": ["Houston's Sourdough Rolls", "Hillstone Country Boule", "SophiesBakeries Brioche & Cinnamon Rolls"],
            "technical_requirements": [
                "Autolyse & enzymatic hydration control at 26.0C +/- 0.3C",
                "Automated coil-fold scheduling followed by 18-26h cold retardation at 3.0C",
                "245C radiant stone-hearth baking with pressurized superheated steam injection",
            ],
            "hardware_spec": "8-Loaf Countertop Steam-Injected Hearth Deck Oven + Temperature-Controlled Levain Proofer (Next-Gen Residential Form Factor)",
            "commercial_existence": "Commercial-only scaled down to custom 240V 8-person residential footprint",
            "grababot_primitives": ["mix_dough", "cold_proof", "roll_and_shape", "deck_bake", "deck_bake_and_glaze"],
        },
        {
            "domain": "2. Precision Thermal Sous-Vide & Dry-Brine Aging",
            "menu_coverage": ["Houston's French Dip Prime Rib", "Hillstone Hawaiian Ribeye", "Thai Steak & Noodle Salad"],
            "technical_requirements": [
                "24h uncovered 2.0C airflow pellicle formation for dry-brined prime rib",
                "12h PID bath stability at 54.0C-55.5C (+/- 0.05C) for 8-portion prime roasts",
                "99.8% chamber vacuum marinading for rapid pineapple-tamari enzymatic tenderization",
            ],
            "hardware_spec": "18-Liter Dual-Chamber PID Thermal Circulator + Benchtop Chamber Vacuum Sealer",
            "commercial_existence": "Available (prosumer/commercial crossover)",
            "grababot_primitives": ["dry_brine", "marinate", "sous_vide_hold", "steam_artichoke"],
        },
        {
            "domain": "3. Live Hardwood Smoke & High-Flux Infrared / Binchotan Searing",
            "menu_coverage": ["Rutherford Grill Oak Prime Rib", "Bandera Smoked Chicken", "Wood-Grilled Castroville Artichoke", "Chicago Spinach Dip Blister"],
            "technical_requirements": [
                "Clean white-oak convective smoke at 105C-110C with zero creosote",
                "800C+ infrared quartz/ceramic salamander top-down Maillard crusting in 60-90 seconds",
                "Smokeless indoor white-binchotan hibachi searing with integrated catalytic exhaust",
            ],
            "hardware_spec": "Indoor Catalytic Binchotan + 850C Infrared Salamander Hybrid Drawer (Not-Yet-Commercialized Residential Appliance)",
            "commercial_existence": "Non-existent in residential market; specified for SophiesBakeries standard",
            "grababot_primitives": ["smoke_protein", "salamander_sear", "salamander_and_toss", "binchotan_char", "salamander_and_crisp"],
        },
        {
            "domain": "4. Heavy-Mass Cast-Iron Conductive Baking & High-Velocity Air-Crisping",
            "menu_coverage": ["Bandera Skillet Cornbread", "Iron-Skillet Cheddar Potato", "Ding's Crispy Chicken", "Masa Chips", "Crab Cakes"],
            "technical_requirements": [
                "Uniform 220C thermal reservoir across 4x 12-inch cast-iron skillets simultaneously",
                "1.5mm rotary deli/mandoline precision shaving for hot prime rib",
                "High-velocity 205C convective air-crisping for 8 chicken fillets or masa batches without deep-fryer oil vats",
            ],
            "hardware_spec": "Quad-Zone Induction Cast-Iron Array + Dual-Basket 205C High-Velocity Crisp Oven + 1.5mm Robotic Slicer",
            "commercial_existence": "Partially non-existent (integrated robotic 1.5mm slicer + multi-skillet induction bridge)",
            "grababot_primitives": ["hydrate_grain", "emulsify_dip", "skillet_bake", "skillet_sear", "air_fry", "cold_set", "slice_and_plate"],
        },
        {
            "domain": "5. Warm-Rice Uramaki Sushi & Sashimi Knife Kinematics",
            "menu_coverage": ["R+D Kitchen California Roll", "Honor Bar Ding's Crispy Rice & Spicy Tuna"],
            "technical_requirements": [
                "Dashi-kombu Koshihikari rice cooking and akazu vinegar seasoning held at 36.0C body temperature",
                "18mm uniform rice-brick pressing and overnight 2C cold-setting",
                "Force-controlled hinoki-mat rolling (non-crushing 1.8N pressure) and ultrasonic/damp yanagiba 8-piece slicing",
            ],
            "hardware_spec": "36C Constant-Temp Hangiri Rice Warmer + Robotic Hinoki Roller & Ultrasonic Yanagiba Cutter (Not-Yet-Commercialized Residential Unit)",
            "commercial_existence": "Non-existent for home kitchens; custom GrabABot end-effector + thermal hangiri",
            "grababot_primitives": ["cook_sushi_rice", "season_and_prep_roll", "roll_and_slice_sushi", "press_and_chill_rice", "sear_and_dress_sushi"],
        },
        {
            "domain": "6. Cryogenic Gelato/Ice Cream Spinning & Precision Chocolate Tempering",
            "menu_coverage": ["Five-Nut Valrhona Brownie", "Florida Key Lime Pie", "Hot Fudge Sundae"],
            "technical_requirements": [
                "Micro-crystalline overrun control at -20C for 8-serving Madagascar vanilla bean ice cream batches",
                "Beta-V crystal chocolate tempering at 31.8C and glossy hot-fudge holding at 58.0C",
                "40% heavy cream Chantilly aeration to exact medium-peak yield stress",
            ],
            "hardware_spec": "8-Beaker Residential Pacojet-Style Micro-Puree Freezer + PID Dual-Well Chocolate Temperer",
            "commercial_existence": "Commercial Pacojet exists; automated dual-well residential temperer/fudge dispenser is custom",
            "grababot_primitives": ["churn_and_cure", "cold_rest_batter", "deck_bake_and_plate", "par_bake_crust", "bake_and_chill_pie", "whip_and_garnish", "spin_and_candy", "temper_fudge", "assemble_sundae"],
        },
        {
            "domain": "7. High-Shear Frozen Mixology, Cold-Press Citrus & 9-Bar Espresso Extraction",
            "menu_coverage": ["Honor Bar Frozen Screwdriver", "Hillstone Espresso Martini", "Rosie Paloma", "Knickerbocker Manhattan", "R+D Apple Martini"],
            "technical_requirements": [
                "22,000 RPM high-shear ice-to-juice emulsification for velvet frozen slush without separation",
                "Nitrogen-blanketed cold-press citrus/apple juicing with ascorbic acid enzymatic lock",
                "9-bar PID 93.5C single-origin espresso extraction + -10C glassware chiller + crystal Kold-Draft ice",
            ],
            "hardware_spec": "Automated 8-Drink Bar Station: Vacuum-Jacketed 22k RPM Blender + Cold-Press Juicer + 9-Bar Espresso + Clear-Ice Maker",
            "commercial_existence": "Non-existent as a unified robotic residential bar module; specified for SophiesBakeries standard",
            "grababot_primitives": ["chill_bar_batch", "blend_frozen", "dial_espresso", "hard_shake_strain", "prep_citrus_rim", "shake_and_top", "cold_marry_batch", "stir_and_strain", "cold_press_apple"],
        },
        {
            "domain": "8. Induction Wok, Pasta, Sauce & Steam Line",
            "menu_coverage": ["Pan-Asian stir-fries", "Fresh and dried pasta", "Pan sauces, chowders and fondue", "Soup dumplings and steamed fish"],
            "technical_requirements": [
                "3.5 kW curved-coil induction to recover wok heat between 150g batches",
                "Rolling boil held in 8 L of salted water with a pasta basket lift",
                "Stacked bamboo steaming at 100C for 8 portions",
            ],
            "hardware_spec": "Curved Induction Wok Hob + Two-Zone Induction Saucepot Range + 3-Tier Bamboo Steamer",
            "commercial_existence": "Available (prosumer/commercial crossover)",
            "grababot_primitives": ["wok_toss", "boil_pasta", "boil_and_mash", "simmer_sauce", "steam_basket", "fold_dumplings"],
        },
        {
            "domain": "9. Griddle, Charcoal Grill, Low Braise & Water-Bath Baking",
            "menu_coverage": ["Burgers and teppan", "Wood-grilled steaks, fish and fajitas", "Short ribs, ragu and carnitas", "Cheesecakes and custards", "Chopped salads"],
            "technical_requirements": [
                "230C flat-top with even heat across the full plate",
                "Covered braising at 140C-150C for up to 4h",
                "Gentle 145C-160C water-bath baking to a 66C cheesecake or 82C custard center",
            ],
            "hardware_spec": "Cast-Iron Griddle and Press + Konro Grill + Deck Oven with Water-Bath Pan",
            "commercial_existence": "Available (prosumer/commercial crossover)",
            "grababot_primitives": ["griddle_press", "char_grill", "braise_low", "water_bath_bake", "toss_salad"],
        },
    ],
}

def get_standard_report(guests: int = HOUSEHOLD_CAPACITY) -> dict[str, Any]:
    scale = guests / HOUSEHOLD_CAPACITY
    return {
        **SOPHIES_BAKERIES_STANDARD,
        "requested_guests": guests,
        "capacity_scale_factor": round(scale, 2),
        "total_capability_domains": len(SOPHIES_BAKERIES_STANDARD["culinary_capabilities"]),
        "total_grababot_primitives": sum(
            len(d["grababot_primitives"]) for d in SOPHIES_BAKERIES_STANDARD["culinary_capabilities"]
        ),
    }
