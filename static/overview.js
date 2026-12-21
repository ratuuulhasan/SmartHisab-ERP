(() => {
    const root = document.querySelector('#overview');
    const {url, day, report} = root.dataset;
    const bn = document.documentElement.lang === 'bn';
    const text = (en, bangla) => bn ? bangla : en;
    const locale = bn ? 'bn-BD' : 'en-IN';
    const amount = new Intl.NumberFormat(locale, {minimumFractionDigits:2, maximumFractionDigits:2});
    const units = new Intl.NumberFormat(locale, {maximumFractionDigits:6});
    const money = value => '৳ ' + amount.format(value);
    const date = (end,n) => new Date(Date.parse(end)-86400000*n).toISOString().slice(0,10);
    const label = d => new Date(d).toLocaleDateString(locale,{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
    const byId = id => document.getElementById(id);
    const el = (tag, value) => {
        const node=document.createElement(tag);
        if (value != null) node.textContent=value;
        return node;
    };
    const segments = root.querySelector('.segments');
    const numbers = byId('numbers');
    const warning = root.querySelector('[role=status]');
    const form = byId('summary-period');
    const trend = byId('trend');
    const canvas = byId('trendChart');
    const message = root.querySelector('.chart p');
    const operations = {
        sale:['Sale','বিক্রি'],receive:['Stock received','মাল কেনা'],payment:['Supplier payment','সরবরাহকারীকে পরিশোধ'],
        collection:['Customer payment','বাকি আদায়'],book_collect:['Customer payment','বাকি আদায়'],
        book_pay:['Supplier payment','সরবরাহকারীকে পরিশোধ'],sale_return:['Sales return','বিক্রি ফেরত'],
        purchase_return:['Purchase return','ক্রয় ফেরত'],opening:['Opening stock','শুরুর মজুত'],
        expense:['Expense','খরচ'],income:['Other income','অন্যান্য আয়'],transfer:['Transfer','স্থানান্তর'],
        journal:['Journal entry','হিসাবের এন্ট্রি'],reverse:['Reversal','সংশোধনী এন্ট্রি'],
        opening_ar:['Opening customer balance','ক্রেতার আগের বাকি'],opening_ap:['Opening supplier balance','সরবরাহকারীর আগের বাকি']
    };
    function list(id, rows, empty) {
        byId('panel-'+id).hidden = !rows;
        const target=byId('list-'+id);
        target.replaceChildren();
        if (!rows) return;
        if (!rows.length) target.append(el('li', empty));
        for (const [title, detail, value, href, status] of rows) {
            const row=el('li'), description=el('div');
            const name=el(href?'a':'strong',title);
            if (href) name.href=href;
            description.append(name,el('small',detail));
            const figure=el('b',value);
            if (status) figure.className=status;
            row.append(description,figure);
            target.append(row);
        }
    }
    function panels(data) {
        const none=text('No records for these dates.','এই সময়ে কোনো লেনদেন নেই।');
        for (const id of ['customers','suppliers']) {
            list(id,data[id]?.map(([name,value,href])=>[name,text('Open ledger','খাতা দেখুন'),money(value),href]),
                text('No positive balances.','কোনো বাকি নেই।'));
        }
        list('best',data.best?.map(([item,unit,qty],index)=>[
            item,text('Rank ','অবস্থান ')+units.format(index+1),units.format(qty)+' '+unit
        ]),text('No positive net sales in this period.','এই সময়ে ফেরত বাদে বিক্রি নেই।'));
        list('invoices',data.invoices?.map(([number,d,total,href])=>[number,label(d),money(total),href]),none);
        list('recent',data.recent.map(([pk,d,op,total])=>[
            operations[op]?text(...operations[op]):text('Posted record','খাতার এন্ট্রি'),
            label(d)+' · #'+pk,money(total)
        ]),none);
        list('stock',data.stock?.rows.map(([item,warehouse,unit,qty,limit])=>[
            item,warehouse+(limit==null?'':' · '+text('Limit ','সীমা ')+units.format(limit)+' '+unit),
            Number(qty)===0?text('Out of stock','শেষ'):text('Low · ','কম · ')+units.format(qty)+' '+unit,
            null,Number(qty)===0?'out':'low'
        ]),text('No empty or low stock among tracked items.','হিসাব রাখা পণ্যের মধ্যে কম বা শেষ মজুত নেই।'));
        byId('alert-count').textContent=data.stock?.count>10?
            text('Showing 10 of ','প্রথম ১০টি দেখানো হয়েছে। মোট ')+units.format(data.stock.count):'';
        list('expiry',data.expiry?.map(([sku,warehouse,batch,d,qty])=>[
            sku+' · '+batch,warehouse+' · '+units.format(qty),
            (d<data.today?text('Expired · ','মেয়াদ শেষ · '):'')+label(d),null,d<data.today?'out':'low'
        ]),text('No stocked batches near expiry.','মজুত থাকা কোনো ব্যাচের মেয়াদ শিগগির শেষ হচ্ছে না।'));
    }
    function cards(data) {
        for (const card of root.querySelectorAll('[data-metric]')) {
            const key=card.dataset.metric;
            card.querySelector('strong').textContent=money(data.values[key]);
            const previous=data.comparison?.[key];
            const line=card.querySelector('.comparison');
            line.replaceChildren();
            if (!previous) continue;
            line.append(text('Yesterday ','গতকাল ')+money(previous[0]));
            if (previous[1]!==null) {
                const pct=Number(previous[1]);
                const mark=el('b',(pct>0?'+':'')+units.format(pct)+'%');
                mark.className='delta';
                line.append(mark);
            }
        }
        const cash=byId('cash-on-hand');
        cash.hidden=false;
        cash.querySelector('strong').textContent=money(data.values.Cash);
    }
    let chart, range, controller;
    const legends=[text('Sales','বিক্রি'),text('Purchases','কেনাকাটা'),text('Profit','লাভ')];
    function plot() {
        if (!range) return;
        const count=Number(trend.value);
        const dates=Array.from({length:count},(_,n)=>date(range.end,count-1-n));
        byId('daily').search=new URLSearchParams({start:dates[0],end:range.end});
        const points=new Map(range.days.map(row=>[row[0],row.slice(1)]));
        const values=dates.map(d=>points.get(d)||['0','0','0']);
        const body=byId('figure-rows');
        body.replaceChildren(...dates.map((d,i)=>{
            const row=el('tr');
            row.append(el('th',label(d)),...values[i].map(v=>el('td',money(v))));
            return row;
        }));
        chart?.destroy();
        chart=null;
        const empty=!dates.some(d=>points.has(d));
        message.hidden=!empty;
        canvas.hidden=empty;
        if(empty) {
            message.textContent=text('No posted activity in this period.','এই সময়ে কোনো লেনদেন নেই।');
            return;
        }
        if(!window.Chart) {
            canvas.hidden=true;
            message.hidden=false;
            message.textContent=text('View the chart figures below.','নিচে চার্টের অঙ্ক দেখুন।');
            return;
        }
        const color=getComputedStyle(root).getPropertyValue('--muted');
        const palette=document.documentElement.dataset.theme==='dark'?
            ['#ff809d','#8cb3f8','#69debe']:['#b5173a','#557fc0','#08765c'];
        chart=new Chart(canvas,{
            type:'bar',
            data:{labels:dates.map(d=>new Date(d).toLocaleDateString(locale,{day:'numeric',month:'short',timeZone:'UTC'})),
                datasets:legends.map((name,i)=>({
                    label:name,data:values.map(v=>Number(v[i])),backgroundColor:palette[i],borderColor:palette[i],
                    type:i===2?'line':'bar',order:i===2?0:1,borderRadius:4,pointRadius:count===7?4:2,maxBarThickness:23
                }))},
            options:{responsive:true,maintainAspectRatio:false,animation:false,locale,
                interaction:{mode:'index',intersect:false},
                scales:{x:{grid:{display:false},ticks:{color,maxRotation:0}},y:{beginAtZero:true,ticks:{color},grid:{color:'#8996aa33'}}},
                plugins:{legend:{position:'bottom',labels:{color,usePointStyle:true,boxHeight:8}}}}
        });
    }
    async function render(period) {
        const end=period==='custom'?form.elements.end.value:day;
        const start=period==='custom'?form.elements.start.value:
            period==='month'?day.slice(0,8)+'01':date(day,Number(period)-1);
        form.elements.start.value=start;
        form.elements.end.value=end;
        form.elements.end.min=start;
        controller?.abort();
        controller=new AbortController();
        const {signal}=controller;
        const query=new URLSearchParams({start,end});
        segments.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.period===period)));
        byId('selected-report').href=report+'?'+query;
        numbers.hidden=warning.hidden=true;
        root.setAttribute('aria-busy','true');
        try {
            const response=await fetch(url+'?'+query,{signal,cache:'no-store',mode:'same-origin',
                redirect:'error',headers:{Accept:'application/json'}});
            if (!response.ok) throw Error();
            const data=await response.json();
            if (signal.aborted) return;
            if (data.currency!=='BDT') throw Error();
            cards(data);
            panels(data);
            byId('date-label').textContent=(start===end?label(end):label(start)+' – '+label(end))+' · BDT';
            byId('balance-date').textContent=text('Balances through ','শেষ স্থিতি ')+label(end)+
                text(' · Stock alerts use current quantities.',' · মজুতের সতর্কতা বর্তমান পরিমাণ অনুযায়ী।');
            byId('selected-dues').search=query;
            byId('selected-profit').search=query;
            range={end,days:data.days};
            numbers.hidden=false;
            plot();
        } catch {
            if (!signal.aborted) {
                range=null;
                warning.hidden=false;
            }
        } finally {
            if (!signal.aborted) root.removeAttribute('aria-busy');
        }
    }
    form.elements.start.onchange=()=>{form.elements.end.min=form.elements.start.value;};
    form.onsubmit=e=>{
        e.preventDefault();
        form.closest('details').open=false;
        render('custom');
    };
    segments.hidden=false;
    segments.onclick=e=>{
        if(e.target.dataset.period) {
            form.closest('details').open=false;
            render(e.target.dataset.period);
        }
    };
    trend.onchange=plot;
    byId('theme').addEventListener('click',plot);
    render('1');
})();
