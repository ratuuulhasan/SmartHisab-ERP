(() => {
    const select = document.querySelector('#setup-step #id_industry');
    const cards = document.querySelectorAll('[data-industry-tip]');
    if (!select || !cards.length) return;
    function update() {
        for (const card of cards) card.hidden = card.dataset.industryTip !== select.value;
    }
    select.addEventListener('change', update);
    window.addEventListener('pageshow', update);
    update();
})();
