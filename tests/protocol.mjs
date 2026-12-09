import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.HTMLElement=class {}; globalThis.window={};
globalThis.customElements={get(){},define(){}};
const {encode,decode,command}=await import('../swv-schedule.js');
const p={slot:5, enabled:1,repeat:3,mask:42,date:'2000-01-02',time:'07:00',mode:0,total:10};
const now=Date.UTC(2000,0,1,0,0,1), ieee='01:02:03:04:05:06:07:08';
test('28-byte weekly fixture, decode and re-encode',()=>{
 const bytes=encode(p,now);
 assert.equal(Buffer.from(bytes).toString('hex'),'0501032a000151800000006270000a00000000010000000000000001');
 assert.deepEqual(encode(decode(bytes),now),bytes);
});
test('all three volume units and protection',()=>{for(const unit of [0,1,2]){
 const bytes=encode({...p,mode:1,unit,amount:300,limit:60});
 assert.deepEqual(bytes.slice(13,24),[0,0,0,0,0,0,unit,1,44,0,60]);
}});
test('cycle, interval and odd/even',()=>{
 for(const repeat of [0,1,2]){const b=encode({...p,repeat,days:30,mode:2,on:2,off:3});
 assert.deepEqual(b.slice(2,4),[repeat,repeat===2?30:0]);assert.deepEqual(b.slice(13,19),[0,10,0,2,0,3]);}
});
test('reject invalid fields and malformed reports',()=>{
 for(const bad of [{slot:6},{mask:0},{days:31,repeat:2},{time:'24:00'},{date:'2025-02-29'},{mode:2,on:9,off:2},{mode:1,unit:3}])assert.throws(()=>encode({...p,...bad}));
 assert.throws(()=>decode([]));assert.throws(()=>decode(Array(28).fill(256)));
});
test('endpoint routing, deletion payload and input guards',()=>{
 for(const ep of [1,2]){const req=command(ieee,ep,p,true);
 assert.deepEqual(req,{ieee,endpoint_id:ep,cluster_id:64529,cluster_type:'in',command_type:'server',command:7,params:{index:5}});
 assert.equal(command(ieee,ep,p).params.payload[0],5);}
 assert.throws(()=>command(ieee,3,p));assert.throws(()=>command('unknown',1,p));
});
test('visual editor lists renamed ZHA valves but never other devices',async()=>{
 const {valveChoices}=await import('../swv-schedule.js');
 const dev={identifiers:[['zha',ieee]],model:'SWV-ZF2',manufacturer:'SONOFF',name_by_user:'Garden'};
 assert.deepEqual(valveChoices([dev,{...dev,model:'Switch'},{...dev,identifiers:[['mqtt',ieee]]}]),[{ieee,name:'Garden',model:'SWV-ZF2'}]);
});
test('known models restrict endpoints and volume while preserving intermittent wire mode',async()=>{
 const {valveProfile,validateTarget}=await import('../swv-schedule.js');
 for(const [model,outlets,volume] of [['ZF2',2,true],['ZF2E',2,true],['ZF2U',2,true],['ZFE',1,true],['ZFU',1,true],['ZNE',1,false],['ZNU',1,false]]){
   const caps=valveProfile(' swv-'+model+' ');
   assert.deepEqual(caps,{outlets,volume});
   validateTarget(caps,outlets,null);
   assert.throws(()=>validateTarget(caps,outlets+1,null));
   if(volume)validateTarget(caps,1,{mode:1});else assert.throws(()=>validateTarget(caps,1,{mode:'1'}));
   const plan={...p,mode:2,on:2,off:3};validateTarget(caps,1,plan);assert.equal(encode(plan)[8],2);
 }
});
test('dual valve uses one device and separate endpoint/slot reports',async()=>{
 const {outletCount,reportKey}=await import('../swv-schedule.js');
 for(const m of ['SWV-ZF2','SWV-ZF2E','SWV-ZN2U'])assert.equal(outletCount(m),2);
 assert.equal(outletCount('SWV-ZFE'),1);
 const cache=new Map([[reportKey(1,0),'first'],[reportKey(2,0),'second']]);
 cache.delete(reportKey(1,0));assert.equal(cache.get(reportKey(2,0)),'second');
});
