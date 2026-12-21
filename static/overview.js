(() => {
    const root = document.querySelector('#overview');
    const {url,day} = root.dataset;
    const bn = document.documentElement.lang === 'bn';
    const locale = bn ? 'bn-BD' : 'en-IN';
    const money = new Intl.NumberFormat(locale,{minimumFractionDigits:2,maximumFractionDigits:2});
    const date = n => new Date(Date.parse(day)-86400000*n).toISOString().slice(0,10);
    const get = async (start,end=day,endpoint=url) => {
        const res = await fetch(endpoint+'?'+new URLSearchParams({start,end}), {
            cache:'no-store',mode:'same-origin',redirect:'error',headers:{Accept:'application/json'}
        });
        if (!res.ok) throw Error();
        const {tables,currency} = await res.json();
        if (currency !== 'BDT') throw Error();
        return {values:Object.fromEntries(tables[0].rows),days:tables[1].rows};
    };
    const segments = root.querySelector('.segments');
    const numbers = root.querySelector('#numbers');
    const warning = root.querySelector('[role=status]');
    segments.hidden = false;
    let current = 0;
    async function render(period) {
        const token = ++current;
        segments.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.period===period)));
        numbers.hidden = warning.hidden = true;
        root.setAttribute('aria-busy','true');
        try {
            const start = period==='month' ? day.slice(0,8)+'01' : date(Number(period)-1);
            const {values} = await get(start);
            if (token!==current) return;
            const cards = [...root.querySelectorAll('[data-metric]')];
            cards.forEach(card=>{
                const value = values[card.dataset.metric];
                if (!value || !Number.isFinite(Number(value))) throw Error();
                card.querySelector('strong').textContent='৳ '+money.format(value);
                card.querySelector('.comparison').textContent='';
            });
            numbers.hidden = false;
            if (period==='1') {
                const previous = await get(date(1),date(1)).catch(()=>null);
                if (token===current && previous) cards.slice(0,4).forEach(card=>{
                    card.querySelector('.comparison').textContent=(bn?'গতকাল ৳ ':'Yesterday ৳ ')+money.format(previous.values[card.dataset.metric]);
                });
            }
        } catch {
            if (token===current) warning.hidden=false;
        } finally {
            if (token===current) root.removeAttribute('aria-busy');
        }
    }
    segments.onclick=e=>{ if(e.target.dataset.period) render(e.target.dataset.period); };
    const select = root.querySelector('#trend');
    const canvas = root.querySelector('canvas');
    const message = root.querySelector('.chart p');
    let chart, request=0;
    async function plot() {
        const token=++request;
        const start = date(Number(select.value)-1);
        const link = root.querySelector('#daily');
        link.search = new URLSearchParams({start,end:day});
        chart?.destroy();
        chart=null;
        message.hidden=true;
        try {
            const {days}=await get(start);
            if(token!==request) return;
            if(!days.length) {
                canvas.hidden=true;
                message.textContent=bn?'এই সময়ে কোনো বিক্রি বা কেনাকাটা হয়নি।':'No sales or purchases in this period.';
                message.hidden=false;
                return;
            }
            const labels=Array.from({length:Number(select.value)},(_,n)=>date(Number(select.value)-1-n));
            const points=new Map(days.map(r=>[r[0],r]));
            canvas.hidden=false;
            chart=new Chart(canvas,{
                type:'bar',
                data:{labels:labels.map(d=>new Date(d).toLocaleDateString(locale,{day:'numeric',month:'short',timeZone:'UTC'})),
                    datasets:[bn?'বিক্রি':'Sales',bn?'কেনাকাটা':'Purchases'].map((label,i)=>({
                        label,data:labels.map(d=>points.get(d)?.[i+1]??0),backgroundColor:i?'#428798':'#c72c51',
                        borderRadius:5,maxBarThickness:25
                    }))},
                options:{responsive:true,maintainAspectRatio:false,animation:false,locale,
                    scales:{x:{grid:{display:false}},y:{beginAtZero:true,grid:{color:'#8996aa33'}}},
                    plugins:{legend:{position:'bottom',labels:{usePointStyle:true,boxHeight:8}}}}
            });
            paint();
        } catch {
            if(token===request) {
                message.textContent=bn?'চার্ট দেখা যাচ্ছে না। নিচে দিনের হিসাব দেখুন।':'Chart unavailable. Open daily figures below.';
                message.hidden=false;
            }
        }
    }
    function paint() {
        if (!chart) return;
        const color=getComputedStyle(root).getPropertyValue('--muted');
        chart.options.scales.x.ticks.color=chart.options.scales.y.ticks.color=color;
        chart.options.plugins.legend.labels.color=color;
        chart.update('none');
    }
    document.querySelector('#theme').addEventListener('click',paint);
    select.onchange=plot;
    async function balances() {
        try {
            const {values}=await get(day,day,root.dataset.assets);
            const cash=root.querySelector('#cash-on-hand');
            if(typeof values.Cash==='string' && Number.isFinite(Number(values.Cash))) {
                cash.querySelector('strong').textContent='৳ '+money.format(values.Cash);
                cash.hidden=false;
            }
        } catch {
            // An absent account or rejected request cannot establish a cash balance.
        }
    }
    render('1').then(()=>{plot();balances();});
})();
