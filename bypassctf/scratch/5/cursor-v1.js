(() => {
  if (!matchMedia('(pointer: fine)').matches) return;
  const img = new Image();
  img.onload = () => {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 36;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    for (const [name, color] of [['pointer','#fff8de'],['hover','#ffc45e']]) {
      ctx.clearRect(0,0,36,36);
      ctx.drawImage(img,2,2);
      ctx.globalCompositeOperation = 'source-in';
      ctx.fillStyle = color;
      ctx.fillRect(0,0,36,36);
      ctx.globalCompositeOperation = 'destination-over';
      for (let x=1; x<=3; x++) for (let y=1; y<=3; y++) ctx.drawImage(img,x,y);
      ctx.globalCompositeOperation = 'source-over';
      document.documentElement.style.setProperty('--bypass-'+name,'url('+canvas.toDataURL()+') 3 2');
    }
  };
  img.src = '/event-2612/firefly.png';
})();
