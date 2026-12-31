# BDEStoneRestaurants (`v1.7.0`)

Cook the food of 50+ polished-casual restaurants, steakhouses and seafood houses at home. The catalog has **51 menus and 280 dishes** with gram-level ingredients, timed prep, dietary swaps, allergens, and robotic execution via `bcroner/GrabABot` and `bcroner/SophiesBakeries`.

**[Browse all the menus](docs/menus/README.md)**

| Family | Inspired by |
|---|---|
| Original catalog | Hillstone, Houston's, Bandera, Honor Bar, Rutherford Grill, Gulfstream, R+D Kitchen and their sister restaurants |
| American | The Cheesecake Factory, Grand Lux Cafe, BJ's, Yard House, Lazy Dog, Claim Jumper, Houlihan's, J. Alexander's, Firebirds, Cooper's Hawk, Seasons 52, True Food Kitchen, Ted's Montana Grill, Culinary Dropout, Lucille's, Wildfire |
| Steakhouse | The Capital Grille, Ruth's Chris, Morton's, Fleming's, Mastro's, Perry's, Del Frisco's Grille, The Keg, Fogo de Chao, Outback |
| Seafood | Bonefish Grill, Legal Sea Foods, McCormick & Schmick's, Eddie V's, Ocean Prime, Chart House, Pappadeaux, Tommy Bahama |
| Italian and pizza | Maggiano's, North Italia, Il Fornaio, Carrabba's, Brio, Buca di Beppo, California Pizza Kitchen |
| Around the world | P.F. Chang's, Din Tai Fung, Benihana, Kona Grill, Uncle Julio's, Javier's, Mon Ami Gabi, The Melting Pot, Earls |

These are home-cook tributes. The recipes and dish names in the 50 newer menus are BDEStone's own, written to capture each restaurant's style; they are not the restaurants' recipes. Restaurant names belong to their owners, and there is no affiliation or endorsement. The dishes have not been test-cooked yet. Menu prices, home costs, nutrition and allergens are estimates, so check product labels if you are cooking for an allergy.

## Architecture

```mermaid
flowchart LR
    A[bdestone CLI & SQLite Catalog] --> B[Gram BOM & Overnight Scheduler]
    B --> C[Dietary Swap Engine: GF / DF / High-Protein]
    B --> D[Multi-Course Dinner Sequencer]
    D --> E[UDP 127.0.0.1:5570 -> bdd_kitchen_sim]
    D --> F[WebSocket ws://127.0.0.1:8765 -> GrabABot]
```

## Quick Start

```bash
pip install -e .
bdestone menus                                # every restaurant menu
bdestone menu --menu cheesecake-factory       # one menu
bdestone prep --slug pf-changs-hoisin-chicken-lettuce-cups --guests 4
bdestone dinner --menu capital-grille --guests 4 --dry-run
bdestone shop --menu din-tai-fung --guests 4  # shopping list for that menu
bdestone serve                                # web storefront on :8080
bdestone list
bdestone bar
bdestone appetizer
bdestone dessert
bdestone prep --slug houstons-french-dip --diet high_protein
bdestone dinner --speed 36000
```

## Adding a menu

Menus are plain text files in `src/bdestone/menus/`. See [docs/ADDING_MENUS.md](docs/ADDING_MENUS.md).

## License

Licensed under **GNU GPL v3.0 or later** (`LICENSE`).
