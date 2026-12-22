(() => {
    const rail = document.querySelector('#rail');
    if (!rail) return;
    const drawer = document.querySelector('#drawer');
    const veil = document.querySelector('#veil');
    const close = rail.querySelector('#close-rail');
    const background = document.querySelectorAll('.bar, #main, .skip');
    const narrow = matchMedia('(max-width: 1100px)');
    function show(open) {
        document.body.classList.toggle('rail-open', open);
        drawer.setAttribute('aria-expanded', String(open));
        rail.inert = !open;
        veil.hidden = !open || !narrow.matches;
        background.forEach(el => el.inert = !veil.hidden);
        document.body.classList.toggle('drawer-active', !veil.hidden);
        close.hidden = !narrow.matches;
        if (!veil.hidden) close.focus();
    }
    show(!narrow.matches);
    narrow.addEventListener('change', () => {
        const leavingMenu = narrow.matches && rail.contains(document.activeElement);
        show(!narrow.matches);
        if (leavingMenu) drawer.focus({preventScroll:true});
    });
    drawer.hidden = false;
    drawer.onclick = () => {
        show(rail.inert);
        if (!rail.inert && !narrow.matches) rail.querySelector('a').focus();
    };
    close.onclick = veil.onclick = () => { show(false); drawer.focus(); };
    rail.addEventListener('click', e => {
        if (narrow.matches && e.target.closest('a')) show(false);
    });
    const news = document.querySelector('#announcements');
    const bell = document.querySelector('.news-link');
    if (bell && news?.showModal) {
        bell.setAttribute('aria-haspopup','dialog');
        bell.addEventListener('click', e => {
            if (e.metaKey || e.ctrlKey || e.shiftKey) return;
            e.preventDefault();
            news.showModal();
        });
    }
    const heading = document.querySelector('main h1');
    const crumb = document.querySelector('.crumb');
    if (heading && crumb) crumb.append('  /  ' + heading.textContent);
    const dialog = document.querySelector('#finder');
    const input = dialog.querySelector('input');
    const results = dialog.querySelector('nav');
    const items = [...rail.querySelectorAll('nav a')];
    function filter() {
        const term = input.value.trim().toLowerCase();
        results.replaceChildren();
        items.forEach(a => {
            if (!(a.textContent + ' ' + a.title).toLowerCase().includes(term)) return;
            const link = a.cloneNode(true);
            if (link.title) {
                const hint = document.createElement('small');
                hint.textContent = link.title;
                link.append(hint);
            }
            results.append(link);
        });
        dialog.querySelector('p').hidden = !!results.childElementCount;
        dialog.querySelector('[role="status"]').textContent = document.documentElement.lang === 'bn'
            ? 'মিলেছে ' + results.childElementCount.toLocaleString('bn-BD') + 'টি কাজ'
            : 'Matching tasks: ' + results.childElementCount;
    }
    input.oninput = filter;
    dialog.addEventListener('keydown', e => {
        if (e.isComposing || e.keyCode === 229 || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
        if (e.target === input && e.key === 'Enter') {
            if (input.value.trim()) results.querySelector('a')?.click();
            return;
        }
        if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
        const down = e.key === 'ArrowDown';
        let target;
        if (e.target === input) {
            target = down ? results.firstElementChild : results.lastElementChild;
        } else if (results.contains(e.target)) {
            target = (down ? e.target.nextElementSibling : e.target.previousElementSibling) || input;
        }
        if (target) {
            e.preventDefault();
            target.focus();
        }
    });
    results.onclick = e => { if (e.target.closest('a')) dialog.close(); };
    const find = document.querySelector('#find');
    find.hidden = false;
    find.onclick = () => { input.value = ''; filter(); dialog.showModal(); };
    document.addEventListener('keydown', e => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k' && !document.querySelector('dialog[open]')) {
            e.preventDefault();
            if (!veil.hidden) veil.click();
            find.click();
        }
        if (e.key === 'Escape' && !document.querySelector('dialog[open]')) {
            if (!veil.hidden) veil.click();
            document.querySelectorAll('details.pop[open]').forEach(p => {
                p.open = false;
                p.querySelector('summary').focus();
            });
        }
    });
    document.addEventListener('click', e => document.querySelectorAll('details.pop[open]').forEach(p => {
        if (!p.contains(e.target)) p.open = false;
    }));
    function reveal() {
        const target = document.getElementById(location.hash.slice(1));
        if (target?.matches('details')) target.open = true;
    }
    reveal();
    window.addEventListener('hashchange', reveal);
})();


(() => {
    const bn=document.documentElement.lang==='bn';
    const text=(en,local)=>bn?local:en;
    const element=(tag,value='')=>{
        const el=document.createElement(tag);
        el.textContent=value;
        return el;
    };
    for(const table of document.querySelectorAll('table[data-tools]')) {
        const rows=[...table.tBodies[0].rows];
        if (!rows.length || rows.some(r=>r.cells.length!==table.tHead.rows[0].cells.length)) continue;
        const tools=element('div');
        tools.className='tools';
        const input=element('input');
        input.type='search';
        input.placeholder=text('Find on this page','এই পাতায় খুঁজুন');
        input.setAttribute('aria-label',input.placeholder);
        const status=element('span');
        status.setAttribute('role','status');
        input.oninput=()=>{
            rows.forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(input.value.toLowerCase()));
            status.textContent=rows.filter(r=>!r.hidden).length+' / '+rows.length;
        };
        const columns=element('details');
        columns.append(element('summary',text('Columns','কলাম')));
        [...table.tHead.rows[0].cells].forEach((cell,index)=>{
            const label=element('label',cell.textContent);
            const box=element('input');
            box.type='checkbox';
            box.checked=true;
            box.onchange=()=>[cell,...rows.map(r=>r.cells[index])].forEach(c=>c.hidden=!box.checked);
            label.prepend(box);
            if(index) columns.append(label);
            if(rows.length<2) return;
            const sort=element('button',cell.textContent+' ↕');
            sort.className='plain';
            sort.type='button';
            sort.onclick=()=>{
                const direction=cell.getAttribute('aria-sort')==='ascending'?-1:1;
                table.querySelectorAll('[aria-sort]').forEach(c=>c.removeAttribute('aria-sort'));
                cell.setAttribute('aria-sort',direction===1?'ascending':'descending');
                const collator=new Intl.Collator(document.documentElement.lang,{numeric:true});
                rows.sort((a,b)=>{
                    const x=a.cells[index].textContent.trim(),y=b.cells[index].textContent.trim();
                    return direction*(x && y && isFinite(x) && isFinite(y)?Number(x)-Number(y):collator.compare(x,y));
                });
                table.tBodies[0].append(...rows);
            };
            cell.replaceChildren(sort);
        });
        tools.append(input,columns,status);
        table.parentElement.before(tools);
    }
    const tour=document.querySelector('[data-tour]');
    if (!tour) return;
    const steps=tour.dataset.tour==='home'?[
        ['#settings','Choose your shop in Settings.','সেটিংসে দোকান বেছে নিন।'],
        ['.bar','Check your branch before entering a sale.','বিক্রির আগে শাখা মিলিয়ে নিন।'],
        ['#find','Search the tasks you can use with Ctrl K.','কাজ খুঁজতে Ctrl K চাপুন।'],
        ['#tools','Open your daily tools here. Available tasks depend on your role.','এখানে আপনার অনুমতি অনুযায়ী কাজ পাবেন।'],
        ['#news','Check announcements for updates.','নতুন খবর পেতে ঘোষণা দেখুন।'],
        ['#guide','Use the guide to find your next step.','পরের ধাপ জানতে নির্দেশিকা দেখুন।']
    ]:[
        ['.pos-heading','Check the shop and branch. Open a shift with the cash you counted.','দোকান ও শাখা মিলিয়ে হাতে থাকা টাকা লিখে শিফট খুলুন।'],
        ['#scan','Press F2 to search or scan a barcode.','F2 চেপে পণ্য খুঁজুন বা বারকোড স্ক্যান করুন।'],
        ['#cart','Check the size and quantity of each item.','প্রতিটি পণ্যের সাইজ ও পরিমাণ দেখুন।'],
        ['#customer','Choose the customer for a credit sale.','বাকিতে বিক্রির জন্য ক্রেতা বেছে নিন।'],
        ['#cash','Enter only the money received. Check any balance due.','যত টাকা পেয়েছেন ততটাই লিখুন। বাকি মিলিয়ে নিন।'],
        ['#checkout','Complete the sale once. Check recent receipts before trying again.','একবার বিক্রি সম্পন্ন করুন। আবার চেষ্টা করার আগে সাম্প্রতিক রসিদ দেখুন।']
    ];
    const dialog=element('dialog');
    dialog.setAttribute('aria-labelledby','tour-title');
    const title=element('h2');
    title.id='tour-title';
    const copy=element('p'), back=element('button',text('Back','আগের ধাপ'));
    const next=element('button'), exit=element('button',text('Close','বন্ধ করুন'));
    exit.className=back.className='plain';
    dialog.append(title,copy,back,next,exit);
    tour.parentElement.append(dialog);
    let n=0;
    function show(){
        title.textContent=tour.textContent+' · '+(n+1)+' / '+steps.length;
        copy.textContent=text(...steps[n].slice(1));
        back.hidden=!n;
        next.textContent=n===steps.length-1?text('Finish','শেষ করুন'):text('Next','পরের ধাপ');
        document.querySelector(steps[n][0])?.scrollIntoView({block:'start'});
        next.focus();
    }
    tour.hidden=false;
    tour.onclick=()=>{n=0;dialog.showModal();show();};
    next.onclick=()=>++n===steps.length?dialog.close():show();
    back.onclick=()=>{n--;show();};
    exit.onclick=()=>dialog.close();
    dialog.onclose=()=>tour.scrollIntoView({block:'nearest'});
})();

// Return through the original form, including browser validation and its submitter.
const confirmation = document.querySelector('#confirm-action');
document.querySelectorAll('form[data-confirm]').forEach(form => {
    let approved = false;
    form.addEventListener('submit', event => {
        if (approved || event.defaultPrevented) return;
        if (!confirmation?.showModal) {
            if (!window.confirm(form.dataset.confirm)) event.preventDefault();
            return;
        }
        event.preventDefault();
        if (confirmation.open) return;
        const button = event.submitter || form.querySelector('button[type=submit]');
        confirmation.returnValue = '';
        confirmation.querySelector('#confirm-effect').textContent = form.dataset.confirm;
        confirmation.querySelector('.danger').textContent = button.textContent;
        confirmation.onclose = () => {
            button.focus();
            if (confirmation.returnValue !== 'confirm') return;
            approved = true;
            try { form.requestSubmit(button); }
            finally { approved = false; }
        };
        confirmation.showModal();
    });
});


(() => {
    const bn = document.documentElement.lang === 'bn';
    // Only decorate known widget types. Preserve bound values and validation.
    const fields = [
        ['.catalogue-editor #id_sku','SH-42-BLK','SH-42-BLK','Give each size or colour a unique code.','প্রতিটি সাইজ বা রং আলাদা কোডে রাখুন।'],
        ['.catalogue-editor #id_cost','850','৮৫০','The price paid for one item.','একটি পণ্য কিনতে যে দাম দিয়েছেন।'],
        ['.catalogue-editor #id_retail','1200','১২০০','The usual selling price per item.','একটি পণ্য সাধারণত যে দামে বিক্রি করেন।'],
        ['.catalogue-editor #id_minimum','1050','১০৫০','The lowest allowed selling price.','এর কম দামে বিক্রি করা যাবে না।'],
        ['.auth input[type=email],.auth #id_username','name@example.com','name@example.com'],
        ['.filters input[type=text][name=q]','Name or SKU','নাম বা পণ্যের কোড'],
        ['main #id_reason','Reason for this entry','এই হিসাব লেখার কারণ']
    ];
    fields.forEach(([selector,en,local,help,guide])=>{
        const input=document.querySelector(selector);
        if (!input || input.placeholder) return;
        input.placeholder=bn?local:en;
        if (!help) return;
        const note=document.createElement('small');
        note.id=input.id+'-note';
        note.className='helptext';
        note.textContent=bn?guide:help;
        input.after(note);
        input.setAttribute('aria-describedby',[input.getAttribute('aria-describedby'),note.id].filter(Boolean).join(' '));
    });
})();

if ('ResizeObserver' in window) {
    const bar = document.querySelector('.bar');
    if (bar) new ResizeObserver(() => {
        document.documentElement.style.setProperty('--bar-height', bar.offsetHeight + 'px');
    }).observe(bar);
}
