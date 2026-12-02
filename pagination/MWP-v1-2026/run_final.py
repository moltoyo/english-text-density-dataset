#!/usr/bin/env python3
"""Run frozen MWP-v1-2026 controlled pagination collection."""
from __future__ import annotations
import csv, hashlib, json, platform, statistics, subprocess, sys
from pathlib import Path
from reportlab import Version as REPORTLAB_VERSION
from reportlab.lib.pagesizes import A4, LETTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT=Path(__file__).parent
OUT=ROOT/"f01-final-output"; PDFS=OUT/"pdf-private"
PROTOCOL=ROOT/"f01-protocol-frozen.json"; FIXTURES=ROOT/"f01-fixtures.json"
EXPECTED_PROTOCOL="8a8a1a5312e610e42dc203aac7d01ca50f6b2ec3487eb7e6039c6e89a98fa7ee"
EXPECTED_FIXTURES="7e80a2449c0438009d1116726ba579d90de1c5e80c8174e719407142d1584077"
FONTS={
 "dejavu_sans":(Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),"ae7b7855e115a5966d8b1b3f80f254ccc117ec86f9965e202ee2940453837280"),
 "dejavu_serif":(Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),"8f2c103bfa3fd5de71f1b92b18f21906b5a26871fb7e19a9a4c9af539c3cc7ab")}
PAPERS={"A4":A4,"Letter":LETTER}

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def compact(obj): return json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def build_fixture(spec):
 words=[]
 while len(words)<spec["target_words"]:
  for sentence in spec["sentences"]: words.extend(sentence.split())
 words=words[:spec["target_words"]]
 return [words[i:i+spec["paragraph_words"]] for i in range(0,len(words),spec["paragraph_words"])]
def wrap(words,font,size,width):
 lines=[]; cur=[]
 for word in words:
  if pdfmetrics.stringWidth(" ".join(cur+[word]),font,size)<=width: cur.append(word)
  else:
   if not cur: raise RuntimeError("unbreakable token exceeds width")
   lines.append(cur);cur=[word]
 if cur: lines.append(cur)
 return lines
def inspect_font(pdf):
 p=subprocess.run(["pdffonts",str(pdf)],check=True,capture_output=True,text=True)
 rows=[x.split() for x in p.stdout.splitlines()[2:] if x.strip()]
 matches=[row for row in rows if row and "DejaVu" in row[0]]
 if len(matches)!=1: raise RuntimeError(f"expected one DejaVu font in {pdf}, got {rows}")
 row=matches[0]
 if "TrueType" not in row or row.count("yes")<3 or "DejaVu" not in row[0]: raise RuntimeError(f"font embedding check failed: {row}")
 return {"name":row[0],"type":row[1],"embedded":True,"subset":True,"unicode_map":True,"additional_declared_resources":[x[0] for x in rows if x is not row]}
def render(fixture_spec,paragraphs,paper,font_key,size,mult):
 width,height=PAPERS[paper];margin=72.0;gap=6.0;leading=round(size*mult,4)
 font_path,font_hash=FONTS[font_key]
 if sha(font_path)!=font_hash: raise RuntimeError("font hash mismatch")
 font=f"MWP-{font_key}"; pdfmetrics.registerFont(TTFont(font,str(font_path))) if font not in pdfmetrics.getRegisteredFontNames() else None
 pages=[[]];y=height-margin
 for paragraph in paragraphs:
  for line in wrap(paragraph,font,size,width-2*margin):
   if y-leading<margin: pages.append([]);y=height-margin
   pages[-1].append(line);y-=leading
  y-=gap
  if y<margin: pages.append([]);y=height-margin
 if not pages[-1]: pages.pop()
 case=f"{fixture_spec['id']}__{paper.lower()}__{font_key}__{size}pt__{mult:g}x"
 pdf=PDFS/f"{case}.pdf";PDFS.mkdir(parents=True,exist_ok=True)
 c=Canvas(str(pdf),pagesize=(width,height),pageCompression=0,invariant=1)
 for page in pages:
  t=c.beginText(margin,height-margin-leading);t.setFont(font,size);t.setLeading(leading)
  for line in page:t.textLine(" ".join(line))
  c.drawText(t);c.showPage()
 c.save();font_check=inspect_font(pdf)
 p=subprocess.run(["pdftotext","-layout",str(pdf),"-"],check=True,capture_output=True,text=True)
 extracted=[" ".join(x.split()) for x in p.stdout.split("\f")]
 if extracted and not extracted[-1]:extracted.pop()
 expected=[" ".join(w for line in page for w in line) for page in pages]
 if extracted!=expected:raise RuntimeError(f"per-page extraction mismatch {case}")
 if " ".join(extracted)!=" ".join(w for para in paragraphs for w in para):raise RuntimeError(f"stream mismatch {case}")
 rows=[]
 for idx,(page,text) in enumerate(zip(pages,expected),1):
  rows.append({"study_id":"MWP-v1-2026","fixture_id":fixture_spec["id"],"case_id":case,"paper":paper,"font":font_key,"font_size_pt":size,"line_spacing_multiplier":mult,"leading_pt":leading,"margin_pt":margin,"paragraph_gap_pt":gap,"page":idx,"page_status":"complete" if idx<len(pages) else "partial","words":len(text.split()),"characters_with_spaces":len(text),"characters_without_spaces":len(text.replace(" ","")),"lines":len(page),"text_sha256":hashlib.sha256(text.encode()).hexdigest()})
 return {"case_id":case,"fixture_id":fixture_spec["id"],"paper":paper,"paper_points":[width,height],"font":font_key,"font_sha256":font_hash,"font_size_pt":size,"line_spacing_multiplier":mult,"leading_pt":leading,"pages":len(pages),"complete_pages":len(pages)-1,"pdf_sha256":sha(pdf),"font_check":font_check,"rows":rows}
def write_csv(path,rows,fields):
 with path.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(rows)
def main():
 if sha(PROTOCOL)!=EXPECTED_PROTOCOL or sha(FIXTURES)!=EXPECTED_FIXTURES:raise RuntimeError("frozen input hash mismatch")
 protocol=json.loads(PROTOCOL.read_text());fixtures=json.loads(FIXTURES.read_text())
 cases=[]
 for fixture in fixtures["fixtures"]:
  paragraphs=build_fixture(fixture)
  if sum(map(len,paragraphs))!=7200:raise RuntimeError("fixture length mismatch")
  for paper in protocol["matrix"]["paper"]:
   for font in protocol["matrix"]["font"]:
    for size in protocol["matrix"]["font_size_pt"]:
     for mult in protocol["matrix"]["line_spacing_multiplier"]:cases.append(render(fixture,paragraphs,paper,font,size,mult))
 if len(cases)!=64 or len({x["case_id"] for x in cases})!=64:raise RuntimeError("case accounting failed")
 rows=[r for c in cases for r in c["rows"]]
 summaries=[]
 for c in cases:
  full=[r for r in c["rows"] if r["page_status"]=="complete"]
  summaries.append({"study_id":"MWP-v1-2026","fixture_id":c["fixture_id"],"case_id":c["case_id"],"paper":c["paper"],"font":c["font"],"font_size_pt":c["font_size_pt"],"line_spacing_multiplier":c["line_spacing_multiplier"],"leading_pt":c["leading_pt"],"complete_pages":len(full),"partial_pages":1,"mean_words":round(statistics.fmean(r["words"] for r in full),6),"median_words":round(statistics.median(r["words"] for r in full),6),"min_words":min(r["words"] for r in full),"max_words":max(r["words"] for r in full),"mean_characters_with_spaces":round(statistics.fmean(r["characters_with_spaces"] for r in full),6),"mean_characters_without_spaces":round(statistics.fmean(r["characters_without_spaces"] for r in full),6)})
 env={"python":sys.version.split()[0],"platform":platform.platform(),"reportlab":REPORTLAB_VERSION,"pdftotext":"24.02.0","pdffonts":"24.02.0","protocol_sha256":EXPECTED_PROTOCOL,"fixtures_sha256":EXPECTED_FIXTURES}
 OUT.mkdir(exist_ok=True)
 (OUT/"measurements.json").write_text(json.dumps({"environment":env,"cases":cases},ensure_ascii=False,separators=(",",":"))+"\n")
 (OUT/"summary.json").write_text(json.dumps({"environment":env,"summaries":summaries},indent=2,ensure_ascii=False)+"\n")
 write_csv(OUT/"measurements.csv",rows,list(rows[0]))
 write_csv(OUT/"summary.csv",summaries,list(summaries[0]))
 manifest={"study_id":"MWP-v1-2026","status":"private_final_collection_complete","protocol_sha256":EXPECTED_PROTOCOL,"fixtures_sha256":EXPECTED_FIXTURES,"case_count":len(cases),"page_count":len(rows),"complete_page_count":sum(r["page_status"]=="complete" for r in rows),"partial_page_count":sum(r["page_status"]=="partial" for r in rows),"output_sha256":{p.name:sha(p) for p in [OUT/"measurements.json",OUT/"measurements.csv",OUT/"summary.json",OUT/"summary.csv"]}}
 (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
 print(json.dumps(manifest,indent=2))
if __name__=="__main__":main()
