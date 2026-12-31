from .menus import MENU_RECIPES, MENUS as _FILE_MENUS

GEAR_MANIFEST = [
    "commercial-convection-deck-oven",
    "immersion-circulator-sous-vide",
    "heavy-gauge-cast-iron-skillet",
    "pellet-offset-smoker",
    "high-velocity-air-fryer",
    "planetary-stand-mixer",
    "chamber-vacuum-sealer",
    "infrared-salamander-broiler",
]

RECIPES = [
    {
        "slug": "houstons-french-dip",
        "concept": "Houston's (Irvine)",
        "dish": "Famous French Dip & Overnight Sourdough",
        "menu_price_usd": 31.00,
        "home_cost_usd": 13.80,
        "lead_time_hours": 26,
        "gear": ["planetary-stand-mixer", "commercial-convection-deck-oven", "immersion-circulator-sous-vide"],
        "ingredients_g": {
            "high_extraction_bread_flour_g": 450, "filtered_water_g": 325, "levain_starter_g": 90,
            "sea_salt_g": 10, "usda_prime_ribeye_roast_g": 680, "roasted_beef_marrow_bones_g": 400,
            "horseradish_root_g": 35, "creme_fraiche_g": 60,
        },
        "overnight_timeline": [
            {"t_minus_h": 26, "step": "Mix levain + autolyse flour/water at 26C", "bot_action": "mix_dough"},
            {"t_minus_h": 22, "step": "4x coil folds at 45m intervals; cold retard at 3C", "bot_action": "cold_proof"},
            {"t_minus_h": 14, "step": "Vac-seal prime rib; sous vide 55.5C for 12h", "bot_action": "sous_vide_hold"},
            {"t_minus_h": 2, "step": "Steam-bake sourdough rolls at 245C for 22m", "bot_action": "deck_bake"},
            {"t_minus_h": 0, "step": "Shave 1.5mm slices; ladle bone-marrow jus", "bot_action": "slice_and_plate"},
        ],
        "swaps": {
            "gluten_free": "Swap sourdough roll for psyllium-buckwheat baguette (+25g hydration)",
            "dairy_free": "Replace creme fraiche with whipped avocado-lemon emulsion",
            "high_protein": "Add 80g shaved prime rib + collagen-fortified jus (+26g protein)",
        },
    },
    {
        "slug": "honor-bar-ding-crispy-chicken",
        "concept": "Honor Bar",
        "dish": "Ding's Crispy Chicken Sandwich & Brioche",
        "menu_price_usd": 24.00,
        "home_cost_usd": 7.90,
        "lead_time_hours": 24,
        "gear": ["planetary-stand-mixer", "commercial-convection-deck-oven", "high-velocity-air-fryer"],
        "ingredients_g": {
            "brioche_flour_g": 350, "pasture_egg_yolks_g": 75, "cultured_butter_g": 90,
            "air_chilled_chicken_thigh_g": 260, "buttermilk_g": 180, "potato_starch_g": 110,
            "napa_cabbage_g": 120, "champagne_vinegar_g": 25, "wildflower_honey_g": 20,
        },
        "overnight_timeline": [
            {"t_minus_h": 24, "step": "Knead enriched brioche; overnight bulk retard at 3C", "bot_action": "cold_proof"},
            {"t_minus_h": 12, "step": "Brine chicken thighs in spiced buttermilk", "bot_action": "marinate"},
            {"t_minus_h": 2, "step": "Bake brioche buns at 195C for 16m", "bot_action": "deck_bake"},
            {"t_minus_h": 0, "step": "Dredge in potato starch; air-crisp at 205C for 14m", "bot_action": "air_fry"},
        ],
        "swaps": {
            "gluten_free": "Sorghum-tapioca brioche bun + 100% potato starch crust",
            "dairy_free": "Olive-oil brioche + coconut-kefir brine",
            "high_protein": "Double thigh fillet + Greek yogurt slaw dressing (+34g protein)",
        },
    },
    {
        "slug": "bandera-cornbread-macho-salad",
        "concept": "Bandera",
        "dish": "Cast-Iron Skillet Cornbread & Macho Salad",
        "menu_price_usd": 25.00,
        "home_cost_usd": 8.40,
        "lead_time_hours": 18,
        "gear": ["heavy-gauge-cast-iron-skillet", "pellet-offset-smoker"],
        "ingredients_g": {
            "stone_ground_cornmeal_g": 240, "cultured_buttermilk_g": 260, "brown_butter_g": 85,
            "serrano_chile_g": 18, "pasture_chicken_breast_g": 250, "medjool_dates_g": 45,
            "avocado_g": 110, "goat_cheese_g": 45, "corn_off_cob_g": 90,
        },
        "overnight_timeline": [
            {"t_minus_h": 18, "step": "Soak cornmeal in buttermilk overnight for enzymatic tenderness", "bot_action": "hydrate_grain"},
            {"t_minus_h": 2, "step": "Smoke chicken over white oak at 110C to 71C internal", "bot_action": "smoke_protein"},
            {"t_minus_h": 0, "step": "Bake cornbread in 220C preheated cast iron for 20m", "bot_action": "skillet_bake"},
        ],
        "swaps": {
            "gluten_free": "Naturally gluten-free using 100% stone-ground cornmeal",
            "dairy_free": "Use ghee/olive oil + almond milk; swap goat cheese for marinated tofu",
            "high_protein": "Add 100g smoked chicken + hemp seed crunch (+31g protein)",
        },
    },
    {
        "slug": "rutherford-grill-prime-rib-iron-skillet",
        "concept": "Rutherford Grill",
        "dish": "Oak-Smoked Prime Rib & Iron-Skillet Potato",
        "menu_price_usd": 58.00,
        "home_cost_usd": 24.50,
        "lead_time_hours": 24,
        "gear": ["pellet-offset-smoker", "heavy-gauge-cast-iron-skillet", "infrared-salamander-broiler"],
        "ingredients_g": {
            "usda_prime_standing_rib_g": 450, "kosher_salt_g": 9, "cracked_telicherry_pepper_g": 5,
            "russet_potato_g": 320, "aged_white_cheddar_g": 65, "beef_tallow_g": 30,
        },
        "overnight_timeline": [
            {"t_minus_h": 24, "step": "Dry-brine rib roast uncovered on wire rack at 2C", "bot_action": "dry_brine"},
            {"t_minus_h": 3, "step": "Smoke over Napa oak at 105C to 52C core; rest 30m", "bot_action": "smoke_protein"},
            {"t_minus_h": 0, "step": "90s infrared sear + crisp tallow cheddar skillet potato", "bot_action": "salamander_sear"},
        ],
        "swaps": {
            "gluten_free": "100% gluten-free as engineered",
            "dairy_free": "Omit cheddar; finish potato with roasted garlic-rosemary tallow",
            "high_protein": "550g cut + bone-marrow demi-glace (+24g protein)",
        },
    },
    {
        "slug": "hillstone-hawaiian-ribeye-garlic-toast",
        "concept": "Hillstone / Palm Beach / Cherry Creek / Los Altos / East Hampton / White House Tavern",
        "dish": "Hawaiian Rib-Eye, Grilled Artichoke & Overnight Garlic Loaf",
        "menu_price_usd": 64.00,
        "home_cost_usd": 26.80,
        "lead_time_hours": 26,
        "gear": ["planetary-stand-mixer", "commercial-convection-deck-oven", "immersion-circulator-sous-vide", "infrared-salamander-broiler"],
        "ingredients_g": {
            "usda_prime_ribeye_g": 420, "fresh_pineapple_puree_g": 120, "tamari_g": 60,
            "fresh_ginger_g": 25, "globe_artichoke_g": 300, "sourdough_boule_g": 350,
            "roasted_garlic_confit_g": 40, "cultured_butter_g": 45,
        },
        "overnight_timeline": [
            {"t_minus_h": 26, "step": "Mix & cold-ferment country sourdough boule overnight", "bot_action": "cold_proof"},
            {"t_minus_h": 12, "step": "Vac-seal ribeye with pineapple-tamari-ginger marinade", "bot_action": "marinate"},
            {"t_minus_h": 2, "step": "Sous vide ribeye 54.5C for 90m; steam artichoke 35m", "bot_action": "sous_vide_hold"},
            {"t_minus_h": 0, "step": "Salamander glaze sear + grill garlic sourdough", "bot_action": "salamander_sear"},
        ],
        "swaps": {
            "gluten_free": "Tamari is gluten-free; swap boule for GF olive-rosemary focaccia",
            "dairy_free": "Use roasted garlic olive oil instead of cultured butter",
            "high_protein": "500g ribeye + whipped edamame-artichoke dip (+28g protein)",
        },
    },
    {
        "slug": "rd-gulfstream-jumbo-lump-crab-cake",
        "concept": "R+D Kitchen & Gulfstream",
        "dish": "No-Filler Jumbo Lump Crab Cake & Emerald Kale",
        "menu_price_usd": 38.00,
        "home_cost_usd": 17.50,
        "lead_time_hours": 14,
        "gear": ["heavy-gauge-cast-iron-skillet", "chamber-vacuum-sealer"],
        "ingredients_g": {
            "colossal_jumbo_lump_crab_g": 240, "pasture_egg_yolk_g": 20, "dijon_mustard_g": 12,
            "panko_or_almond_meal_g": 18, "tuscan_kale_g": 140, "roasted_cashews_g": 30,
            "white_miso_sesame_vinaigrette_g": 45,
        },
        "overnight_timeline": [
            {"t_minus_h": 14, "step": "Cold-set formed crab cakes at 2C for zero-binder integrity", "bot_action": "cold_set"},
            {"t_minus_h": 0, "step": "Sear in clarified butter/ghee on cast iron 3m per side", "bot_action": "skillet_sear"},
        ],
        "swaps": {
            "gluten_free": "Use blanched almond flour + gluten-free white miso",
            "dairy_free": "Sear in avocado oil or ghee; dressing is naturally dairy-free",
            "high_protein": "Add 150g grilled wild salmon over emerald kale (+33g protein)",
        },
    },
]

GEAR_MANIFEST.extend([
    "commercial-espresso-machine-grinder",
    "heavy-duty-frozen-drink-blender",
    "centrifugal-citrus-juicer",
    "japanese-bartending-mixology-set",
    "kold-draft-large-cube-ice-maker",
])

BEVERAGES = [
    {
        "slug": "honor-bar-frozen-screwdriver",
        "concept": "Honor Bar & R+D Kitchen",
        "dish": "Fresh-Squeezed Frozen Screwdriver",
        "menu_price_usd": 19.00,
        "home_cost_usd": 3.40,
        "lead_time_hours": 6,
        "gear": ["centrifugal-citrus-juicer", "heavy-duty-frozen-drink-blender"],
        "ingredients_g": {
            "fresh_valencia_orange_juice_g": 150,
            "super_premium_vodka_g": 60,
            "rich_demerara_syrup_2to1_g": 12,
            "fresh_meyer_lemon_juice_g": 8,
            "filtered_ice_cubes_g": 180,
        },
        "overnight_timeline": [
            {"t_minus_h": 6, "step": "Cold-press Valencia oranges; chill juice + vodka to -18C", "bot_action": "chill_bar_batch"},
            {"t_minus_h": 0, "step": "High-shear blend at 22,000 RPM for 18s to velvet slush; serve in frozen coupe", "bot_action": "blend_frozen"},
        ],
        "swaps": {
            "gluten_free": "Use 100% potato or grape-distilled vodka",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "Add 15g unflavored hydrolyzed collagen peptides (+14g protein) or zero-proof ritual spirit",
        },
    },
    {
        "slug": "hillstone-espresso-martini",
        "concept": "Hillstone & Houston's",
        "dish": "Fresh-Pulled Single-Origin Espresso Martini",
        "menu_price_usd": 21.00,
        "home_cost_usd": 4.10,
        "lead_time_hours": 1,
        "gear": ["commercial-espresso-machine-grinder", "japanese-bartending-mixology-set", "kold-draft-large-cube-ice-maker"],
        "ingredients_g": {
            "single_origin_espresso_shot_g": 45,
            "potato_vodka_g": 55,
            "artisan_coffee_liqueur_g": 22,
            "vanilla_bean_demerara_syrup_g": 10,
            "saline_solution_20pct_g": 1,
            "kold_draft_ice_g": 140,
        },
        "overnight_timeline": [
            {"t_minus_h": 1, "step": "Chill Nick & Nora glass to -10C; dial in 18g->36g espresso at 9 bar", "bot_action": "dial_espresso"},
            {"t_minus_h": 0, "step": "Pull hot shot; hard-shake 12s with Kold-Draft ice for dense crema; double-strain", "bot_action": "hard_shake_strain"},
        ],
        "swaps": {
            "gluten_free": "Use certified gluten-free potato vodka + coffee liqueur",
            "dairy_free": "Naturally dairy-free; micro-foam comes purely from espresso oils",
            "high_protein": "Sub 20g cold-brew whey isolate foam cap (+16g protein)",
        },
    },
    {
        "slug": "honor-bar-rosie-paloma-highball",
        "concept": "Honor Bar",
        "dish": "Charred Ruby Grapefruit & Blanco Tequila Paloma",
        "menu_price_usd": 20.00,
        "home_cost_usd": 4.25,
        "lead_time_hours": 4,
        "gear": ["centrifugal-citrus-juicer", "japanese-bartending-mixology-set", "kold-draft-large-cube-ice-maker"],
        "ingredients_g": {
            "additive_free_blanco_tequila_g": 60,
            "fresh_ruby_red_grapefruit_juice_g": 90,
            "fresh_key_lime_juice_g": 15,
            "roasted_agave_nectar_g": 14,
            "mineral_topo_chico_soda_g": 60,
            "maldon_smoked_sea_salt_g": 2,
        },
        "overnight_timeline": [
            {"t_minus_h": 4, "step": "Cold-press ruby grapefruit; rim collins glass with smoked sea salt", "bot_action": "prep_citrus_rim"},
            {"t_minus_h": 0, "step": "Shake tequila, citrus, and agave; strain over crystal spear + top with cold mineral soda", "bot_action": "shake_and_top"},
        ],
        "swaps": {
            "gluten_free": "100% blue weber agave tequila is naturally gluten-free",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "Add 15g marine collagen + electrolyte salt (+14g protein)",
        },
    },
    {
        "slug": "hillstone-the-knickerbocker-manhattan",
        "concept": "Hillstone & Rutherford Grill",
        "dish": "Barrel-Rested Rye Manhattan & Luxardo Cherry",
        "menu_price_usd": 22.00,
        "home_cost_usd": 4.90,
        "lead_time_hours": 24,
        "gear": ["japanese-bartending-mixology-set", "kold-draft-large-cube-ice-maker"],
        "ingredients_g": {
            "straight_rye_whiskey_100proof_g": 65,
            "carpano_antica_sweet_vermouth_g": 30,
            "angostura_aromatic_bitters_g": 2,
            "regans_orange_bitters_g": 1,
            "luxardo_maraschino_cherry_g": 12,
        },
        "overnight_timeline": [
            {"t_minus_h": 24, "step": "Batch rye, vermouth, and bitters in glass bottle; cold-marry at 2C", "bot_action": "cold_marry_batch"},
            {"t_minus_h": 0, "step": "Stir 35 revolutions over crystal ice to -6C; strain into frozen coupe with cherry", "bot_action": "stir_and_strain"},
        ],
        "swaps": {
            "gluten_free": "Sub 100% corn bourbon or aged reposado tequila",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "Pair with 40g roasted salted Marcona almonds (+9g protein)",
        },
    },
    {
        "slug": "rd-kitchen-apple-martini",
        "concept": "R+D Kitchen & Honor Bar",
        "dish": "Cold-Pressed Honeycrisp & Granny Smith Apple Martini",
        "menu_price_usd": 20.00,
        "home_cost_usd": 3.85,
        "lead_time_hours": 2,
        "gear": ["centrifugal-citrus-juicer", "japanese-bartending-mixology-set"],
        "ingredients_g": {
            "fresh_granny_smith_honeycrisp_juice_g": 75,
            "super_premium_vodka_g": 60,
            "calvados_apple_brandy_g": 15,
            "fresh_lemon_juice_g": 15,
            "pure_cane_syrup_g": 10,
            "ascorbic_acid_pinch_g": 0.2,
        },
        "overnight_timeline": [
            {"t_minus_h": 2, "step": "Juice apples directly into ascorbic acid + lemon to lock bright emerald color", "bot_action": "cold_press_apple"},
            {"t_minus_h": 0, "step": "Hard-shake with vodka and Calvados; fine-strain into frozen martini glass", "bot_action": "hard_shake_strain"},
        ],
        "swaps": {
            "gluten_free": "100% gluten-free using potato vodka + apple brandy",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "Add 15g clear whey isolate (+13g protein)",
        },
    },
]

RECIPES.extend(BEVERAGES)

GEAR_MANIFEST.extend([
    "pacojet-or-batch-ice-cream-freezer",
    "digital-chocolate-tempering-melter",
    "micro-perforated-tart-rings",
])

DESSERTS = [
    {
        "slug": "hillstone-five-nut-brownie",
        "concept": "Hillstone & Houston's",
        "dish": "Warm Five-Nut Valrhona Brownie & House Vanilla Bean Ice Cream",
        "menu_price_usd": 17.00,
        "home_cost_usd": 4.65,
        "lead_time_hours": 18,
        "gear": [
            "planetary-stand-mixer",
            "commercial-convection-deck-oven",
            "digital-chocolate-tempering-melter",
            "pacojet-or-batch-ice-cream-freezer",
        ],
        "ingredients_g": {
            "valrhona_guanaja_70pct_chocolate_g": 220,
            "cultured_unsalted_butter_g": 170,
            "dark_muscovado_sugar_g": 180,
            "granulated_cane_sugar_g": 90,
            "pasture_whole_eggs_g": 165,
            "t55_pastry_flour_g": 85,
            "dutch_process_cocoa_powder_g": 30,
            "roasted_walnuts_g": 45,
            "toasted_pecans_g": 45,
            "blanched_almonds_g": 35,
            "roasted_hazelnuts_g": 35,
            "macadamia_nuts_g": 35,
            "madagascar_vanilla_bean_ice_cream_g": 140,
            "maldon_flaky_sea_salt_g": 2,
        },
        "overnight_timeline": [
            {"t_minus_h": 18, "step": "Churn Madagascar vanilla bean custard base; cure at -20C overnight", "bot_action": "churn_and_cure"},
            {"t_minus_h": 12, "step": "Toast all five nuts at 165C for 11m; rest brownie batter overnight at 3C for crackly crust", "bot_action": "cold_rest_batter"},
            {"t_minus_h": 0, "step": "Bake at 175C for 24m to 88C fudgy center; top with cold vanilla quenelle & Maldon salt", "bot_action": "deck_bake_and_plate"},
        ],
        "swaps": {
            "gluten_free": "Swap T55 pastry flour for 85g superfine almond-tapioca blend (70:30)",
            "dairy_free": "Use 170g refined coconut oil + coconut-cashew vanilla bean gelato",
            "high_protein": "Sub 30g chocolate micellar casein into batter + whey vanilla ice cream (+22g protein)",
        },
    },
    {
        "slug": "gulfstream-key-lime-pie",
        "concept": "Gulfstream, Hillstone & Palm Beach Grill",
        "dish": "Florida Key Lime Pie, Toasted Graham-Pecan Crust & Chantilly Cream",
        "menu_price_usd": 16.00,
        "home_cost_usd": 4.10,
        "lead_time_hours": 16,
        "gear": [
            "planetary-stand-mixer",
            "commercial-convection-deck-oven",
            "centrifugal-citrus-juicer",
            "micro-perforated-tart-rings",
        ],
        "ingredients_g": {
            "honey_graham_cracker_crumbs_g": 180,
            "toasted_pecan_meal_g": 55,
            "melted_cultured_butter_g": 95,
            "sweetened_condensed_milk_g": 395,
            "pasture_egg_yolks_g": 95,
            "fresh_key_lime_juice_g": 145,
            "key_lime_microplane_zest_g": 8,
            "heavy_whipping_cream_40pct_g": 150,
            "confectioners_sugar_g": 18,
        },
        "overnight_timeline": [
            {"t_minus_h": 16, "step": "Press graham-pecan crust into 23cm ring; par-bake at 175C for 12m", "bot_action": "par_bake_crust"},
            {"t_minus_h": 15, "step": "Bake key lime custard at 160C for 16m until 74C; chill overnight at 2C to set", "bot_action": "bake_and_chill_pie"},
            {"t_minus_h": 0, "step": "Whip 40% Chantilly cream to medium peaks; pipe rosette & microplane fresh zest", "bot_action": "whip_and_garnish"},
        ],
        "swaps": {
            "gluten_free": "Use gluten-free oat-almond graham crumbs + pecan meal",
            "dairy_free": "Sweetened condensed coconut milk + whipped coconut cream Chantilly",
            "high_protein": "Fold 40g unflavored whey isolate into custard + Greek yogurt Chantilly (+28g protein)",
        },
    },
    {
        "slug": "houstons-hot-fudge-sundae",
        "concept": "Houston's & Rutherford Grill",
        "dish": "Warm Dark-Chocolate Hot Fudge Sundae, Candied Pecans & Fresh Whipped Cream",
        "menu_price_usd": 16.00,
        "home_cost_usd": 4.35,
        "lead_time_hours": 14,
        "gear": [
            "pacojet-or-batch-ice-cream-freezer",
            "digital-chocolate-tempering-melter",
            "planetary-stand-mixer",
        ],
        "ingredients_g": {
            "house_vanilla_bean_ice_cream_g": 210,
            "valrhona_70pct_dark_chocolate_g": 110,
            "heavy_whipping_cream_g": 120,
            "light_corn_syrup_or_glucose_g": 35,
            "cultured_butter_g": 20,
            "maple_candied_pecans_g": 45,
            "fresh_chantilly_whipped_cream_g": 55,
            "luxardo_maraschino_cherry_g": 14,
        },
        "overnight_timeline": [
            {"t_minus_h": 14, "step": "Spin vanilla bean ice cream; glaze pecans in maple-cayenne syrup at 170C", "bot_action": "spin_and_candy"},
            {"t_minus_h": 1, "step": "Emulsify Valrhona hot fudge at 58C in tempering melter for glossy pour", "bot_action": "temper_fudge"},
            {"t_minus_h": 0, "step": "Layer warm fudge, two ice cream scoops, fresh Chantilly, candied pecans & Luxardo cherry", "bot_action": "assemble_sundae"},
        ],
        "swaps": {
            "gluten_free": "Naturally 100% gluten-free",
            "dairy_free": "Coconut-oat vanilla ice cream + dark chocolate coconut-cream fudge",
            "high_protein": "High-protein vanilla whey ice cream + collagen hot fudge (+26g protein)",
        },
    },
    {
        "slug": "sophies-bakery-overnight-brioche-cinnamon-roll",
        "concept": "SophiesBakeries Standard / Hillstone Brunch",
        "dish": "Overnight Cultured-Butter Cinnamon Roll & Madagascar Vanilla Bean Glaze",
        "menu_price_usd": 14.00,
        "home_cost_usd": 2.95,
        "lead_time_hours": 24,
        "gear": [
            "planetary-stand-mixer",
            "commercial-convection-deck-oven",
        ],
        "ingredients_g": {
            "high_protein_bread_flour_g": 320,
            "whole_milk_g": 140,
            "pasture_eggs_g": 65,
            "cultured_butter_g": 115,
            "dark_brown_sugar_g": 110,
            "ceylon_cinnamon_g": 14,
            "cream_cheese_g": 85,
            "vanilla_bean_paste_g": 8,
        },
        "overnight_timeline": [
            {"t_minus_h": 24, "step": "Develop brioche windowpane; laminate with Ceylon cinnamon brown-butter paste", "bot_action": "roll_and_shape"},
            {"t_minus_h": 20, "step": "Cold-proof shaped spirals covered at 3C overnight", "bot_action": "cold_proof"},
            {"t_minus_h": 0, "step": "Bake at 180C for 22m until golden; glaze warm with vanilla cream-cheese icing", "bot_action": "deck_bake_and_glaze"},
        ],
        "swaps": {
            "gluten_free": "Psyllium-sorghum enriched sweet dough (+20g milk hydration)",
            "dairy_free": "Vegan cultured oat butter + coconut cream-cheese glaze",
            "high_protein": "Sub 45g unflavored whey-casein blend into brioche dough (+24g protein)",
        },
    },
]

RECIPES.extend(DESSERTS)

APPETIZERS = [
    {
        "slug": "hillstone-chicago-spinach-artichoke-dip",
        "concept": "Hillstone & Houston's",
        "dish": "Chicago-Style Cast-Iron Spinach & Artichoke Dip with Warm Masa Chips",
        "menu_price_usd": 19.00,
        "home_cost_usd": 6.20,
        "lead_time_hours": 4,
        "gear": [
            "heavy-gauge-cast-iron-skillet",
            "infrared-salamander-broiler",
            "high-velocity-air-fryer",
        ],
        "ingredients_g": {
            "baby_spinach_leaves_g": 220,
            "marinated_artichoke_hearts_g": 180,
            "aged_gruyere_cheese_g": 85,
            "parmigiano_reggiano_g": 55,
            "cultured_cream_cheese_g": 110,
            "creme_fraiche_g": 65,
            "roasted_garlic_cloves_g": 18,
            "fresh_nixtamal_corn_tortillas_g": 160,
            "fresh_salsa_verde_g": 60,
        },
        "overnight_timeline": [
            {"t_minus_h": 4, "step": "Blanch spinach, press dry to 65% moisture, fold into warm Gruyere-Reggiano base", "bot_action": "emulsify_dip"},
            {"t_minus_h": 0, "step": "Blister under infrared salamander 2m; air-crisp fresh masa triangles at 195C for 6m", "bot_action": "salamander_and_crisp"},
        ],
        "swaps": {
            "gluten_free": "Naturally 100% gluten-free using pure nixtamal corn masa chips",
            "dairy_free": "Cashew-nutritional yeast cream base + dairy-free smoked almond Gruyere",
            "high_protein": "Blend 60g cottage cheese + 25g unflavored whey into dip base (+28g protein)",
        },
    },
    {
        "slug": "honor-bar-dings-crispy-sushi",
        "concept": "Honor Bar & R+D Kitchen",
        "dish": "Ding's Crispy Rice Cakes with Spicy Bigeye Tuna & Avocado",
        "menu_price_usd": 23.00,
        "home_cost_usd": 8.90,
        "lead_time_hours": 12,
        "gear": [
            "heavy-gauge-cast-iron-skillet",
            "chamber-vacuum-sealer",
        ],
        "ingredients_g": {
            "koshihikari_sushi_rice_g": 240,
            "seasoned_rice_vinegar_g": 28,
            "sashimi_grade_bigeye_tuna_g": 170,
            "kewpie_mayo_g": 24,
            "fermented_chili_paste_g": 10,
            "hass_avocado_g": 80,
            "cold_pressed_sesame_oil_g": 12,
            "maldon_sea_salt_g": 2,
        },
        "overnight_timeline": [
            {"t_minus_h": 12, "step": "Steam Koshihikari rice, season, press into 18mm sheet pan, and cold-set at 2C overnight", "bot_action": "press_and_chill_rice"},
            {"t_minus_h": 0, "step": "Pan-sear rice bricks golden in cast iron; top with hand-minced spicy tuna & avocado", "bot_action": "sear_and_dress_sushi"},
        ],
        "swaps": {
            "gluten_free": "Use gluten-free tamari in tuna dressing (100% gluten-free)",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "Increase sashimi bigeye tuna portion to 240g (+18g protein)",
        },
    },
]

RECIPES.extend(APPETIZERS)

GEAR_MANIFEST.extend([
    "hinoki-sushi-mat-and-yanagiba-knife",
    "binchotan-konro-hibachi-grill",
])

SEASONALS_AND_SUSHI = [
    {
        "slug": "rd-kitchen-california-roll",
        "concept": "R+D Kitchen & Honor Bar",
        "dish": "Warm Koshihikari Rice & Dungeness Crab California Roll",
        "menu_price_usd": 24.00,
        "home_cost_usd": 8.60,
        "lead_time_hours": 3,
        "gear": ["hinoki-sushi-mat-and-yanagiba-knife"],
        "ingredients_g": {
            "koshihikari_sushi_rice_g": 180,
            "red_akazu_sushi_vinegar_g": 22,
            "fresh_dungeness_crab_leg_meat_g": 115,
            "hass_avocado_g": 65,
            "persian_cucumber_julienne_g": 45,
            "yaki_sushi_nori_sheet_g": 6,
            "toasted_white_sesame_seeds_g": 8,
            "fresh_grated_hon_wasabi_g": 6,
        },
        "overnight_timeline": [
            {"t_minus_h": 3, "step": "Wash Koshihikari rice until clear; soak 30m and cook in dashi-kombu water", "bot_action": "cook_sushi_rice"},
            {"t_minus_h": 1, "step": "Season warm rice with aged akazu vinegar; chill Dungeness crab and slice avocado", "bot_action": "season_and_prep_roll"},
            {"t_minus_h": 0, "step": "Roll uramaki on hinoki mat while rice is body-temperature (36C); slice 8 pieces with damp yanagiba", "bot_action": "roll_and_slice_sushi"},
        ],
        "swaps": {
            "gluten_free": "Use 100% brewed gluten-free tamari + pure akazu rice vinegar",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "Double Dungeness crab fill to 200g (+19g protein)",
        },
    },
    {
        "slug": "hillstone-thai-steak-noodle-salad",
        "concept": "Hillstone & Houston's",
        "dish": "Chargrilled Prime Filet Thai Steak & Glass Noodle Salad",
        "menu_price_usd": 33.00,
        "home_cost_usd": 14.10,
        "lead_time_hours": 12,
        "gear": ["immersion-circulator-sous-vide", "infrared-salamander-broiler"],
        "ingredients_g": {
            "usda_prime_tenderloin_filet_g": 240,
            "mung_bean_vermicelli_noodles_g": 95,
            "mango_julienne_g": 70,
            "heirloom_cherry_tomatoes_g": 85,
            "thai_basil_cilantro_mint_g": 35,
            "roasted_peanuts_g": 28,
            "red_boat_fish_sauce_lime_dressing_g": 65,
            "avocado_g": 75,
        },
        "overnight_timeline": [
            {"t_minus_h": 12, "step": "Marinate prime tenderloin in lemongrass, garlic, and tamari at 2C", "bot_action": "marinate"},
            {"t_minus_h": 1, "step": "Sous vide tenderloin 54C for 55m; hydrate mung bean glass noodles and shock cold", "bot_action": "sous_vide_hold"},
            {"t_minus_h": 0, "step": "Blister filet 60s under infrared broiler; slice thin over herbs, mango, avocado & lime dressing", "bot_action": "salamander_and_toss"},
        ],
        "swaps": {
            "gluten_free": "100% gluten-free using mung bean noodles and gluten-free tamari",
            "dairy_free": "Naturally 100% dairy-free",
            "high_protein": "320g prime tenderloin + roasted edamame crunch (+24g protein)",
        },
    },
    {
        "slug": "hillstone-wood-grilled-globe-artichoke",
        "concept": "Hillstone, Rutherford Grill & Los Altos Grill",
        "dish": "Binchotan-Grilled Jumbo Castroville Artichoke & Meyer Lemon Remoulade",
        "menu_price_usd": 21.00,
        "home_cost_usd": 6.45,
        "lead_time_hours": 2,
        "gear": ["binchotan-konro-hibachi-grill", "immersion-circulator-sous-vide"],
        "ingredients_g": {
            "jumbo_castroville_artichoke_g": 420,
            "extra_virgin_olive_oil_g": 30,
            "meyer_lemon_juice_g": 25,
            "pasture_egg_yolk_remoulade_g": 75,
            "capers_and_cornichons_g": 18,
            "smoked_spanish_paprika_g": 2,
            "maldon_flaky_sea_salt_g": 3,
        },
        "overnight_timeline": [
            {"t_minus_h": 2, "step": "Trim artichoke choke, halve lengthwise, and steam-braise in lemon-herb water until tender", "bot_action": "steam_artichoke"},
            {"t_minus_h": 0, "step": "Brush cut face with olive oil and char over white-hot binchotan coals 3m; plate with remoulade", "bot_action": "binchotan_char"},
        ],
        "swaps": {
            "gluten_free": "Naturally 100% gluten-free",
            "dairy_free": "Naturally 100% dairy-free (egg-yolk olive oil remoulade)",
            "high_protein": "Serve with 90g whipped Greek yogurt-caper remoulade (+11g protein)",
        },
    },
]

RECIPES.extend(SEASONALS_AND_SUSHI)

GEAR_MANIFEST.extend([
    "carbon-steel-induction-wok",
    "induction-saucepot-set",
    "bamboo-steamer-stack",
    "cast-iron-griddle-press",
])

# Knockoff menus from other restaurant groups live in menus/*.menu
for _r in RECIPES:
    _r["menu"] = "hillstone"
MENUS = {
    "hillstone": {"slug": "hillstone", "inspired_by": "Hillstone Restaurant Group", "cuisine": "American"},
    **_FILE_MENUS,
}
RECIPES.extend(MENU_RECIPES)
RECIPES_BY_SLUG = {r["slug"]: r for r in RECIPES}

for _bucket, _name in (
    (BEVERAGES, "bar"), (APPETIZERS, "appetizer"), (DESSERTS, "dessert"), (SEASONALS_AND_SUSHI, "seasonal"),
):
    _bucket.extend(r for r in MENU_RECIPES if r["category"] == _name)


def dishes_for(menu: str) -> list[dict]:
    if menu not in MENUS:
        raise ValueError(f"Unknown menu: {menu}. Run `bdestone menus` for the list.")
    return [r for r in RECIPES if r["menu"] == menu]


def dinner_specs(menu: str) -> list[tuple[str, str]]:
    """Pick a full dinner (cocktail, starter, two mains, dessert) from one menu."""
    def pick(bucket: list[dict]) -> list[str]:
        return [r["slug"] for r in bucket if r["menu"] == menu]

    dishes = dishes_for(menu)
    starters_bar_sweets = {r["slug"] for b in (BEVERAGES, APPETIZERS, DESSERTS) for r in b}
    mains = [r["slug"] for r in dishes if r["slug"] not in starters_bar_sweets]
    return [
        ("cocktail", pick(BEVERAGES)[0]), ("appetizer", pick(APPETIZERS)[0]),
        ("entree", mains[0]), ("second_entree", mains[1]), ("dessert", pick(DESSERTS)[0]),
    ]
