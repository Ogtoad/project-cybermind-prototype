const fs=require('fs'),assert=require('assert'),vm=require('vm');
let html=fs.readFileSync('AFE32-RevG-costs.html','utf8'),nodes={};
const doc={addEventListener(){},getElementById(id){return nodes[id]??=(new class{set innerHTML(s){this.mark=s;for(let m of s.matchAll(/id="(.*?)" value="(.*?)"/g))doc.getElementById(m[1]).value=m[2]}get innerHTML(){return this.mark}})}};
doc.getElementById('ship').value=350;doc.getElementById('iso').value='1';
let context=vm.createContext({document:doc});vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
console.log(nodes.results.mark.slice(-215))
assert(nodes.results.mark.includes('25,548'));nodes.iso.value='each';context.update();assert(nodes.results.mark.includes('5,315'));nodes.pcb0.value=0;context.update();assert(nodes.results.mark.includes('6,906'))
