import test from 'node:test';
import assert from 'node:assert/strict';

class Element {
  children = [];
  style = {};
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren(...nodes) { this.children = nodes; }
  insertBefore(node, ref) { this.children.splice(this.children.indexOf(ref), 0, node); }
  setAttribute() {}
  attachShadow() { return this.shadowRoot = new Element(); }
  get childElementCount() { return this.children.length; }
  *walk() { yield this; for (const child of this.children) yield* child.walk(); }
}
globalThis.HTMLElement = Element;
globalThis.document = {createElement: () => new Element()};
globalThis.window = {};
const registry = new Map();
globalThis.customElements = {get: k => registry.get(k), define: (k,v) => registry.set(k,v)};
const {encode} = await import('../swv-schedule.js');

test('week arrows update the dates and visible watering days in both directions', () => {
  const card = new (registry.get('swv-schedule'))();
  const ieee = '00:11:22:33:44:55:66:77';
  const today = new Date().toISOString().slice(0,10);
  const monday = Date.parse(today) - ((new Date(today).getUTCDay()+6)%7)*86400000;
  const nextMonday = new Date(monday+7*86400000).toISOString().slice(0,10);
  const payload = encode({slot:0, enabled:1, repeat:3, mask:127, date:nextMonday, time:'07:00', mode:0, total:10});
  card.setConfig({ieee, outlets:2});
  card.hass = {language:'en', config:{time_zone:'UTC'}, services:{swv_valve_schedule:{send:{}}},
    states:{sensor_unused:{}, ['sensor.swv_valve_schedule_'+ieee.replaceAll(':','')]:{attributes:{slots:{'1:0':{latest:'sent',sent:{payload}}}}}}};
  const elements = () => [...card.shadowRoot.walk()];
  const check = (weeks, expectedMarks) => {
    const date = days => new Date(monday+(7*weeks+days)*86400000).toISOString().slice(0,10);
    assert.ok(elements().some(e => e.textContent === date(0)+' – '+date(6).slice(5)), 'Incorrect week '+weeks);
    assert.equal(elements().filter(e => e.className === 'mark').length, expectedMarks);
  };
  const click = label => elements().find(e => e.textContent === label).onclick();
  check(0,0); click('›'); check(1,7); click('›'); check(2,7);
  click('‹'); check(1,7); click('‹'); check(0,0); click('‹'); check(-1,0);
});

test('rows start with time, sort across slots, and delete the original slot', () => {
  const card = new (registry.get('swv-schedule'))(), ieee='00:11:22:33:44:55:66:77';
  const slots={};
  for(const [slot,time,name] of [[0,'12:00','Lunch'],[4,'06:30','Morning']]){
    const payload=encode({slot,time,date:'2026-01-01',repeat:3,mask:127,mode:0,total:20,enabled:1});
    slots['1:'+slot]={name,latest:'sent',sent:{payload}};
  }
  card.setConfig({ieee,outlets:2});
  card.hass={language:'en',config:{time_zone:'UTC'},services:{swv_valve_schedule:{send:{}}},
    states:{['sensor.swv_valve_schedule_'+ieee.replaceAll(':','')]:{attributes:{slots}}}};
  const rows=[...card.shadowRoot.walk()].filter(e=>e.className==='row');
  assert.deepEqual(rows.map(e=>e.children[0].children[0].textContent),['06:30','12:00']);
  assert.deepEqual(rows[0].children[0].children.map(e=>e.textContent),['06:30','Morning · 20 min','Every day · Enabled']);
  rows[0].children[1].children.find(e=>e.textContent==='Delete').onclick();
  assert.deepEqual([...card.staged],[['1:4',null]]);
  const picker=()=>[...card.shadowRoot.walk()].find(e=>e.name==='outlet');
  assert.equal(picker().value,'1');
  picker().value='2';picker().onchange();
  assert.equal(picker().value,'2');
  assert.equal([...card.shadowRoot.walk()].filter(e=>e.className==='row').length,0);
  picker().value='1';picker().onchange();
  assert.deepEqual([...card.staged],[['1:4',null]]);
  assert.ok([...card.shadowRoot.walk()].some(e=>e.textContent?.includes('Pending removal')));

});
