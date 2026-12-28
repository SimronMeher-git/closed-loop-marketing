const elements={s:{selectedIndex:1}},document={getElementById:id=>elements[id]??={}};
const script=require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
require('vm').runInNewContext(script,{document});
[526,930,1175,655].forEach((x,i)=>{
 elements.s.selectedIndex=i; elements.s.onchange();
 require('assert').equal(elements.bar.value,x);
 console.log('PASS JS scenario',i,elements.cost.textContent);
});
