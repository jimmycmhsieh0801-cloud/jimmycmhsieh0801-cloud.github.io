(function(root){
'use strict';
function valid(...xs){if(xs.some(x=>!Number.isFinite(x)||x<0))throw Error('請輸入大於或等於 0 的有效數字');}
function mortgage(p,rate,years,grace){
  valid(p,rate,years,grace);
  if(!years||grace>=years||!Number.isInteger(years*12)||!Number.isInteger(grace*12)){
    throw Error('總年限須大於寬限期，且月數須為整數');
  }
  let r=rate/1200,n=years*12,g=grace*12;
  let pay=k=>r?p*r/(-Math.expm1(-k*Math.log1p(r))):p/k;
  let base=pay(n),after=pay(n-g),interest=p*r;
  return {base,interest,after,jump:after-interest,extra:interest*g+after*(n-g)-base*n};
}
function shopee(amount,cost,category,payment=2.5){
  valid(amount,cost,category,payment);
  let common=amount*(category+payment)/100;
  let percent=common+amount*.065,fixed=common+65;
  return {percent,fixed,netPercent:amount-cost-percent,netFixed:amount-cost-fixed};
}
function nhi(amount,type='dividend'){
  valid(amount);
  if(!['dividend','salary'].includes(type))throw Error('無效的所得類別');
  let threshold=type==='salary'?29500:20000;
  let fee=amount>=threshold?Math.round(Math.min(amount,10000000)*.0211):0;
  return {threshold,fee,net:amount-fee};
}
const api={mortgage,shopee,nhi};
if(typeof module!=='undefined')module.exports=api;else root.HubCalcs=api;
})(globalThis);
