const assert=require('node:assert/strict'),fs=require('fs');
const nodes={},storage={};
global.document={getElementById:id=>nodes[id]??={value:({day:'all',access:'any',time:'any',kind:'any'})[id]||'',add(){},addEventListener(){},scrollIntoView(){},reset(){}}};
global.Option=class{};global.localStorage={getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v};global.confirm=()=>true;global.setInterval=()=>{};
eval(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]+
`
const submit=()=>$('form').onsubmit({preventDefault(){}});
assert.equal(all().length,15);assert.equal(all().reduce((n,r)=>n+r.slots.reduce((m,s)=>m+s.days.length,0),0),36);$('more').checked=true;render();assert.equal(all().length,21);
$("more").checked=false;render();assert.equal($("count").textContent,"15 meal programs");for(let d=0;d<7;d++){ $("day").value=String(d);render(); console.log(d,$("count").textContent); } $("more").checked=true;
const total=BASE.length;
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
