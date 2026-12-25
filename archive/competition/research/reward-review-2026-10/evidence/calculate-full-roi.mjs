import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import {ApiPromise,WsProvider} from '@polkadot/api';
import {readFileSync,writeFileSync} from 'node:fs';
const src=JSON.parse(readFileSync('evidence/full-economics-raw-2026-10-07.json','utf8'));
const api=await ApiPromise.create({provider:new WsProvider('wss://lite.sub.latent.to:443'),noInitWarn:true});
try {
const at=await api.at(src.hash);const sn=at.query.subtensorModule;
// Resolve owner identities in memory at the original block.
const subnetOwners = await at.queryMulti(src.rows.map(r => [sn.subnetOwner, r.netuid]));
const candidates=src.rows.flatMap((r,i)=>r.incentive.map((v,uid)=>({netuid:r.netuid,uid,incentive:Number(v),dividends:Number(r.dividends[uid]),epochAlphaRao:String(r.emission[uid]),subnetOwner:subnetOwners[i].toString()})).filter(x=>x.incentive>0&&x.dividends===0));
const hks=await at.queryMulti(candidates.map(c=>[sn.keys,[c.netuid,c.uid]]));const owners=await at.queryMulti(hks.map(h=>[sn.owner,h.toString()]));
candidates.forEach((c,i)=>{c.hotkey=hks[i].toString();c.ownerAssociated=owners[i].toString()===c.subnetOwner;});
const rows=[];
for(const r of src.rows){const paid=candidates.filter(c=>c.netuid===r.netuid&&!c.ownerAssociated).sort((a,b)=>Number(a.epochAlphaRao)-Number(b.epochAlphaRao));const count=paid.length;const factors=7200/r.tempo;const selected={lowest:paid[0],p25:paid[Math.floor((count-1)*.25)],median:paid[Math.floor((count-1)*.5)],p75:paid[Math.floor((count-1)*.75)],highest:paid[count-1]};const samples={};
 for(const [name,c] of Object.entries(selected)){if(!c){samples[name]=null;continue;}const dayRao=Math.floor(Number(c.epochAlphaRao)*factors);const simulation=await at.call.swapRuntimeApi.simSwapAlphaForTao(r.netuid,String(dayRao));samples[name]={uid:c.uid,epochAlphaRao:c.epochAlphaRao,dailyAlphaRao:String(dayRao),spotGrossUSD:dayRao/1e9*(r.alphaPriceRaw/1e9)*305,swapSimulation:simulation.toJSON()};}
 const allMedian=count<=128?0:paid[count-129];
 rows.push({netuid:r.netuid,registrationUSD:Number(r.burn)/1e9*305,minimumRegistrationUSD:Number(r.minBurn)/1e9*305,nonOwnerPureMinerPositiveCount:count,excludedOwnerPureMinerCount:candidates.filter(c=>c.netuid===r.netuid&&c.ownerAssociated).length,all256MedianSample:allMedian===0?0:allMedian.uid,samples});
}
const out={checkedAt:new Date().toISOString(),sourceCheckedAt:src.checkedAt,finalizedBlock:src.finalizedBlock,hash:src.hash,method:'Latest epoch alpha payout for UID with positive incentive and zero dividends; all such UID coldkeys checked against subnet owner. Scale by 7200/tempo, using 12s blocks. Runtime simulates selling one modeled daily payout at this fixed block. Excludes extrinsic fee, exchange fee, development costs. No guarantee payout or price stays unchanged.',assumedTAOUSD:305,rows};writeFileSync('evidence/full-roi-2026-10-07.json',JSON.stringify(out,null,2));console.log(JSON.stringify(out.rows.map(r=>({sn:r.netuid,reg:r.registrationUSD,n:r.nonOwnerPureMinerPositiveCount,median:r.samples.median?.swapSimulation,lowest:r.samples.lowest?.swapSimulation})),null,2));
}finally{await api.disconnect();}
