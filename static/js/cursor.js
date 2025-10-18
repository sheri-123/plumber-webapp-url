// Simple cursor ring + dot effect
(function(){
  const inner = document.createElement('div');
  inner.className = 'cursor-dot inner';
  const ring = document.createElement('div');
  ring.className = 'cursor-dot ring';
  document.body.appendChild(inner);
  document.body.appendChild(ring);

  let mouseX = 0, mouseY = 0;
  window.addEventListener('mousemove', (e)=>{
    mouseX = e.clientX; mouseY = e.clientY;
    inner.style.left = mouseX + 'px';
    inner.style.top = mouseY + 'px';
    ring.style.left = mouseX + 'px';
    ring.style.top = mouseY + 'px';
  });

  // enlarge ring on interactive elements
  const interact = ['a','button','input','textarea','label'];
  document.addEventListener('mouseover', (e)=>{
    if (interact.includes(e.target.tagName.toLowerCase())){
      ring.style.transform = 'translate(-50%,-50%) scale(1.6)';
      inner.style.transform = 'translate(-50%,-50%) scale(0.6)';
    }
  });
  document.addEventListener('mouseout', (e)=>{
    ring.style.transform = 'translate(-50%,-50%) scale(1)';
    inner.style.transform = 'translate(-50%,-50%) scale(1)';
  });
})();
