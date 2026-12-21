(() => {
    const guide = document.querySelector('.report-guide');
    const panel = guide.querySelector('dialog');
    const trigger = guide.querySelector('button');
    if (panel.showModal) {
        panel.append(guide.querySelector('.guide-copy'));
        trigger.hidden = false;
        trigger.onclick = () => panel.showModal();
    }
    const advanced = document.querySelector('#advanced');
    const link = document.querySelector('a[href="#advanced"]');
    if (advanced && link) {
        link.addEventListener('click', () => {
            advanced.open = true;
            advanced.querySelector('summary').focus();
        });
        if (location.hash === '#advanced') advanced.open = true;
    }
})();
