import { fileURLToPath } from 'node:url';
process.chdir(fileURLToPath(new URL('../', import.meta.url)));
import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const data=JSON.parse(await fs.readFile('evidence/reward-catalogue-2026-10-08.json','utf8'));
const chain=JSON.parse(await fs.readFile('evidence/full-roi-2026-10-07.json','utf8'));
const wb=Workbook.create();
const cat=wb.worksheets.add('项目比较');
const cash=wb.worksheets.add('子网现金测算');
const ext=wb.worksheets.add('订单与一次奖励');
const out='outputs/reward-review-2026-10-07';
const dollar='$#,##0.00;($#,##0.00);$0.00';
function base(s,range){s.showGridLines=false;s.getRange(range).format={font:{name:'Arial',size:11,color:'#253047'},verticalAlignment:'center'};}
function title(s,t,last){s.getRange('A2').values=[[t]];s.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:'#142B49'};s.getRange(`A3:${last}3`).format.borders={bottom:{style:'thin',color:'#8497AF'}};}
function head(s,row,labels){s.getRangeByIndexes(row-1,0,1,labels.length).values=[labels];s.getRangeByIndexes(row-1,0,1,labels.length).format={fill:'#203E63',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},wrapText:true,horizontalAlignment:'center',rowHeight:42};}
function widths(s,ws){ws.forEach((w,i)=>s.getRangeByIndexes(0,i,55,1).format.columnWidthPx=w);}
function striped(s,start,end,col){for(let r=start;r<=end;r++){if(r%2===0)s.getRange(`A${r}:${col}${r}`).format.fill='#F2F5F9';}}
base(cat,'A1:K46');title(cat,'技术奖励项目｜费用、工时与领奖条件','I');
cat.getRange('A4').values=[['调查截至2026-10-08；链上快照2026-10-07 23:54北京时间，最终确认区块9232156。']];
cat.getRange('A5').values=[['美元按用户指定$305/TAO折算；模型费排除。未报价的手续费、托管、硬件及证明成本保留未知。']];
cat.getRange('A6').values=[['工时列是建议首轮试验上限；不是交付/获奖时长估计。实际研发、返工、证明和运维工时另记，不折算工资。']];
head(cat,8,['项目','任务','首轮预算(h)','注册费(USD)','奖励依据','提交后追加费用','持续成本','领奖要求','判断']);
const cr=data.rows.map(x=>[x.name,x.task,x.hours,x.registration,x.id?'见子网现金测算；已获奖UID样本':x.reward,x.extra,x.ongoing,x.gate,x.decision]);
cat.getRange(`A9:I${8+cr.length}`).values=cr;striped(cat,9,8+cr.length,'I');
cat.getRange(`A9:I${8+cr.length}`).format.wrapText=true;
cat.getRange(`A9:I${8+cr.length}`).format.rowHeight=96;
cat.getRange(`D9:D${8+cr.length}`).setNumberFormat(dollar);
cat.getRange(`C9:C${8+cr.length}`).format.fill='#FFF2CD';
cat.getRange('K8').values=[['规则来源；链上金额来源见现金测算']];
cat.getRange(`K9:K${8+cr.length}`).values=data.rows.map(x=>[x.url]);
cat.getRange(`K9:K${8+cr.length}`).format.wrapText=false;
widths(cat,[190,220,100,120,330,350,230,370,195,30,980]);
cat.freezePanes.freezeRows(8);cat.freezePanes.freezeColumns(1);cat.tabColor='#203E63';

base(cash,'A1:T35');title(cash,'子网｜先算已知现金，再填完整费用','I');
cash.getRange('A4:D5').values=[['TAO / USD',305,'获奖天数',7],['固定收入情景','非预测','模型费','排除']];
cash.getRange('B4').format.fill='#FFF2CD';cash.getRange('D4').format.fill='#FFF2CD';
cash.getRange('A6').values=[['样本：正激励且dividends=0，排除同冷钱包的子网主人；仍可能含金库、维护者、多UID或大GPU集群。']];
cash.getRange('A7').values=[['按最新epoch×7200/tempo日化后模拟α卖出，已含swap费和滑点，未含交易/提币费；人数不代表获奖概率。']];
cash.getRange('A8').values=[['J列仅为“已知现金÷获奖样本日收入”；K/L空白时N/O保持未知。P列为试验预算，Q列填真实全部工时。']];
head(cash,10,['项目','注册TAO','注册USD','样本日收入TAO','样本USD/日','正奖励UID','样本UID','已知追加USD','已知现金USD','回收已知现金(获奖日)','其余一次费USD','持续费USD/日','情景获奖天数','情景现金净额USD','现金ROI','预算(h)','真实工时(h)','口径限制']);
const order=data.rows.filter(x=>x.id);
const rr=order.map(x=>{const r=chain.rows.find(y=>y.netuid===x.id);return [x.name,r.registrationUSD/305,null,r.samples.median?Number(r.samples.median.swapSimulation.taoAmount)/1e9:0,null,r.nonOwnerPureMinerPositiveCount,r.samples.median?.uid??'无',x.id===62?5:0,null,null,null,null,null,null,null,x.hours,null,x.id===66?'混合数学/压缩任务；不得套成压缩收入；有效旧注册可把B设0；单压缩提交上限3600α':x.id===34?'混合发电/检测赛道；重提交另加0.5TAO':x.id===74?'含维护者奖励；不等于普通PR收益':x.id===64?'UID可代表GPU集群；不能当单卡收入':x.id===62?'14日半衰期；固定日收入仅敏感性情景':x.id===121?'筛选后无普通正激励UID；样本0':([5,11,71,120].includes(x.id)?'当前准入未充分确认；不以此估新人收益':'已获奖UID中位附近样本；非新人预期')];});
cash.getRange(`A11:R${10+rr.length}`).values=rr;striped(cash,11,10+rr.length,'R');
for(let i=0;i<rr.length;i++){let r=i+11;cash.getRange(`C${r}`).formulas=[[`=B${r}*$B$4`]];cash.getRange(`E${r}`).formulas=[[`=D${r}*$B$4`]];cash.getRange(`I${r}`).formulas=[[`=C${r}+H${r}`]];cash.getRange(`J${r}`).formulas=[[`=IF(E${r}>0,I${r}/E${r},"n.a.")`]];cash.getRange(`M${r}`).formulas=[['=$D$4']];cash.getRange(`N${r}`).formulas=[[`=IF(NOT(AND(ISNUMBER(K${r}),ISNUMBER(L${r}))),"n.a.",E${r}*M${r}-I${r}-K${r}-L${r}*M${r})`]];cash.getRange(`O${r}`).formulas=[[`=IF(NOT(AND(ISNUMBER(K${r}),ISNUMBER(L${r}))),"n.a.",IF(I${r}+K${r}+L${r}*M${r}=0,"n.a.",N${r}/(I${r}+K${r}+L${r}*M${r})))`]];}
cash.getRange('C11:C29').setNumberFormat(dollar);cash.getRange('E11:E29').setNumberFormat(dollar);cash.getRange('H11:I29').setNumberFormat(dollar);cash.getRange('K11:L29').setNumberFormat(dollar);cash.getRange('N11:N29').setNumberFormat(dollar);cash.getRange('O11:O29').setNumberFormat('0.0%');cash.getRange('B11:B29').setNumberFormat('0.000000');cash.getRange('D11:D29').setNumberFormat('0.000000');cash.getRange('J11:J29').setNumberFormat('0.00');
cash.getRange('K11:L29').format.fill='#FFF2CD';cash.getRange('Q11:Q29').format.fill='#FFF2CD';cash.getRange('R11:R29').format.wrapText=true;cash.getRange('A11:R29').format.rowHeight=57;
cash.getRange('B11:Q29').format.horizontalAlignment='right';
cash.getRange('T10').values=[['来源：链上原始证据；USD为情景换算']];cash.getRange('T11:T29').values=rr.map(()=>['evidence/full-roi-2026-10-07.json']);
widths(cash,[190,100,110,135,120,90,90,120,125,135,135,135,100,130,100,90,100,400,30,800]);cash.freezePanes.freezeRows(10);cash.freezePanes.freezeColumns(1);

base(ext,'A1:H38');title(ext,'订单与一次奖励｜条件收益测算','F');
ext.getRange('A4').values=[['获奖概率、订单量未知时不计算期望利润。黄色格可修改；空白费用不自动当0。']];
head(ext,6,['Olas订单情景','数值','单位','口径']);
ext.getRange('A7:D14').values=[['样本单次报价上限',0.01,'USD/次','3个官方样本，不是全市场统一费率'],['平台费率',0.15,'比例','链上1500/10000'],['每次扣平台费后',null,'USD/次','未扣模型、gas和托管'],['每1000单扣平台费后',null,'USD','这是订单情景，不是实际订单量'],['月服务器情景',20,'USD/月','可修改假设，不是供应商报价'],['每单gas',null,'USD/次','未报价'],['覆盖服务器所需订单',null,'单/月','gas未填时不作完整成本计算'],['月实际成功订单',null,'单/月','未取得完整当前订单数据']];
ext.getRange('B9').formulas=[['=B7*(1-B8)']];ext.getRange('B10').formulas=[['=B9*1000']];ext.getRange('B13').formulas=[['=IF(NOT(ISNUMBER(B12)),"n.a.",IF(B9-B12<=0,"不可回收",ROUNDUP(B11/(B9-B12),0)))']];
ext.getRange('B7:B12').setNumberFormat('$0.0000');ext.getRange('B8').setNumberFormat('0.0%');ext.getRange('B11:B12').format.fill='#FFF2CD';ext.getRange('B14').format.fill='#FFF2CD';
head(ext,17,['DataCrunch排名情景','数值','单位','口径']);
ext.getRange('A18:D22').values=[['全体周奖池',1000,'USDC/周','不是个人奖励'],['示例排名百分位',0.9,'比例','可修改；排名上半数才有权重'],['超额排名权重',null,'权重','2×超额百分位后取20次方'],['全体参赛权重和',null,'权重','实际参赛者数据未知'],['情景个人周奖励',null,'USDC/周','权重和空白时保持未知']];
ext.getRange('B20').formulas=[['=IF(B19<=0.5,0,(2*(B19-0.5))^20)']];ext.getRange('B22').formulas=[['=IF(NOT(ISNUMBER(B21)),"n.a.",IF(B21<=0,"n.a.",B18*B20/B21))']];ext.getRange('B19').format.fill='#FFF2CD';ext.getRange('B21').format.fill='#FFF2CD';ext.getRange('B19').setNumberFormat('0.0%');ext.getRange('B20').setNumberFormat('0.000000');
head(ext,25,['一次奖励','条件金额USD','完整现金费用USD','验收/获奖后现金剩余','首轮预算(h)','领奖条件']);
ext.getRange('A26:F32').values=[['Filecoin低等级奖下限',1000,null,null,8,'有效、非已知、范围内、PoC、KYC；金额裁定后付款'],['ARC-AGI-3第一名',40000,null,null,12,'取得第一名并满足规则，研发时长不限于预算'],['ARC-AGI-3第二名',15000,null,null,12,'取得第二名并满足规则'],['ARC-AGI-3第三名',10000,null,null,12,'取得第三名并满足规则'],['ARC-AGI-3第四名',5000,null,null,12,'取得第四名并满足规则'],['ARC-AGI-3第五名',5000,null,null,12,'取得第五名并满足规则'],['自填已确认小型订单',null,null,null,4,'先确认金额、资格、范围、验收和付款，再做完整实现']];
for(let r=26;r<=32;r++)ext.getRange(`D${r}`).formulas=[[`=IF(NOT(AND(ISNUMBER(B${r}),ISNUMBER(C${r}))),"n.a.",B${r}-C${r})`]];
ext.getRange('B26:D32').setNumberFormat(dollar);ext.getRange('C26:C32').format.fill='#FFF2CD';ext.getRange('B32').format.fill='#FFF2CD';ext.getRange('A26:F32').format.rowHeight=48;ext.getRange('F26:F32').format.wrapText=true;
ext.getRange('H7').values=[['来源：官方Mech客户端地址＋Gnosis链上调用，证据已保存于evidence目录']];ext.getRange('H18').values=[['https://docs.crunchdao.com/competitions/competitions/datacrunch-2']];ext.getRange('H26').values=[['https://immunefi.com/bug-bounty/filecoin/information/']];ext.getRange('H27:H31').values=Array(5).fill(['https://arcprize.org/competitions/2026/arc-agi-3']);
ext.getRange('B7:B22').format.horizontalAlignment='right';ext.getRange('B26:E32').format.horizontalAlignment='right';
widths(ext,[265,130,180,430,105,500,30,940]);
wb.recalculate();
// Test missing-cost treatment, zero-cost boundary, repeat submission and rate sensitivity; restore all edits.
let initial=cash.getRange('N11').values[0][0];if(initial!=='n.a.')throw new Error('Unknown costs became zero');
cash.getRange('K11:L11').values=[[0,0]];let v=cash.getRange('N11').values[0][0];let expected=rr[0][3]*305*7-rr[0][1]*305;if(typeof v!=="number"||Math.abs(v-expected)>1e-7)throw new Error('Cash net mismatch');cash.getRange('K11:L11').values=[[null,null]];
const bit=order.findIndex(x=>x.id===34)+11;cash.getRange(`H${bit}`).values=[[152.5]];if(Math.abs(cash.getRange(`I${bit}`).values[0][0]-305)>1e-7)throw new Error('Repeat fee mismatch');cash.getRange(`H${bit}`).values=[[0]];
ext.getRange('B12').values=[[0]];let olasCheck=ext.getRange('B13').values[0][0];if(olasCheck!==2353)throw new Error('Olas break-even mismatch: '+JSON.stringify({olasCheck,rate:ext.getRange('B9').values,formula:ext.getRange('B13').formulas}));ext.getRange('B12').values=[[null]];
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'子网现金测算!A11:J13',include:'values,formulas',tableMaxRows:3,tableMaxCols:10,maxChars:2500})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:50},maxChars:1200})).ndjson);
await fs.mkdir(out,{recursive:true});
for(const [s,r,f] of [[cat,'A1:I13','catalogue'],[cash,'A1:J15','cash'],[cash,'K10:R29','cash-costs'],[ext,'A1:F32','external']]){console.log('Rendering '+f);const png=await wb.render({sheetName:s.name,range:r,scale:1,format:'png'});await fs.writeFile(`build/${f}.png`,new Uint8Array(await png.arrayBuffer()));console.log('Rendered '+f);}
const xlsx=await SpreadsheetFile.exportXlsx(wb);await xlsx.save(`${out}/技术奖励投产比较-2026-10-08.xlsx`);
console.log('Exported 37 entries, 19 finalized-chain calculations, 3 sheets; formula and sensitivity checks passed.');
