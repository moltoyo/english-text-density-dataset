import fs from 'node:fs';
const root=process.argv[2]||'f01-final-output';
const m=JSON.parse(fs.readFileSync(`${root}/measurements.json`,'utf8'));
const s=JSON.parse(fs.readFileSync(`${root}/summary.json`,'utf8'));
if(m.cases.length!==64||s.summaries.length!==64)throw new Error('case count');
const byCase=new Map(m.cases.map(c=>[c.case_id,c.rows]));
for(const x of s.summaries){
 const rows=byCase.get(x.case_id).filter(r=>r.page_status==='complete');
 const words=rows.map(r=>r.words).sort((a,b)=>a-b);
 const mean=words.reduce((a,b)=>a+b,0)/words.length;
 const median=words.length%2?words[(words.length-1)/2]:(words[words.length/2-1]+words[words.length/2])/2;
 if(Math.abs(mean-x.mean_words)>5e-7||median!==x.median_words||Math.min(...words)!==x.min_words||Math.max(...words)!==x.max_words)throw new Error(`summary mismatch ${x.case_id}`);
}
const ids=new Set(m.cases.map(c=>c.case_id));
if(ids.size!==64)throw new Error('duplicate case');
console.log(JSON.stringify({status:'pass',cases:64,pages:[...byCase.values()].reduce((n,r)=>n+r.length,0)}));
