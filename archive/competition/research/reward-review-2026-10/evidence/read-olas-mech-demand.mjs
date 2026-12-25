import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import {writeFileSync} from 'node:fs';
const endpoint='https://api.subgraph.autonolas.tech/api/proxy/marketplace-gnosis';
const query='{ meches(first: 20, orderBy: totalDeliveriesTransactions, orderDirection: desc) { id address mechFactory totalDeliveriesTransactions service { id totalDeliveries } } _meta { block { number timestamp } hasIndexingErrors } }';
const res=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query})});const raw=await res.text();let result;try{result=JSON.parse(raw)}catch{result={bodyPreview:raw.slice(0,400)}}const out={checkedAt:new Date().toISOString(),status:res.status,endpoint,result};writeFileSync('evidence/olas-mech-demand-read-2026-10-07.json',JSON.stringify(out,null,2));console.log(JSON.stringify(out,null,2));
