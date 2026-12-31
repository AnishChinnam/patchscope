"""Isometric source diff and inspection lens."""

from pathlib import Path

svg = [
    """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 660">
<style>
  @media (prefers-reduced-motion:no-preference){
    .lens{transform-origin:510px 190px;animation:inspect 6.6s cubic-bezier(.45,0,.55,1) infinite}
    .reflection{animation:glint 3.3s ease-in-out infinite}
    @keyframes inspect{
      0%,100%{transform:translate(0,0)}
      24%,32%{transform:translate(-109px,71px) rotate(-5deg)}
      57%,66%{transform:translate(48px,84px) rotate(3deg)}
      83%{transform:translate(26px,29px) rotate(1deg)}
    }
    @keyframes glint{0%,100%{opacity:.5}50%{opacity:1;transform:translate(6px,4px)}}
  }
</style>
<defs>
<radialGradient id="shadow"><stop stop-color="#06372c" stop-opacity=".52"/><stop offset="1" stop-color="#094734" stop-opacity="0"/></radialGradient>
<linearGradient id="glass" x2=".8" y2="1"><stop stop-color="#ecffff"/><stop offset=".55" stop-color="#5fffd2" stop-opacity=".56"/><stop offset="1" stop-color="#00aa7f"/></linearGradient>
<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M1 0V7" stroke="#11463c" stroke-width="2"/></pattern>
</defs>
<ellipse fill="url(#shadow)" cx="510" cy="537" rx="480" ry="113"/>
<g stroke="#092e27" stroke-width="5" stroke-linejoin="round">"""
]
for i, c in enumerate(["#0eb78b", "#79f1c3", "#fffbe3"]):
    svg.append(
        f'<g transform="translate(0 {138 - i * 69})"><path d="M104 287L549 79 894 210V233L440 455 104 309Z" fill="#092e27"/><path d="M104 287L549 79 894 210 440 432Z" fill="{c}"/>'
    )
    if i < 2:
        svg.append(
            '<path d="M440 434L892 213V232L440 454Z" fill="url(#hatch)" stroke="none"/>'
        )
    svg.append("</g>")
svg.append(
    '<g transform="matrix(.86 .345 -.89 .42 545 108)" stroke="none" fill="#092e27">'
)
for i, w in enumerate([148, 216, 180, 102, 160, 182, 112, 169, 211, 86]):
    y = i * 41
    if i in [4, 5, 6]:
        svg.append(
            f'<rect y="{y}" width="318" height="40" fill="{("#ff896e" if i == 4 else "#85eab5")}"/><path d="M12 {y + 20}h21" stroke="#082d27" stroke-width="6"/>'
        )
    if i in [5, 6]:
        svg.append(f'<path d="M22 {y + 10}v20" stroke="#082d27" stroke-width="6"/>')
    svg.append(
        f'<rect x="{49 + (i % 3) * 18}" y="{y + 12}" width="{w}" height="15" rx="4"/>'
    )
svg.append("""</g>
<g class="lens">
<path d="M605 320L856 504Q875 531 841 541L564 349Z" fill="#01312a" opacity=".2" stroke="none"/>
<path d="M601 258L733 353 704 388 570 291Z" fill="#ffe896"/>
<path d="M699 323Q645 328 648 392L842 544Q914 552 904 476Z" fill="#092e27"/>
<path d="M699 323Q663 329 658 355L855 509Q865 478 904 476Z" fill="#33cb99"/>
<path d="M691 335L871 473" stroke="#dbffb7" stroke-width="7"/>
<circle cx="505" cy="209" r="169" fill="#092e27"/>
<circle cx="510" cy="190" r="169" fill="#13bf8b"/>
<circle cx="510" cy="180" r="165" fill="#fffbe3"/>
<circle cx="510" cy="180" r="142" fill="#092e27"/>
<circle cx="507" cy="188" r="133" fill="url(#glass)"/>
<path d="M463 139L419 186 463 231M553 139L597 186 553 231M527 117L489 254" stroke-width="19" fill="none"/>
<path class="reflection" d="M398 162Q408 100 482 77M394 187V198" stroke="#fff" stroke-width="13" stroke-linecap="round" fill="none"/>
</g></g></svg>""")
Path("public/scene.svg").write_text("\n".join(svg))
