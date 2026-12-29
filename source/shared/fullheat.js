;(() => {
  const frame = document.getElementById('fh-frame');
  if (!frame) return;
  const block = document.getElementById('l4-lab');
  let step = 'api', ready = false;
  const selectStep=()=>frame.contentWindow.postMessage({openFullHeat:step}, '*');
  const full = document.getElementById('fh-full');
  const updateLink = () => { full.href = frame.dataset.src + '#' + step; };
  const er=document.getElementById('l4-er');
  const secondRoute=/^#lessons\/4\/(tasks|task-[1-6]|report|lab-[A-E]|lab-end)$/;
  const display = () => {
    if(pack===null&&secondRoute.test(location.hash)){
      const inLab=location.hash.includes('/lab-');
      history.replaceState(null,'',inLab?'#lessons/4/lab-mermaid':'#lessons/4/model');
      if(!inLab){document.getElementById('l4-model').scrollIntoView();return}
    }
    if(location.hash==='#lessons/4/er'){
      if(er.hidden)document.getElementById('l4-model').scrollIntoView();
      else{er.open=true;er.scrollIntoView()}
      return;
    }
    if(location.hash==='#lessons/4/lab-draft')history.replaceState(null,'','#lessons/4/lab-mermaid');
    const route = location.hash.match(/^#lessons\/4\/lab(?:-(live|mermaid|[A-E]|end))?$/);
    if (!route && !frame.hasAttribute('src')) return;
    if (route) step = route[1] || 'api';
    updateLink();
    if (!frame.hasAttribute('src')) frame.src = frame.dataset.src + '#' + step;
    else if (route && ready) selectStep();
    if (route) block.scrollIntoView();
  };
  window.addEventListener('message', event => {
    if (event.source !== frame.contentWindow || !event.data) return;
    const h = event.data.fullHeatHeight;
    if (Number.isFinite(h) && h > 200 && h < 80000) frame.style.height = Math.ceil(h) + 2 + 'px';
    const dest = event.data.fullHeatStep;
    if (!['api','live','mermaid','A','B','C','D','E','end'].includes(dest))return;
    // Во время загрузки ученик мог выбрать другую вкладку. Первое сообщение
    // сообщает о готовности практикума и не должно сбрасывать этот выбор.
    if (!ready) {
      ready = true;
      if (dest !== step) selectStep();
      return;
    }
    if (!pack&&['A','B','C','D','E','end'].includes(dest))return;
    if (dest !== step && !block.closest('[hidden]')) {
      step = dest;
      updateLink();
      history.replaceState(null, '', '#lessons/4/lab' + (step === 'api' ? '' : '-' + step));
      block.scrollIntoView();
    }
  });
  const observer = new IntersectionObserver(entries => {
    if (entries.some(x => x.isIntersecting)) {
      if (!frame.hasAttribute('src')) frame.src = frame.dataset.src;
      observer.disconnect();
    }
  }, {rootMargin:'350px'});
  observer.observe(frame);
  window.addEventListener('hashchange', display);
  document.addEventListener('click', event => {
    const a=event.target.closest('a');
    if (a && a.hash === location.hash && a.hash.startsWith('#lessons/4/lab')) display();
  });
  const plan=document.getElementById('fh-plan'), handout=document.getElementById('fh-download');
  const startPlan=plan.getAttribute('href'), startFile=handout.getAttribute('href');
  const pg=document.getElementById('fh-pg'), worksheet=document.getElementById('fh-worksheet');
  let pack, fileURL, planURL, copyRequest;
  const checks=document.querySelectorAll('#l4-checklist [data-stage-two] input');
  for(const c of checks)c.dataset.group='lesson4-later';
  function downloads(value){
    copyRequest?.abort();
    for(const [a,field,file] of [[pg,'setup','FullHeat-04-lab-supabase.sql'],[worksheet,'worksheet','FullHeat-04-SELECT.sql']]){
      if(a.hasAttribute('href'))URL.revokeObjectURL(a.href);
      a.removeAttribute('href');
      a.removeAttribute('download');
      if(value){
        a.href=URL.createObjectURL(new Blob([value.postgres[field]],{type:'text/plain;charset=utf-8'}));
        a.download=file;
      }
    }
    if(fileURL)URL.revokeObjectURL(fileURL);
    if(planURL)URL.revokeObjectURL(planURL);
    fileURL=planURL=null;
    plan.href=startPlan;plan.download='lesson04-plan.md';plan.textContent='Задание · старт · MD';
    handout.href=startFile;handout.download='fullheat-04.html';handout.textContent='Скачать практикум · старт';
    if(!value)return;
    planURL=URL.createObjectURL(new Blob([value.plan],{type:'text/markdown;charset=utf-8'}));
    plan.href=planURL;plan.textContent='Задание · полностью · MD';
    if(location.protocol==='file:')return;
    const controller=copyRequest=new AbortController();
    fetch(frame.dataset.src,{signal:controller.signal}).then(response=>{
      if(!response.ok)throw Error('HTML');
      return response.text()
    }).then(text=>{
      if(controller.signal.aborted||pack!==value)return;
      const marker='<script id="heat-offline" type="application/json">';
      if(!text.includes(marker+'</script>'))return;
      const body=text.replace(marker,()=>marker+JSON.stringify(value).replaceAll('<','\\u003c'));
      fileURL=URL.createObjectURL(new Blob([body],{type:'text/html;charset=utf-8'}));
      handout.href=fileURL;handout.textContent='Скачать практикум · полностью';
    }).catch(()=>{}); // Стартовый файл остаётся доступен, пока полная копия не загружена.
  }
  window.watchHeatReference(value=>{
    pack=value;
    downloads(pack);
    for(const c of checks){
      c.dataset.group=pack?'lesson4':'lesson4-later';
    }
    const route=location.hash.match(secondRoute);
    if(route&&!pack)display();
    else if(route&&!route[1].startsWith('lab-')){
      document.getElementById('l4-'+route[1])?.scrollIntoView();
    }
  });
  display();
})();
