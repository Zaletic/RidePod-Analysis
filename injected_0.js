
const rv = document.querySelectorAll('.rv');
const obs = new IntersectionObserver(e => e.forEach(x => {if(x.isIntersecting) x.target.classList.add('show')}), {threshold:0.07});
rv.forEach(r => obs.observe(r));
