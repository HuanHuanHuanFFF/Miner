import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import {ApiPromise,WsProvider} from '@polkadot/api';
const api=await ApiPromise.create({provider:new WsProvider('wss://lite.sub.latent.to:443'),noInitWarn:true});
try {console.log('storage',Object.keys(api.query.subtensorModule).filter(x=>/emission|alpha|tao|tempo|recycle|ownerCut|weight/i.test(x)));console.log('runtime',Object.fromEntries(Object.entries(api.call).map(([k,v])=>[k,Object.keys(v)])));console.log('rpc',Object.keys(api.rpc));}finally{await api.disconnect();}
