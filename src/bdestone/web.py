import json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable
from urllib.parse import parse_qsl
from .cart import build_grocery_cart
from .catalog import MENUS, RECIPES_BY_SLUG, dinner_specs
from .nutrition import calculate_nutrition
from .stream import stream_dinner_batch, stream_recipe

HTML_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BDEStoneRestaurants | Home Culinary & GrabABot Storefront</title>
<style>
  body{font-family:system-ui,-apple-system,sans-serif;background:#0d1117;color:#e6edf3;margin:0;padding:20px}
  header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;border-bottom:1px solid #30363d;padding-bottom:14px;margin-bottom:20px}
  h1{margin:0;font-size:1.45rem;color:#58a6ff}
  .controls{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
  select,button,input{background:#161b22;color:#e6edf3;border:1px solid #30363d;border-radius:6px;padding:8px 12px;font-size:.9rem;cursor:pointer}
  button.primary{background:#238636;border-color:#2ea043;font-weight:600}
  button.stream{background:#1f6feb;border-color:#388bfd;font-weight:600}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}
  .card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:14px;display:flex;flex-direction:column;justify-content:space-between}
  .badge{display:inline-block;font-size:.72rem;text-transform:uppercase;background:#21262d;color:#79c0ff;padding:2px 8px;border-radius:12px;margin-bottom:6px}
  .price{color:#3fb950;font-weight:700;margin:6px 0}
  .meta{font-size:.82rem;color:#8b949e;margin-bottom:10px}
  .actions{display:flex;gap:8px}
  #status{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:12px;margin-bottom:18px;font-family:ui-monospace,monospace;font-size:.85rem;color:#a5d6ff}
</style>
</head>
<body>
<header>
  <div><h1>BDEStoneRestaurants v1.0.0</h1><div class="meta">Hillstone-Killer Home Kitchen, Bar &amp; SophiesBakeries + GrabABot Console</div></div>
  <div class="controls">
    <label>Menu: <select id="restaurant"><option value="">All menus</option></select></label>
    <input id="search" type="search" placeholder="Search dishes" aria-label="Search dishes">
    <label>Diet: <select id="diet"><option value="standard">Standard</option><option value="high_protein">High-Protein</option><option value="gluten_free">Gluten-Free</option><option value="dairy_free">Dairy-Free</option></select></label>
    <label>Store: <select id="retailer"><option value="erewhon">Erewhon</option><option value="whole_foods">Whole Foods</option><option value="instacart">Instacart</option></select></label>
    <button class="primary" onclick="streamDinner()">Stream 5-Course Dinner</button>
    <button onclick="exportCart()">Export Grocery Cart</button>
  </div>
</header>
<div id="status">Ready. Select a diet profile and stream any dish or full 5-course dinner to GrabABot (UDP :5570 / WS :8765).</div>
<div class="grid" id="menu"></div>
<script>
let catalog = [];
async function loadMenu() {
  const diet = document.getElementById('diet').value;
  const res = await fetch('/api/recipes?diet=' + encodeURIComponent(diet));
  catalog = await res.json();
  renderMenu();
}
async function loadRestaurants() {
  const menus = await (await fetch('/api/menus')).json();
  const sel = document.getElementById('restaurant');
  for (const m of menus) sel.add(new Option(m.inspired_by, m.slug));
}
function esc(s) {
  const d = document.createElement('div');
  d.textContent = s;
  return d.innerHTML;
}
function renderMenu() {
  const menu = document.getElementById('restaurant').value;
  const q = document.getElementById('search').value.trim().toLowerCase();
  const root = document.getElementById('menu');
  const shown = catalog.filter(r => (!menu || r.menu === menu) && (!q || (r.dish + ' ' + r.concept).toLowerCase().includes(q)));
  root.innerHTML = !shown.length ? '<p>No dishes match. Clear the search or pick another menu.</p>' : shown.map(r => `
    <div class="card">
      <div>
        <span class="badge">${esc(r.category)} &middot; ${esc(r.concept)}</span>
        <h3>${esc(r.dish)}</h3>
        <div class="price">Menu $${r.menu_price_usd.toFixed(2)} &rarr; Home $${r.home_cost_usd.toFixed(2)} (Save $${(r.menu_price_usd - r.home_cost_usd).toFixed(2)})</div>
        <div class="meta">${r.nutrition.calories_kcal} kcal &middot; ${r.nutrition.protein_g}g P / ${r.nutrition.fat_g}g F / ${r.nutrition.carbs_g}g C &middot; Lead: ${r.lead_time_hours}h</div>
      </div>
      <div class="actions">
        <button class="stream" onclick="streamSingle('${r.slug}')">Stream to GrabABot</button>
        <button onclick="inspectRecipe('${r.slug}')">BOM &amp; Macros</button>
      </div>
    </div>
  `).join('');
}
async function streamSingle(slug) {
  const diet = document.getElementById('diet').value;
  document.getElementById('status').textContent = 'Streaming ' + slug + ' (' + diet + ') to GrabABot...';
  const res = await fetch('/api/stream', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({slug, diet})});
  const data = await res.json();
  document.getElementById('status').textContent = data.message;
}
async function streamDinner() {
  const diet = document.getElementById('diet').value;
  document.getElementById('status').textContent = 'Dispatching 5-course dinner batch (' + diet + ')...';
  const res = await fetch('/api/dinner', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({diet, menu: document.getElementById('restaurant').value})});
  const data = await res.json();
  document.getElementById('status').textContent = data.message;
}
async function exportCart() {
  const diet = document.getElementById('diet').value;
  const retailer = document.getElementById('retailer').value;
  const res = await fetch('/api/cart?retailer=' + encodeURIComponent(retailer) + '&menu=' + encodeURIComponent(document.getElementById('restaurant').value) + '&diet=' + encodeURIComponent(diet));
  const data = await res.json();
  document.getElementById('status').textContent = `${data.retailer_name}: ${data.total_packages} packages | Est. $${data.estimated_cart_total_usd.toFixed(2)} (${data.items.length} unique SKUs)`;
}
function inspectRecipe(slug) {
  const r = catalog.find(x => x.slug === slug);
  document.getElementById('status').textContent = `${r.dish} | Allergens: ${r.nutrition.allergens.join(', ') || 'none'} | Ingredients: ${JSON.stringify(r.ingredients_g)}`;
}
document.getElementById('diet').addEventListener('change', loadMenu);
document.getElementById('restaurant').addEventListener('change', renderMenu);
document.getElementById('search').addEventListener('input', renderMenu);
loadRestaurants();
loadMenu();
</script>
</body>
</html>
"""

def serve_storefront(
    conn_factory: Callable,
    payload_builder: Callable,
    host: str = "127.0.0.1",
    port: int = 8080,
    udp_host: str = "127.0.0.1",
    udp_port: int = 5570,
    ws_port: int = 8765,
    speed: float = 18000.0,
) -> None:
    class StoreHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            return

        def _send_json(self, obj: object, code: int = 200) -> None:
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            path, _, query = self.path.partition("?")
            params = dict(parse_qsl(query))
            diet = params.get("diet", "standard")
            if path == "/":
                raw = HTML_PAGE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            elif path == "/api/menus":
                self._send_json(list(MENUS.values()))
            elif path == "/api/recipes":
                conn = conn_factory()
                rows = conn.execute(
                    "SELECT slug, category, concept, dish, menu_price_usd, home_cost_usd, lead_time_hours, ingredients_json FROM recipes"
                ).fetchall()
                conn.close()
                out = []
                for slug, cat, concept, dish, m, h, lt, ing_json in rows:
                    ing = json.loads(ing_json)
                    out.append({
                        "slug": slug, "menu": RECIPES_BY_SLUG.get(slug, {}).get("menu", "custom"), "category": cat, "concept": concept, "dish": dish,
                        "menu_price_usd": m, "home_cost_usd": h, "lead_time_hours": lt,
                        "ingredients_g": ing, "nutrition": calculate_nutrition(ing, diet),
                    })
                self._send_json(out)
            elif path == "/api/cart":
                retailer = params.get("retailer", "erewhon")
                menu = params.get("menu", "")
                conn = conn_factory()
                totals: dict[str, float] = {}
                dishes: list[str] = []
                for dish, ing_json, slug in conn.execute("SELECT dish, ingredients_json, slug FROM recipes"):
                    if menu and RECIPES_BY_SLUG.get(slug, {}).get("menu") != menu:
                        continue
                    dishes.append(dish)
                    for k, v in json.loads(ing_json).items():
                        totals[k] = totals.get(k, 0.0) + v
                conn.close()
                self._send_json(build_grocery_cart(totals, retailer=retailer, diet=diet, target_dishes=dishes))
            else:
                self._send_json({"error": "not found"}, 404)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length) or b"{}")
            diet = body.get("diet", "standard")
            conn = conn_factory()
            if self.path == "/api/stream":
                slug = body.get("slug", "houstons-french-dip")
                payload = payload_builder(conn, slug, diet, "single")
                conn.close()
                threading.Thread(
                    target=stream_recipe,
                    args=(payload, udp_host, udp_port, ws_port, speed),
                    daemon=True,
                ).start()
                self._send_json({"ok": True, "message": f"Streaming {payload['dish']} ({diet}) to GrabABot @ {speed}x"})
            elif self.path == "/api/dinner":
                menu = body.get("menu", "")
                specs = dinner_specs(menu) if menu in MENUS else [
                    ("cocktail", "honor-bar-frozen-screwdriver"),
                    ("appetizer", "hillstone-wood-grilled-globe-artichoke"),
                    ("overnight_bread", "sophies-bakery-overnight-brioche-cinnamon-roll"),
                    ("entree", "hillstone-thai-steak-noodle-salad"),
                    ("dessert", "hillstone-five-nut-brownie"),
                ]
                courses = [payload_builder(conn, s, diet, r) for r, s in specs]
                conn.close()
                threading.Thread(
                    target=stream_dinner_batch,
                    args=(courses, udp_host, udp_port, ws_port, speed),
                    daemon=True,
                ).start()
                self._send_json({"ok": True, "message": f"Streaming 5-course dinner ({diet}) to GrabABot @ {speed}x"})
            else:
                conn.close()
                self._send_json({"error": "not found"}, 404)

    server = ThreadingHTTPServer((host, port), StoreHandler)
    print(f"[STOREFRONT] Live at http://{host}:{port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
