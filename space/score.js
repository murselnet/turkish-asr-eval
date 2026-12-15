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
// Keep these rules in sync with semantic.py via tests/cases.json.
const months='ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık'.split(' ');
const units={'₺':'lira',tl:'lira',try:'lira',lira:'lira','$':'dolar',usd:'dolar',dolar:'dolar','€':'avro',eur:'avro',euro:'avro',avro:'avro'};
const unit=Object.keys(units).join('|').replace('$','\\$');
const amount='[+−-]?(?:\\d{1,3}(?:\\.\\d{3})+|\\d+)(?:,\\d+)?';
const currency=new RegExp('(?<![\\p{L}\\d])(?:('+unit+')\\s*('+amount+')(?![\\p{L}\\d])|('+amount+')\\s*('+unit+')(?![\\p{L}\\d]))','gu');
const cardinal='(?:sıfır|'+ones.slice(1).concat(tens.slice(1),['yüz','bin','milyon','milyar']).join('|')+')';
const num='(?:(?:eksi|artı|yüzde) )?'+cardinal+'(?: (?:'+cardinal+'|virgül))*';
const negative='değil(?:im|sin|iz|siniz|ler|di)?|yok(?:tur|tu)?|hayır|asla|'+
 '(?:et|git|gel|ver|al|gönder|öde|aç|kapat|sil|yap|ara|iç|iste|onayla|iptal)'+
 'm(?:a|e|ayın|eyin|ayınız|eyiniz|adı|edi|ıyor|iyor|uyor|üyor|ayacak|eyecek|az|ez)'+
 '(?:um|ım|im|üm|sun|sın|sin|sün|uz|ız|iz|üz|lar|ler|m|k)?';
const patterns={
 date:num+' (?:'+months.join('|')+')(?: (?:iki bin|bin dokuz yüz)(?: '+cardinal+')*)?',
 time:'saat '+num,
 money:num+' (?:lira|dolar|avro|kuruş)(?: '+num+' kuruş)?',
 number:num,negation:negative
};
const valuesRE=new RegExp('(?:^| )(?:'+Object.entries(patterns).map(([key,p])=>'(?<'+key+'>'+p+')').join('|')+')(?= |$)','gu');
function extract(text){
 let s=text.normalize('NFC').replaceAll('İ','i').replaceAll('I','ı').toLowerCase();
 s=s.replace(/\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b/g,(all,d,m,y)=>
  +d>=1&&+d<=31&&months[m-1]?+d+' '+months[m-1]+' '+Number(y):all);
 s=s.replace(/\b(?:saat\s+)?(\d{1,2}):(\d{2})\b/g,(all,h,m)=>
  +h<24&&+m<60?'saat '+Number(h)+' '+Number(m)+' dakika':all);
 s=s.replace(currency,(_,pre,value,amt,post)=>{
  const [whole,fraction='']=(value||amt).replaceAll('.','').split(',');
  const name=units[pre||post];
  if(name==='lira'&&fraction.length&&fraction.length<=2){
   const cents=Number(fraction.padEnd(2,'0'));
   return whole+' lira'+(cents?' '+cents+' kuruş':'');
  }
  return whole+(fraction?','+fraction:'')+' '+name;
 });
 s=s.replace(new RegExp('(?<![\\p{L}\\d])(?:'+unit+')(?![\\p{L}\\d])','gu'),v=>units[v])
    .replace(/%\s*(?=\d)/g,'yüzde ').replace(/(?<=\d)\.(?=\d{3}\b)/g,'').replace(/['’][\p{L}\d]+/gu,'');
 const out={};
 for(const match of normalizeText(s,{normalize:true,normalize_numbers:true}).matchAll(valuesRE)){
  for(const [kind,value] of Object.entries(match.groups))if(value)(out[kind]??=[]).push(value);
 }
 return out;
}
function review(ref,hyp){
 const a=extract(ref),b=extract(hyp),flags=[];
 for(const kind of new Set([...Object.keys(a),...Object.keys(b)])){
  const x=a[kind]||[],y=b[kind]||[];
  if(kind==='negation'&&x.length===y.length)continue;
  const reference=x.join(' | '),hypothesis=y.join(' | ');
  if(reference!==hypothesis)flags.push({kind,reference,hypothesis});
 }
 return flags;
}
function evaluatePair(opt){
 const reference=normalizeText(opt.reference,opt),hypothesis=normalizeText(opt.hypothesis,opt);
 const changes=[],words=s=>s?s.split(' '):[];
 const wer=distance(words(reference),words(hypothesis),changes);
 const cer=distance([...reference],[...hypothesis]);
 const count=t=>changes.filter(c=>c.type===t).length;
 return {critical_errors:review(opt.reference,opt.hypothesis),reference,hypothesis,wer,cer,hits:count('equal'),deletions:count('delete'),insertions:count('insert'),substitutions:count('substitute'),changes};
}
if(typeof module!=='undefined')module.exports=evaluatePair;
