// Rule asserts. The rules live once, in the template, between //LOGIC and //END.
const A=require('assert'),fs=require('fs');
const src=fs.readFileSync(__dirname+'/configurator.tpl.html','utf8').split('//LOGIC')[1].split('//END')[0];
const {apply,PICK,CLASH,REQ,longDate,parseLong,calCells,offer,ago,sched,past}=new Function(src+';return {apply,PICK,CLASH,REQ,longDate,parseLong,calCells,offer,ago,sched,past}')();
let s={XC2010:1},o;
o=apply(s,'XD3300');A.deepEqual(o.needs,['XD3001']);A(!s.XD3300&&!s.XD3001); // never auto-adds a requirement
apply(s,'XD3001');apply(s,'XD3300');A(s.XD3300&&s.XD3001);              // add both, one after the other
apply(s,'XD3001');A(!s.XD3300&&!s.XD3001);                              // removing generator cascades
o=apply(s,'XD2001');A(!s.XD2001&&o.needs.length===2);                   // any-of rule
apply(s,'XD1002');apply(s,'XD2001');A(s.XD2001);apply(s,'XD1012');A(s.XD2001&&!s.XD1002&&s.XD1012); // swap keeps inverter
apply(s,'XW2000');apply(s,'XW2010');A(!s.XW2000&&s.XW2010);             // stated exclusion
apply(s,'XM9000');apply(s,'XM9010');A(!s.XM9010);apply(s,'XM1002');A(!s.XM9000);apply(s,'XM9010');A(s.XM9010); // D3 drops D1/D2 galley paint
apply(s,'XW5000');apply(s,'XM3001');A(!s.XW5000);                       // F2 drops light package
apply(s,'XC2010');A(!s.XC2010);                                         // D6-480 is a normal option
const D=require('./fjord_data.json'),codes=new Set(D.flatMap(x=>x.items.map(i=>i.code)));
[...PICK.flat(),...CLASH.flat(),...Object.keys(REQ),...Object.values(REQ).flat()].forEach(c=>A(codes.has(c),c));
A.deepEqual(calCells(2027,5).slice(0,3),[0,0,1]);A.equal(calCells(2027,5).length,32);A.equal(calCells(2028,1).pop(),29); // 1 June 2027 is a Tuesday; leap February
A.deepEqual(parseLong(longDate(2027,5,14)),[2027,5,14]);A.equal(longDate(2027,5,14),'June 14, 2027');A.equal(parseLong('June 2027'),null);A.equal(parseLong('Juno 1, 2027'),null);
o=offer([['a',1000],['b',500]],{a:10},5);A.deepEqual([o.list,o.lineOff,o.sub,o.off,o.total],[1500,100,1400,70,1330]); // line discount first, then the total discount
o=offer([['a',1000],['b',500]],{},'');A.equal(o.total,o.list);A.equal(offer([['a',1000]],{a:150},'x').total,0);A.equal(offer([['a',999]],{a:-5},200).total,0); // clamps to 0..100
A.equal(offer([['a',333]],{a:33.3},0).rows[0].net,222);
A.equal(ago(0,1e9),'');A.equal(ago(1e9,1e9+3e4),'Just now');A.equal(ago(1e9,1e9+6e4),'1 minute ago');A.equal(ago(1e9,1e9+59*6e4),'59 minutes ago');A.equal(ago(1e9,1e9+36e5*5),'5 hours ago');A(/\d{4}$/.test(ago(1e9,1e9+864e5*3)));
o=sched([{kind:'pct',v:50},{kind:'pct',v:50}],3);A.deepEqual([o.rows.map(r=>r.amount),o.sum,o.rest],[[2,1],3,0]); // the last percent line takes the rounding
o=sched([{label:'Deposit',kind:'pct',v:10},{kind:'amt',v:'€5,000'}],100000);A.deepEqual([o.rows.map(r=>r.amount),o.rest],[[10000,5000],85000]);A.equal(o.rows[0].label,'Deposit');
A.equal(sched(Array(7).fill({kind:'pct',v:10}),1000).rows.length,6);A.equal(sched([],500).rest,500);A.equal(sched(undefined,500).rest,500);A.equal(sched([{kind:'amt',v:900}],500).rest,-400);
A(past('2026-11-11','2026-11-12'));A(!past('2026-11-12','2026-11-12'));A(!past('','2026-11-12'));A(!past(undefined,'2026-11-12')); // open on the date itself
console.log('logic ok');
