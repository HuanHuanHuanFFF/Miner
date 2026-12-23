import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import {readFileSync} from 'node:fs';
const snapshot=JSON.parse(readFileSync('evidence/subnet-economics-raw-2026-10-07.json','utf8'));
for(const r of snapshot.rows){const positive=r.incentive.map((v,uid)=>({uid,incentive:v,dividends:r.dividends[uid],epochAlpha:Number(r.emission[uid])/1e9})).filter(x=>x.incentive>0).sort((a,b)=>b.epochAlpha-a.epochAlpha);const pure=positive.filter(x=>x.dividends===0);const median=pure[Math.floor(pure.length/2)];console.log(JSON.stringify({netuid:r.netuid,positiveCount:positive.length,pureCount:pure.length,epochTotal:r.emission.reduce((s,v)=>s+Number(v)/1e9,0),expectedMinerEpoch:r.subnetAlphaOutEmission/1e9*(r.tempo+1)*(1-snapshot.ownerCut/65535)*.5,priceUSD:r.alphaPriceRaw/1e9*305,top:positive.slice(0,5),median,low:pure.slice(-2)},null,2));}
