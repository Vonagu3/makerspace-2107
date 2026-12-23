;(() => {
  const frame = document.getElementById('fh-frame');
  if (!frame) return;
  const block = document.getElementById('l4-lab');
  let step = 'api';
  const full = document.getElementById('fh-full');
  const updateLink = () => { full.href = frame.dataset.src + '#' + step; };
  const er=document.getElementById('l4-er');
  const display = () => {
    if(location.hash==='#lessons/4/er'){
      if(er.hidden)document.getElementById('l4-model').scrollIntoView();
      else{er.open=true;er.scrollIntoView()}
      return;
    }
    if(location.hash==='#lessons/4/lab-draft')history.replaceState(null,'','#lessons/4/lab-mermaid');
    const route = location.hash.match(/^#lessons\/4\/lab(?:-(live|mermaid|A|B|C|end))?$/);
    if (!route && !frame.hasAttribute('src')) return;
    if (route) step = route[1] || 'api';
    updateLink();
    if (!frame.hasAttribute('src')) frame.src = frame.dataset.src + '#' + step;
    else if (route) frame.contentWindow.postMessage({openFullHeat:step}, '*');
    if (route) block.scrollIntoView();
  };
  window.addEventListener('message', event => {
    if (event.source !== frame.contentWindow || !event.data) return;
    const h = event.data.fullHeatHeight;
    if (Number.isFinite(h) && h > 200 && h < 80000) frame.style.height = Math.ceil(h) + 2 + 'px';
    const dest = event.data.fullHeatStep;
    if (['api','live','mermaid','A','B','C','end'].includes(dest) && dest !== step && !block.closest('[hidden]')) {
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
  display();
})();
