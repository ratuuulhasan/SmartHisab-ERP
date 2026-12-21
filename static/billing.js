(() => {
    const select = document.querySelector('#checkout-plan select[name=price]');
    if (!select) return;
    const choices = document.querySelectorAll('#renewal button[data-plan]');
    const update = () => {
        for (const button of choices) {
            const selected = button.dataset.plan === select.value;
            button.setAttribute('aria-pressed', String(selected));
            button.closest('article').classList.toggle('selected-plan', selected);
        }
    };
    for (const button of choices) {
        if (!Array.from(select.options).some(option => option.value === button.dataset.plan)) continue;
        button.hidden = false;
        button.addEventListener('click', () => {
            select.value = button.dataset.plan;
            update();
            select.focus({preventScroll: true});
            select.scrollIntoView({block: 'center'});
        });
    }
    select.addEventListener('change', update);
    window.addEventListener('pageshow', update);
    update();
})();
