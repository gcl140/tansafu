document.addEventListener('click', function(e) {
    if (e.target.matches('.remove-choice')) {
        e.target.closest('.choice-form').remove();
    }
});