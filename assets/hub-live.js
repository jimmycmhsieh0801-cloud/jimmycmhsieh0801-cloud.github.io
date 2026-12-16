'use strict';
(function(){
const hub=document.querySelector('#live-calcs');
if(hub){
  const tabs=[...hub.querySelectorAll('[role=tab]')],panels=[...hub.querySelectorAll('[role=tabpanel]')];
  function activate(i){
    tabs.forEach((t,j)=>{t.setAttribute('aria-selected',i===j);t.tabIndex=i===j?0:-1;panels[j].hidden=i!==j;});
  }
  tabs.forEach((t,i)=>{
    t.onclick=()=>activate(i);
    t.onkeydown=e=>{
      if(['ArrowRight','ArrowLeft','Home','End'].includes(e.key)){
        e.preventDefault();
        let j=e.key==='Home'?0:e.key==='End'?2:(i+(e.key==='ArrowRight'?1:2))%3;
        activate(j);tabs[j].focus();
      }
    };
  });
  function update(){
    const n=id=>Number(document.getElementById('hub-'+id).value||0);
    const money=v=>'NT$ '+v.toLocaleString('zh-TW',{maximumFractionDigits:0});
    panels.forEach((p,i)=>{
      try{
        let r;
        if(i===0){
          r=HubCalcs.mortgage(n('p'),n('rate'),n('years'),n('grace'));
          p.querySelector('output').textContent=
            `無寬限期月付：${money(r.base)}\n寬限期只繳息月付：${money(r.interest)}\n寬限期滿後月付：${money(r.after)}\n每月跳升差額：+${money(r.jump)}\n總利息差額：+${money(r.extra)}`;
        }else if(i===1){
          r=HubCalcs.shopee(n('amount'),n('cost'),n('category'),n('payment'));
          p.querySelector('output').textContent=
            `6.5% 方案總費用：${money(r.percent)}｜預估淨利：${money(r.netPercent)}\n65 元方案總費用：${money(r.fixed)}｜預估淨利：${money(r.netFixed)}`;
        }else if(i===2){
          r=HubCalcs.nhi(n('income'),document.getElementById('hub-type').value);
          p.querySelector('output').textContent=
            `起扣門檻：${money(r.threshold)}\n應扣補充保費 (2.11%)：${money(r.fee)}\n實領淨額：${money(r.net)}`;
        }
      }catch(e){
        p.querySelector('output').textContent=e.message;
      }
    });
  }
  hub.addEventListener('input',update);
  hub.addEventListener('change',update);
  activate(0);
  update();
}
})();
