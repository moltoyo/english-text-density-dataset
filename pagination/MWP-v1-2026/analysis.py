#!/usr/bin/env python3
"""Deterministic derived tables and SVG for MWP-v1-2026."""
import csv,json,statistics
from pathlib import Path
ROOT=Path(__file__).parent;OUT=ROOT/'f01-final-output'
rows=json.loads((OUT/'summary.json').read_text())['summaries']
factors=['paper','font','font_size_pt','line_spacing_multiplier','fixture_id']
derived=[]
for factor in factors:
 for value in sorted({str(r[factor]) for r in rows}):
  selected=[r for r in rows if str(r[factor])==value]
  derived.append({'factor':factor,'level':value,'cases':len(selected),'marginal_mean_words':round(statistics.fmean(r['mean_words'] for r in selected),6),'marginal_mean_characters_with_spaces':round(statistics.fmean(r['mean_characters_with_spaces'] for r in selected),6)})
with (OUT/'factor-means.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(derived[0]),lineterminator='\n');w.writeheader();w.writerows(derived)
spacing=[r for r in derived if r['factor']=='line_spacing_multiplier']
W,H=760,390;left,bottom=90,320;chart_h=260;bar_w=100;gap=55;mx=max(r['marginal_mean_words'] for r in spacing)
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">','<rect width="100%" height="100%" fill="white"/>','<style>text{font-family:system-ui,sans-serif;fill:#222}.title{font-size:20px;font-weight:600}.label{font-size:14px}.value{font-size:13px;font-weight:600}</style>','<text x="30" y="32" class="title">Mean completed-page words by line spacing</text>','<text x="30" y="55" class="label">Marginal means across papers, fonts, sizes and both synthetic fixtures</text>']
for i,r in enumerate(spacing):
 x=left+i*(bar_w+gap);h=r['marginal_mean_words']/mx*chart_h;y=bottom-h
 parts += [f'<rect x="{x}" y="{y:.2f}" width="{bar_w}" height="{h:.2f}" fill="#485fc7"/>',f'<text x="{x+bar_w/2}" y="{y-8:.2f}" text-anchor="middle" class="value">{r["marginal_mean_words"]:.1f}</text>',f'<text x="{x+bar_w/2}" y="{bottom+24}" text-anchor="middle" class="label">{r["level"]}×</text>']
parts += [f'<line x1="{left-15}" y1="{bottom}" x2="{left+4*(bar_w+gap)-gap+15}" y2="{bottom}" stroke="#333"/>','<text x="30" y="372" class="label">Controlled ReportLab/DejaVu layouts; descriptive, not a universal conversion.</text>','</svg>']
(OUT/'line-spacing.svg').write_text('\n'.join(parts)+'\n')
print(json.dumps({'derived_rows':len(derived),'svg_bars':len(spacing)}))
