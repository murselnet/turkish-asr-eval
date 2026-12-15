const ones=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz'];
const tens=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan'];
function group(n){
 const h=Math.floor(n/100);
 return [h>1?ones[h]:'',h?'yüz':'',tens[Math.floor(n/10)%10],ones[n%10]].filter(Boolean).join(' ');
}
function digits(s){
 if(s.length>6||s.startsWith('0'))return [...s].map(c=>ones[c]||'sıfır').join(' ');
 const k=Math.floor(+s/1000);
 return [k>1?group(k):'',k?'bin':'',group(+s%1000)].filter(Boolean).join(' ');
}
function normalizeText(s,opt){
 if(!opt.normalize)return s.trim().replace(/ +/g,' ');
 s=s.normalize('NFC').replaceAll('İ','i').replaceAll('I','ı').toLowerCase();
 if(opt.fold_circumflex)s=s.replace(/[âîû]/g,c=>({â:'a',î:'i',û:'u'})[c]);
 if(opt.normalize_numbers)s=s.replace(/(?<![\p{L}\p{N}_])([+−-]?)([0-9]+)(?:,([0-9]+))?(?![\p{L}\p{N}_])/gu,
  (_,sign,n,d)=>(sign==='+'?'artı ':sign?'eksi ':'')+digits(n)+(d?' virgül '+digits(d):''));
 s=s.replace(/['’‘\x60]/g,'');
 return s.replace(opt.normalize_numbers?/[^\p{L}\p{N}]/gu:/[^\p{L}\p{N}+−,-]/gu,' ').trim().replace(/\s+/g,' ');
}
// Levenshtein distance with optional word-level backtracking.
function distance(a,b,changes){
 const m=b.length,rows=[];
 let prev=Uint32Array.from({length:m+1},(_,i)=>i),cur=new Uint32Array(m+1);
 if(changes)rows.push(prev.slice());
 for(let i=1;i<=a.length;i++){
  cur[0]=i;
  for(let j=1;j<=m;j++)cur[j]=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+(a[i-1]!==b[j-1]));
  [cur,prev]=[prev,cur];if(changes)rows.push(prev.slice());
 }
 if(changes){
  let i=a.length,j=m;
  while(i||j){
   if(i&&j&&a[i-1]===b[j-1])changes.push({type:'equal',ref:a[--i],hyp:b[--j]});
   else if(i&&j&&rows[i][j]===rows[i-1][j-1]+1)changes.push({type:'substitute',ref:a[--i],hyp:b[--j]});
   else if(i&&rows[i][j]===rows[i-1][j]+1)changes.push({type:'delete',ref:a[--i],hyp:''});
   else changes.push({type:'insert',ref:'',hyp:b[--j]});
  }
  changes.reverse();
 }
 return prev[m]/(a.length||1);
}
function evaluatePair(opt){
 const reference=normalizeText(opt.reference,opt),hypothesis=normalizeText(opt.hypothesis,opt);
 const changes=[],words=s=>s?s.split(' '):[];
 const wer=distance(words(reference),words(hypothesis),changes);
 const cer=distance([...reference],[...hypothesis]);
 const count=t=>changes.filter(c=>c.type===t).length;
 return {reference,hypothesis,wer,cer,hits:count('equal'),deletions:count('delete'),insertions:count('insert'),substitutions:count('substitute'),changes};
}
if(typeof module!=='undefined')module.exports=evaluatePair;
