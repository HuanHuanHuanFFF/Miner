import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import {ApiPromise,WsProvider} from '@polkadot/api';
import {writeFileSync} from 'node:fs';
const api=await ApiPromise.create({provider:new WsProvider('wss://lite.sub.latent.to:443'),noInitWarn:true});
try {
console.log('priceMeta',JSON.stringify(api.call.swapRuntimeApi.currentAlphaPrice.meta));console.log('simMeta',JSON.stringify(api.call.swapRuntimeApi.simSwapAlphaForTao.meta));console.log('periodFields',Object.keys(api.query.subtensorModule).filter(k=>/step|epoch|block/i.test(k)));
const hash=await api.rpc.chain.getFinalizedHead();const at=await api.at(hash);const header=await api.rpc.chain.getHeader(hash);const nets=[5,6,11,13,15,22,32,33,34,43,61,62,64,66,67,71,74,120,121];const fields=['incentive','emission','dividends','tempo','burn','subnetAlphaOutEmission','subnetTAO','subnetAlphaIn','recycleOrBurn','minBurn'];
const raw=await at.queryMulti(nets.flatMap(n=>fields.map(f=>[at.query.subtensorModule[f],n])));const ownerCut=await at.query.subtensorModule.subnetOwnerCut();
const rows=nets.map((netuid,i)=>Object.fromEntries([['netuid',netuid],...fields.map((f,j)=>[f,raw[i*fields.length+j].toJSON()])]));
for(const row of rows){row.alphaPriceRaw=(await at.call.swapRuntimeApi.currentAlphaPrice(row.netuid)).toJSON();}
const result={checkedAt:new Date().toISOString(),finalizedBlock:Number(header.number),hash:hash.toHex(),ownerCut:ownerCut.toJSON(),assumedTAOUSD:305,assumedSecondsPerBlock:12,rows};writeFileSync('evidence/full-economics-raw-2026-10-07.json',JSON.stringify(result,null,2));console.log(JSON.stringify({checkedAt:result.checkedAt,block:result.finalizedBlock,ownerCut:result.ownerCut,rows:rows.map(r=>({...r,incentive:undefined,emission:undefined,dividends:undefined}))},null,2));
}finally{await api.disconnect();}
