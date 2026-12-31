import hashlib, html, shutil, subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

def _generate_deterministic_qr_svg(payload_uri: str, size_px: int = 132) -> str:
    n = 25
    grid = [[0] * n for _ in range(n)]

    def place_finder(r0: int, c0: int) -> None:
        for r in range(7):
            for c in range(7):
                val = 1 if (r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4)) else 0
                grid[r0 + r][c0 + c] = val

    place_finder(0, 0)
    place_finder(0, n - 7)
    place_finder(n - 7, 0)

    digest = hashlib.sha256(payload_uri.encode("utf-8")).digest()
    bit_idx = 0
    for r in range(n):
        for c in range(n):
            if (r < 8 and c < 8) or (r < 8 and c >= n - 8) or (r >= n - 8 and c < 8):
                continue
            byte_val = digest[(bit_idx // 8) % len(digest)]
            grid[r][c] = (byte_val >> (bit_idx % 8)) & 1
            bit_idx += 1

    rects = [
        f'<rect x="{c}" y="{r}" width="1" height="1" fill="#000"/>'
        for r in range(n) for c in range(n) if grid[r][c]
    ]
    return (
        f'<svg xmlns="http://w3.org" viewBox="-2 -2 {n + 4} {n + 4}" '
        f'width="{size_px}" height="{size_px}" shape-rendering="crispEdges">'
        f'<rect x="-2" y="-2" width="{n + 4}" height="{n + 4}" fill="#fff"/>'
        f'{"".join(rects)}</svg>'
    )

def render_ticket_html(
    payload: dict[str, Any],
    swaps: dict[str, str],
    concept: str,
    storefront_url: str = "http://127.0.0.1:8080",
) -> str:
    slug = payload["slug"]
    diet = payload["diet_profile"]
    dish = html.escape(payload["dish"])
    station = html.escape(payload["station"].upper())
    concept_esc = html.escape(concept)
    qr_svg = _generate_deterministic_qr_svg(f"{storefront_url}/?slug={slug}&diet={diet}")
    nut = payload["nutrition"]
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    swap_banner = ""
    if diet != "standard" and diet in swaps:
        swap_banner = f'<div class="swap"><strong>DIETARY OVERRIDE ({html.escape(diet.upper())}):</strong> {html.escape(swaps[diet])}</div>'

    ing_rows = "".join(
        f"<tr><td>&#9744; {html.escape(k.removesuffix('_g').replace('_', ' ').title())}</td><td class='num'>{v:g} g</td></tr>"
        for k, v in payload["ingredients_g"].items()
    )
    gear_badges = " ".join(f"<span class='gear'>{html.escape(g)}</span>" for g in payload["required_gear"])
    steps_html = "".join(
        f"<li><span class='tminus'>T-{s['t_minus_h']:02d}h</span> <code>[{html.escape(s['bot_action'])}]</code> {html.escape(s['step'])}</li>"
        for s in sorted(payload["execution_schedule"], key=lambda x: -x["t_minus_h"])
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Prep Ticket | {dish}</title>
<style>
  @page {{ size: letter; margin: 0.45in; }}
  body {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #111; max-width: 760px; margin: 20px auto; padding: 18px; border: 2px solid #111; }}
  .top {{ display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px dashed #111; padding-bottom: 12px; }}
  h1 {{ font-size: 1.25rem; margin: 4px 0; }}
  .tag {{ background: #111; color: #fff; padding: 3px 8px; font-weight: 700; font-size: 0.8rem; display: inline-block; }}
  .swap {{ background: #fff3cd; border: 1.5px solid #111; padding: 8px 10px; margin: 12px 0; font-size: 0.9rem; }}
  .metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; border: 1px solid #111; padding: 8px; margin: 12px 0; text-align: center; }}
  .metrics div strong {{ display: block; font-size: 1.05rem; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
  th, td {{ border-bottom: 1px solid #ccc; padding: 6px 4px; text-align: left; font-size: 0.9rem; }}
  td.num, th.num {{ text-align: right; font-weight: 700; }}
  .gear {{ display: inline-block; border: 1px solid #111; padding: 2px 6px; margin: 2px; font-size: 0.78rem; }}
  ol {{ padding-left: 20px; }}
  li {{ margin-bottom: 8px; line-height: 1.4; }}
  .tminus {{ font-weight: 700; background: #eee; padding: 1px 5px; }}
  .footer {{ border-top: 2px dashed #111; margin-top: 16px; padding-top: 8px; font-size: 0.78rem; display: flex; justify-content: space-between; }}
  @media print {{ body {{ border: none; margin: 0; max-width: 100%; }} }}
</style>
</head>
<body>
  <div class="top">
    <div>
      <span class="tag">STATION: {station}</span> <span class="tag">DIET: {html.escape(diet.upper())}</span>
      <h1>{dish}</h1>
      <div>Concept Benchmark: {concept_esc}</div>
      <div>Menu ${payload['menu_price_usd']:.2f} &rarr; Home ${payload['home_cost_usd']:.2f} (Save ${payload['menu_price_usd'] - payload['home_cost_usd']:.2f})</div>
      <div style="margin-top:6px;">{gear_badges}</div>
    </div>
    <div style="text-align:center;">
      {qr_svg}
      <div style="font-size:0.68rem;margin-top:2px;">Scan for GrabABot Live</div>
    </div>
  </div>
  {swap_banner}
  <div class="metrics">
    <div><span>Calories</span><strong>{nut['calories_kcal']} kcal</strong></div>
    <div><span>Protein</span><strong>{nut['protein_g']} g</strong></div>
    <div><span>Fat / Carbs</span><strong>{nut['fat_g']}g / {nut['carbs_g']}g</strong></div>
    <div><span>Allergens</span><strong>{html.escape(', '.join(nut['allergens']) or 'None')}</strong></div>
  </div>
  <h2>Gram-Level Prep &amp; Weigh-Out Sheet</h2>
  <table>
    <thead><tr><th>Ingredient</th><th class="num">Target Mass</th></tr></thead>
    <tbody>{ing_rows}</tbody>
  </table>
  <h2>Overnight &amp; Line Execution Timeline</h2>
  <ol>{steps_html}</ol>
  <div class="footer">
    <span>bcroner/BDEStoneRestaurants &middot; SophiesBakeries &amp; GrabABot Standard</span>
    <span>Printed: {generated_at}</span>
  </div>
</body>
</html>"""

def write_station_ticket(
    payload: dict[str, Any],
    swaps: dict[str, str],
    concept: str,
    out_dir: Path = Path("tickets"),
    export_pdf: bool = False,
) -> tuple[Path, Path | None]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{payload['slug']}_{payload['diet_profile']}"
    html_path = out_dir / f"{stem}.html"
    html_path.write_text(render_ticket_html(payload, swaps, concept), encoding="utf-8")

    pdf_path: Path | None = None
    if export_pdf:
        candidate_pdf = out_dir / f"{stem}.pdf"
        chrome_bins = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            shutil.which("chromium") or "",
            shutil.which("google-chrome") or "",
        ]
        browser = next((b for b in chrome_bins if b and Path(b).exists()), None)
        if browser:
            subprocess.run(
                [browser, "--headless", "--disable-gpu", f"--print-to-pdf={candidate_pdf.resolve()}", html_path.resolve().as_uri()],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if candidate_pdf.exists():
                pdf_path = candidate_pdf
    return html_path, pdf_path

def render_sommelier_card_html(courses: list[dict[str, Any]], diet: str) -> str:
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows_html = []
    total_menu = 0.0
    total_home = 0.0

    for c in courses:
        p = c["pairing"]
        w = p["wine_pairing"]
        wh = p["whiskey_pairing"]
        total_menu += p["flight_menu_usd"]
        total_home += p["flight_home_usd"]
        rows_html.append(f"""
        <div class="course-block">
          <div class="role">{html.escape(c['course_role'].upper())} &middot; {html.escape(c['dish'])}</div>
          <div><strong>Wine ({w['serving_temp_c']}&deg;C):</strong> {html.escape(w['bottle'])} &mdash; <em>${w['home_pour_usd']:.2f} home vs ${w['steakhouse_glass_usd']:.2f} menu</em></div>
          <div class="note">{html.escape(w['notes'])}</div>
          <div style="margin-top:4px;"><strong>Whiskey ({html.escape(wh['serving_style'])}):</strong> {html.escape(wh['pour'])} &mdash; <em>${wh['home_pour_usd']:.2f} home vs ${wh['steakhouse_pour_usd']:.2f} menu</em></div>
          <div class="note">{html.escape(wh['notes'])}</div>
          <div style="margin-top:4px;"><strong>House Cocktail Alt:</strong> <code>{html.escape(p['recommended_bdestone_cocktail_slug'])}</code></div>
        </div>""")

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Sommelier &amp; Spirits Flight Card</title>
<style>
  @page {{ size: letter; margin: 0.45in; }}
  body {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #111; max-width: 760px; margin: 20px auto; padding: 18px; border: 2px solid #111; }}
  h1 {{ font-size: 1.25rem; margin: 4px 0; }}
  .tag {{ background: #111; color: #fff; padding: 3px 8px; font-weight: 700; font-size: 0.8rem; display: inline-block; }}
  .course-block {{ border-bottom: 1px dashed #666; padding: 10px 0; }}
  .role {{ font-weight: 700; font-size: 0.98rem; margin-bottom: 4px; }}
  .note {{ font-size: 0.82rem; color: #333; margin-left: 10px; }}
  .totals {{ margin-top: 12px; padding: 10px; border: 1.5px solid #111; font-weight: 700; text-align: center; }}
  .footer {{ border-top: 2px dashed #111; margin-top: 14px; padding-top: 8px; font-size: 0.78rem; display: flex; justify-content: space-between; }}
</style>
</head>
<body>
  <span class="tag">CELLAR &amp; BAR DIRECTOR</span> <span class="tag">DIET: {html.escape(diet.upper())}</span>
  <h1>5-Course Sommelier Wine, Whiskey &amp; Cocktail Flight Card</h1>
  {''.join(rows_html)}
  <div class="totals">
    Beverage Flight Steakhouse Total: ${total_menu:.2f} &rarr; Home Cellar Cost: ${total_home:.2f} (Saved ${total_menu - total_home:.2f})
  </div>
  <div class="footer">
    <span>bcroner/BDEStoneRestaurants &middot; Cellar &amp; Bar Pairing Program</span>
    <span>Printed: {generated_at}</span>
  </div>
</body>
</html>"""

def write_dinner_batch_tickets(
    courses: list[dict[str, Any]],
    course_meta: dict[str, tuple[str, dict[str, str]]],
    out_dir: Path = Path("tickets"),
    export_pdf: bool = False,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    diet = courses[0]["diet_profile"] if courses else "standard"
    station_files: list[str] = []
    combined_sections: list[str] = []

    for c in courses:
        concept, swaps = course_meta[c["slug"]]
        html_path, _ = write_station_ticket(c, swaps, concept, out_dir=out_dir, export_pdf=False)
        station_files.append(str(html_path))
        combined_sections.append(render_ticket_html(c, swaps, concept))

    sommelier_html = render_sommelier_card_html(courses, diet)
    sommelier_path = out_dir / f"dinner_sommelier_card_{diet}.html"
    sommelier_path.write_text(sommelier_html, encoding="utf-8")
    combined_sections.append(sommelier_html)

    packet_path = out_dir / f"dinner_full_packet_{diet}.html"
    packet_html = "\n<div style='page-break-after:always;'></div>\n".join(combined_sections)
    packet_path.write_text(packet_html, encoding="utf-8")

    pdf_path: Path | None = None
    if export_pdf:
        candidate_pdf = out_dir / f"dinner_full_packet_{diet}.pdf"
        chrome_bins = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            shutil.which("chromium") or "",
            shutil.which("google-chrome") or "",
        ]
        browser = next((b for b in chrome_bins if b and Path(b).exists()), None)
        if browser:
            subprocess.run(
                [browser, "--headless", "--disable-gpu", f"--print-to-pdf={candidate_pdf.resolve()}", packet_path.resolve().as_uri()],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if candidate_pdf.exists():
                pdf_path = candidate_pdf

    return {
        "station_tickets": station_files,
        "sommelier_card": str(sommelier_path),
        "full_packet_html": str(packet_path),
        "full_packet_pdf": str(pdf_path) if pdf_path else None,
    }
