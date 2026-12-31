// ============================================================
// YAZMAN — main.js
// ============================================================

// ── MOBILE MENU TOGGLE ──
const menuToggle = document.getElementById('menuToggle');
const mobileMenu = document.getElementById('mobileMenu');

if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', () => {
        mobileMenu.classList.toggle('open');
    });
}

// ── AUTO-DISMISS FLASH MESSAGES ──
document.querySelectorAll('.flash').forEach(flash => {
    setTimeout(() => {
        flash.style.opacity = '0';
        flash.style.transition = 'opacity 0.4s ease';
        setTimeout(() => flash.remove(), 400);
    }, 4000);
});

// ── CART QUANTITY — prevent zero or negative ──
document.querySelectorAll('.cart-item__actions input[type="number"]').forEach(input => {
    input.addEventListener('change', () => {
        if (parseInt(input.value) < 1) input.value = 1;
    });
});

// ── CONFIRM BEFORE DELETE ──
document.querySelectorAll('[data-confirm]').forEach(btn => {
    btn.addEventListener('click', e => {
        if (!confirm(btn.dataset.confirm)) e.preventDefault();
    });
});