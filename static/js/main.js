/**
 * FoodBridge — Main JS
 * Scroll animations, navbar behavior, counter animation
 */

// =============================================
// 1. NAVBAR — shrink on scroll
// =============================================
(function() {
    const navbar = document.getElementById('mainNavbar');
    if (!navbar) return;

    function handleScroll() {
        if (window.scrollY > 40) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    }

    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll(); // run on load
})();

// =============================================
// 2. SCROLL REVEAL — Intersection Observer
// =============================================
(function() {
    const revealElements = document.querySelectorAll('.reveal, .reveal-left, .reveal-right');
    if (!revealElements.length) return;

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.12,
        rootMargin: '0px 0px -40px 0px'
    });

    revealElements.forEach(el => observer.observe(el));
})();

// =============================================
// 3. ANIMATED COUNTERS
// =============================================
function animateCounter(el, target, duration = 1200) {
    const start = performance.now();
    const isFloat = target % 1 !== 0;

    function update(timestamp) {
        const elapsed = timestamp - start;
        const progress = Math.min(elapsed / duration, 1);
        // Ease out cubic
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = target * eased;

        el.textContent = isFloat
            ? '₹' + current.toFixed(2)
            : Math.round(current).toLocaleString();

        if (progress < 1) requestAnimationFrame(update);
    }

    requestAnimationFrame(update);
}

(function() {
    const counterEls = document.querySelectorAll('[data-counter]');
    if (!counterEls.length) return;

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                const target = parseFloat(el.getAttribute('data-counter'));
                animateCounter(el, target);
                observer.unobserve(el);
            }
        });
    }, { threshold: 0.5 });

    counterEls.forEach(el => observer.observe(el));
})();

// =============================================
// 4. DARK MODE TOGGLE
// =============================================
(function() {
    const toggle = document.getElementById('darkModeToggle');
    const body = document.body;
    if (!toggle) return;

    // Restore saved preference
    if (localStorage.getItem('darkMode') === 'enabled') {
        body.classList.add('dark-mode');
        toggle.checked = true;
    }

    toggle.addEventListener('change', function() {
        if (this.checked) {
            body.classList.add('dark-mode');
            localStorage.setItem('darkMode', 'enabled');
        } else {
            body.classList.remove('dark-mode');
            localStorage.setItem('darkMode', 'disabled');
        }
    });
})();

// =============================================
// 5. SIDEBAR — active link detection
// =============================================
(function() {
    const currentPath = window.location.pathname;
    const sidebarLinks = document.querySelectorAll('.sidebar-item');

    sidebarLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href && currentPath.startsWith(href) && href !== '/') {
            link.classList.add('active');
        } else if (href === '/' && currentPath === '/') {
            link.classList.add('active');
        }
    });
})();

// =============================================
// 6. PAGE TRANSITION — fade in
// =============================================
(function() {
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.3s ease';

    window.addEventListener('load', () => {
        document.body.style.opacity = '1';
    });

    // Fade out on navigation
    document.querySelectorAll('a[href]').forEach(link => {
        const href = link.getAttribute('href');
        if (!href || href.startsWith('#') || href.startsWith('javascript') || link.hasAttribute('data-bs-toggle')) return;
        const isExternal = href.startsWith('http') || href.startsWith('mailto');
        if (isExternal) return;

        link.addEventListener('click', (e) => {
            e.preventDefault();
            document.body.style.opacity = '0';
            setTimeout(() => { window.location.href = href; }, 250);
        });
    });
})();

// =============================================
// 7. CART — Add-to-cart button bounce feedback
// =============================================
(function() {
    document.querySelectorAll('.btn-add-cart').forEach(btn => {
        btn.addEventListener('click', function() {
            this.style.transform = 'scale(0.92)';
            this.textContent = '✓ Added!';
            setTimeout(() => {
                this.style.transform = '';
            }, 150);
        });
    });
})();

// =============================================
// 8. QUANTITY CONTROLS (Cart)
// =============================================
window.updateQuantity = function(itemId, delta) {
    const input = document.getElementById('qty-' + itemId);
    if (!input) return;
    let val = parseInt(input.value) + delta;
    if (val < 1) val = 1;
    if (val > 10) val = 10;
    input.value = val;
};

// =============================================
// 9. FLASH MESSAGE AUTO-DISMISS
// =============================================
(function() {
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const closeBtn = alert.querySelector('.btn-close');
            if (closeBtn) closeBtn.click();
        }, 5000);
    });
})();

// =============================================
// 10. AJAX — Get cities by state (for registration)
// =============================================
(function() {
    const stateSelect = document.getElementById('state');
    const citySelect  = document.getElementById('city');
    if (!stateSelect || !citySelect) return;

    stateSelect.addEventListener('change', function() {
        const state = this.value;
        if (!state) return;

        // Show loading state
        citySelect.innerHTML = '<option value="">Loading cities...</option>';
        citySelect.disabled = true;

        fetch(`/auth/get-cities/${encodeURIComponent(state)}`)
            .then(res => res.json())
            .then(data => {
                citySelect.innerHTML = '<option value="">Select City</option>';
                data.forEach(item => {
                    const opt = document.createElement('option');
                    opt.value = item.value;
                    opt.textContent = item.text;
                    citySelect.appendChild(opt);
                });
                citySelect.disabled = false;
            })
            .catch(() => {
                citySelect.innerHTML = '<option value="">Error loading cities</option>';
                citySelect.disabled = false;
            });
    });
})();