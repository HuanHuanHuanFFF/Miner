import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import { ApiPromise, WsProvider } from '@polkadot/api';
import { writeFileSync } from 'node:fs';
const api=await ApiPromise.create({provider:new WsProvider('wss://lite.sub.latent.to:443'),noInitWarn:true});
try {
const hash=await api.rpc.chain.getFinalizedHead();const at=await api.at(hash);const header=await api.rpc.chain.getHeader(hash);const sn=at.query.subtensorModule;const nets=[5,6,11,13,22,61,71,74,120];const fields=['incentive','burn','minBurn','subnetworkN','subnetOwner','collateralLockShare'];
const values=await at.queryMulti(nets.flatMap(n=>fields.map(f=>[sn[f],n])));
const rows=nets.map((netuid,i)=>{const [iv,b,m,count,owner,lock]=values.slice(i*6,i*6+6);const p=iv.toJSON().map((v,uid)=>({uid,value:Number(v)})).filter(x=>x.value>0).sort((a,b)=>b.value-a.value);const total=p.reduce((s,x)=>s+x.value,0);return {netuid,burnTAO:Number(b)/1e9,minBurnTAO:Number(m)/1e9,registrationUSDAt305:Number(b)/1e9*305,registeredCount:Number(count),positiveIncentiveCount:p.length,top5Share:p.slice(0,5).reduce((s,x)=>s+x.value,0)/total,collateralLockShare:lock.toString(),owner:owner.toString(),top:p.slice(0,5).map(x=>({...x,share:x.value/total}))};});
const hotkeys=await at.queryMulti(rows.map(r=>[sn.keys,[r.netuid,r.top[0].uid]]));
const coldkeys=await at.queryMulti(hotkeys.map(hk=>[sn.owner,hk.toString()]));
rows.forEach((r,i)=>r.top[0].ownerAssociated=coldkeys[i].toString()===r.owner);
for (const row of rows) delete row.owner;
const result={checkedAt:new Date().toISOString(),finalizedBlock:Number(header.number),hash:hash.toHex(),scope:'Read-only. Incentive shares are not realized income. Only top UID ownership checked. Owner-associated destinations can burn/recycle. 305 USD/TAO is assumed, not a spot quote. Excludes fees.',rows};writeFileSync('evidence/other-subnets-chain-2026-10-07.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result,null,2));
}finally{await api.disconnect();}
