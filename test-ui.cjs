global.window={addEventListener(){}};global.location={protocol:"file:"};
const assert=require('node:assert/strict'),fs=require('fs');
const nodes={},storage={};
global.document={getElementById:id=>nodes[id]??={value:({day:'all',access:'any',time:'any',kind:'any'})[id]||'',add(){},focus(){},setAttribute(){},addEventListener(){},scrollIntoView(){},reset(){}}};
global.Option=class{};global.localStorage={getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v};global.confirm=()=>true;global.setInterval=()=>{};
eval(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]+
`
assert.equal($('linkPanel').hidden,true);
$('linkTab').onclick();
assert.equal($('freePanel').hidden,true);
assert.equal(new Set(restaurants.map(r=>r[1])).size,23);
assert.equal($('rmpCards').innerHTML.split('Transit directions').length-1,23);
$('rmpZip').value='60624';$('rmpZip').onchange();
assert.match($('rmpStatus').textContent,/^3 of/);
$('rmpSearch').value='JJ';$('rmpSearch').oninput();
assert.match($('rmpStatus').textContent,/No matches/);
$('freeTab').onclick();assert.equal($('freePanel').hidden,false);
assert.equal($('rmpZip').value,'60624');
$('rmpClear').onclick();assert.match($('rmpStatus').textContent,/^23 of/);
const submit=()=>$('form').onsubmit({preventDefault(){}});
assert.equal(all().length,18);assert.equal(all().reduce((n,r)=>n+r.slots.reduce((m,s)=>m+s.days.length,0),0),39);$('more').checked=true;render();assert.equal(all().length,24);
$("more").checked=false;render();assert.equal($("count").textContent,"18 meal programs");for(let d=0;d<7;d++){ $("day").value=String(d);render(); console.log(d,$("count").textContent); } $("more").checked=true;
assert.deepEqual(BASE,JSON.parse(fs.readFileSync('meals.json','utf8')));
assert.equal(migrate([...BASE,{...BASE.find(r=>r.id==='ubc'),id:'local-old',name:'Uptown Baptist Church',address:'1011 West Wilson Avenue, Chicago, IL 60640'}]).length,24);
assert.equal(blocked({id:'new',name:'Alternative',address:'1458 South Canal Street, Chicago'}),true);
assert.equal(overlaps({start:540,end:null},0,660),true);
assert.equal(overlaps({start:840,end:null},0,660),false);
review={sources:{},leads:{example:{id:'test',address:'555 W Example St',name:'Test Kitchen',hours:'Monday',phone:'',source:'https://example.org'}}};
reviewPanel();
assert.ok($('reports').innerHTML.includes('Test Kitchen'));
$('reports').onclick({target:{closest:()=>({dataset:{dismiss:'test'}})}});
assert.ok(!$('reports').innerHTML.includes('Test Kitchen'));
$('restoreReviews').onclick();
assert.ok($('reports').innerHTML.includes('Test Kitchen'));
review=JSON.parse(fs.readFileSync('review.json','utf8'));reviewPanel();
if(leads.some(x=>verifiedLeads[x.id]?.hours)){
 const i=leads.findIndex(x=>verifiedLeads[x.id]?.hours);
 $('reports').onclick({target:{closest:()=>({dataset:{lead:String(i)}})}});
 const expectedId='lead-'+leads[i].id;submit();assert.equal(all().length,25);assert.equal(custom[0].id,expectedId);
 custom=[];clearForm();
}
$('cityFilter').value='Evanston';$('day').value='3';render();assert.equal($('count').textContent,'2 meal programs');
$('day').value='0';render();assert.equal($('count').textContent,'1 meal program');$('reset').onclick();
$('more').checked=true;const total=BASE.length;
for(const record of BASE){
 fill(record);
 assert.equal($('submitProgram').textContent,'Save changes');
 submit();
 assert.equal(all().length,total);
 const saved=custom.find(x=>x.id===record.id);
 assert.deepEqual(saved.slots,record.slots);
 assert.equal(saved.extra,record.extra);
 submit();
 assert.equal(all().length,total);
}
assert.equal(JSON.parse(storage['meal-custom-nh-v2']).length,total);
console.log(total,'records successfully edited and resubmitted without duplicates');
`);
