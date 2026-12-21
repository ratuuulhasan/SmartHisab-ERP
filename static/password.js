document.querySelectorAll('main input[type=password]').forEach(input=>{
    const bn=document.documentElement.lang==='bn';
    const button=document.createElement('button');
    button.type='button';
    button.className='plain reveal';
    button.setAttribute('aria-controls',input.id);
    const display=()=>{
        button.textContent=input.type==='password'?(bn?'পাসওয়ার্ড দেখুন':'Show password'):(bn?'পাসওয়ার্ড লুকান':'Hide password');
    };
    button.onclick=()=>{input.type=input.type==='password'?'text':'password';display();};
    display();
    input.after(button);
});
