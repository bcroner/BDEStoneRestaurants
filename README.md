# BDEStoneRestaurants (`v0.6.0`)

Recreate every signature dish, cocktail, overnight bread, and dessert across the entire **Hillstone Restaurant Group** portfolio (**Hillstone, Houston's, Bandera, Honor Bar, Rutherford Grill, Gulfstream, R+D Kitchen, Palm Beach Grill, Cherry Creek Grill, Los Altos Grill, East Hampton Grill, and White House Tavern**) at home—with gram-level precision, scratch ingredients, dietary swaps, and direct robotic execution via `bcroner/GrabABot` and `bcroner/SophiesBakeries`.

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
bdestone list
bdestone bar
bdestone appetizer
bdestone dessert
bdestone prep --slug houstons-french-dip --diet high_protein
bdestone dinner --speed 36000
```

## License

Licensed under **GNU GPL v3.0 or later** (`LICENSE`).
