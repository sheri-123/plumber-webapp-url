// Sidebar toggle and nav search filtering
document.addEventListener('DOMContentLoaded', ()=>{
  const toggle = document.getElementById('sidebar-toggle');
  const sidebar = document.getElementById('sidebar');
  const navSearch = document.getElementById('nav-search');
  const navList = document.getElementById('nav-list');

  // Toggle behavior: collapse on click (desktop)
  toggle.addEventListener('click', ()=>{
    sidebar.classList.toggle('collapsed');
  });

  // Mobile: open/close by toggling 'open' class
  document.addEventListener('click', (e)=>{
    if (e.target.matches('.sidebar-toggle')){
      sidebar.classList.toggle('open');
    }
  });

  // Search filter
  navSearch.addEventListener('input', (e)=>{
    const q = e.target.value.toLowerCase();
    Array.from(navList.children).forEach(li=>{
      if (li.textContent.toLowerCase().includes(q)){
        li.style.display = '';
      } else {
        li.style.display = 'none';
      }
    });
  });
});
