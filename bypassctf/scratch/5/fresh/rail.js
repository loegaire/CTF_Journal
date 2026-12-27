(()=>{
const rail=document.getElementById('rail');if(!rail)return;
function paint(){
 const range=document.documentElement.scrollHeight-innerHeight;
 rail.style.setProperty('--fill',Math.min(100,Math.max(0,scrollY*100/Math.max(1,range)))+'%');
}
addEventListener('scroll',paint,{passive:true});
new ResizeObserver(paint).observe(document.body);
paint();
})();