const statusNode=document.querySelector('#status');
const resultPanel=document.querySelector('#replay-results');
const buttons=[...document.querySelectorAll('[data-scenario]')];
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));

function showStatus(message,type=''){
  statusNode.className=`status ${type}`.trim();
  statusNode.textContent=message;
}

function localPageError(){
  if(location.protocol==='file:'){
    showStatus('This page was opened as a file. Start the local server, then open http://127.0.0.1:8765/attacker.html in your browser.','error');
    return true;
  }
  if(location.hostname!=='127.0.0.1'&&location.hostname!=='localhost'){
    showStatus('Open the simulator from http://127.0.0.1:8765/attacker.html so it shares the local company system.','error');
    return true;
  }
  return false;
}

async function checkServer(){
  if(localPageError())return;
  try{
    const response=await fetch('/api/health',{cache:'no-store'});
    if(!response.ok)throw new Error(`HTTP ${response.status}`);
    const health=await response.json();
    showStatus(`${health.service} online · ready for synthetic scenarios.`,'success');
  }catch{
    showStatus('Local server is not reachable. Run start_demo.bat in the demo folder, then open http://127.0.0.1:8765/attacker.html.','error');
  }
}

buttons.forEach(button=>button.addEventListener('click',async()=>{
  if(localPageError())return;
  buttons.forEach(b=>b.disabled=true);
  showStatus('Sending the named synthetic scenario to the local company system…');
  resultPanel.hidden=true;
  resultPanel.replaceChildren();
  try{
    const response=await fetch('/api/simulator/action',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({scenario:button.dataset.scenario}),
      cache:'no-store'
    });
    const result=await response.json();
    if(!response.ok)throw new Error(result.error||`HTTP ${response.status}`);
    if(!Array.isArray(result.generated)||result.generated.length===0)throw new Error('The server returned no scenario events.');

    resultPanel.hidden=false;
    const heading=document.createElement('h3');
    heading.textContent='Replay trace · synthetic events';
    resultPanel.append(heading);
    const list=document.createElement('ol');
    list.className='replay-list';
    resultPanel.append(list);

    for(let i=0;i<result.generated.length;i++){
      const item=result.generated[i];
      const row=document.createElement('li');
      row.className='replay-step';
      const marker=document.createElement('span');
      marker.className='replay-step-number';
      marker.textContent=String(item.step||i+1).padStart(2,'0');
      const content=document.createElement('div');
      const title=document.createElement('b');
      title.textContent=`${item.system.replace(' (SIMULATION)','')} · ${item.event}`;
      const detail=document.createElement('small');
      detail.textContent=`${item.time} · ${item.result} · ${item.evidence}`;
      content.append(title,detail);
      row.append(marker,content);
      list.append(row);
      showStatus(`Replaying step ${i+1} of ${result.generated.length}: ${item.system.replace(' (SIMULATION)','')}…`);
      await wait(380);
    }
    showStatus(`${button.textContent.trim()} complete · ${result.generated.length} synthetic audit events written. Review the matching company tools, then SIEM or Logs.`,'success');
  }catch(error){
    const message=error instanceof TypeError||error.message==='Failed to fetch'
      ?'The local server could not be reached. Run start_demo.bat in the demo folder and open the simulator from its localhost URL.'
      :`Scenario failed: ${error.message}`;
    showStatus(message,'error');
  }finally{
    buttons.forEach(b=>b.disabled=false);
  }
}));

document.querySelector('#reset-simulation')?.addEventListener('click',async()=>{
  if(localPageError())return;
  showStatus('Resetting the local company mock…');
  try{
    const response=await fetch('/api/reset',{method:'POST',cache:'no-store'});
    const result=await response.json();
    if(!response.ok||!result.ok)throw new Error(result.error||`HTTP ${response.status}`);
    resultPanel.hidden=true;
    resultPanel.replaceChildren();
    showStatus('Company mock reset. Synthetic actions were cleared; seeded case excerpts remain.','success');
  }catch(error){
    showStatus(error instanceof TypeError||error.message==='Failed to fetch'
      ?'Could not reset because the local server is unreachable. Start it with start_demo.bat first.'
      :`Reset failed: ${error.message}`,'error');
  }
});

checkServer();
