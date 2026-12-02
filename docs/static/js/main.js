/**
 * CYAN DEMI-FINE JEWELRY
 * Core Application JavaScript
 */

document.addEventListener('DOMContentLoaded', () => {
  initNavbarScroll();
  initMobileMenu();
  initSearchModal();
  initAjaxCart();
  initScrollAnimations();
  initHeroParallax();
});

/**
 * Get Django CSRF token from cookies
 */
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

/**
 * Sticky transparent-to-solid navigation header on scroll
 */
function initNavbarScroll() {
  const header = document.querySelector('.site-header');
  if (!header) return;

  const handleScroll = () => {
    if (window.scrollY > 40) {
      header.classList.add('scrolled');
    } else {
      header.classList.remove('scrolled');
    }
  };

  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll();
}

/**
 * Mobile Navigation Drawer Toggle
 */
function initMobileMenu() {
  const mobileToggle = document.querySelector('.mobile-menu-btn');
  const mobileDrawer = document.querySelector('.mobile-nav-drawer');
  const mobileClose = document.querySelector('.mobile-drawer-close');

  if (!mobileToggle || !mobileDrawer) return;

  const openDrawer = () => {
    mobileDrawer.classList.add('open');
    document.body.style.overflow = 'hidden';
  };

  const closeDrawer = () => {
    mobileDrawer.classList.remove('open');
    document.body.style.overflow = '';
  };

  mobileToggle.addEventListener('click', openDrawer);
  if (mobileClose) mobileClose.addEventListener('click', closeDrawer);

  document.querySelectorAll('.mobile-nav-link').forEach(link => {
    link.addEventListener('click', closeDrawer);
  });
}

/**
 * Global Search Modal Overlay
 */
function initSearchModal() {
  const searchTriggers = document.querySelectorAll('.js-search-trigger');
  const searchModal = document.querySelector('.search-modal-overlay');
  const searchClose = document.querySelector('.search-modal-close');
  const searchInput = document.querySelector('.search-modal-input');

  if (!searchModal) return;

  searchTriggers.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      searchModal.classList.add('active');
      setTimeout(() => searchInput && searchInput.focus(), 150);
    });
  });

  if (searchClose) {
    searchClose.addEventListener('click', () => {
      searchModal.classList.remove('active');
    });
  }

  searchModal.addEventListener('click', (e) => {
    if (e.target === searchModal) {
      searchModal.classList.remove('active');
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && searchModal.classList.contains('active')) {
      searchModal.classList.remove('active');
    }
  });
}

/**
 * Show a sleek toast notification
 */
function showToast(message, isError = false) {
  let toast = document.querySelector('.toast-notification');
  if (!toast) {
    toast = document.createElement('div');
    toast.className = 'toast-notification';
    toast.innerHTML = `<span class="toast-dot"></span><span class="toast-text"></span>`;
    document.body.appendChild(toast);
  }

  const textSpan = toast.querySelector('.toast-text');
  if (textSpan) textSpan.textContent = message;

  if (isError) {
    toast.style.borderColor = '#c53030';
  } else {
    toast.style.borderColor = 'var(--teal-accent)';
  }

  toast.classList.add('active');

  setTimeout(() => {
    toast.classList.remove('active');
  }, 3800);
}

/**
 * AJAX Add to Cart & Cart Quantity Updates
 */
function initAjaxCart() {
  const csrftoken = getCookie('csrftoken');

  // Handle Quick Add and PDP Add-to-cart buttons
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.js-add-to-cart');
    if (!btn) return;

    e.preventDefault();
    const productId = btn.dataset.productId;
    let quantity = 1;

    // Check if on product detail page with custom quantity input
    const qtyInput = document.querySelector('#pdp-quantity');
    if (qtyInput) {
      quantity = parseInt(qtyInput.value) || 1;
    }

    const originalText = btn.innerHTML;
    btn.innerHTML = `<span class="italic">Adding...</span>`;
    btn.disabled = true;

    fetch(`/cart/add/${productId}/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrftoken,
        'X-Requested-With': 'XMLHttpRequest'
      },
      body: JSON.stringify({ quantity: quantity })
    })
      .then(res => res.json())
      .then(data => {
        btn.innerHTML = originalText;
        btn.disabled = false;

        if (data.success) {
          // Update cart badge counts
          document.querySelectorAll('.cart-count-badge').forEach(badge => {
            badge.textContent = data.cart_count;
            badge.style.display = data.cart_count > 0 ? 'flex' : 'none';
          });

          showToast(data.message || `‘${data.item_name}’ added to collection.`);
        } else {
          showToast(data.error || 'Failed to add item.', true);
        }
      })
      .catch(err => {
        btn.innerHTML = originalText;
        btn.disabled = false;
        showToast('Network error while adding to cart.', true);
      });
  });

  // Handle Cart Page Quantity Buttons (+ / -)
  document.querySelectorAll('.js-cart-qty-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const itemId = btn.dataset.itemId;
      const action = btn.dataset.action;
      const input = document.querySelector(`.js-qty-input[data-item-id="${itemId}"]`);
      if (!input) return;

      let currentQty = parseInt(input.value) || 1;
      let newQty = action === 'increment' ? currentQty + 1 : currentQty - 1;

      updateCartItemQuantity(itemId, newQty, csrftoken);
    });
  });

  // Handle Cart Page Remove Item
  document.querySelectorAll('.js-cart-remove-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const itemId = btn.dataset.itemId;
      removeCartItem(itemId, csrftoken);
    });
  });
}

function updateCartItemQuantity(itemId, newQty, csrftoken) {
  fetch(`/cart/update/${itemId}/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': csrftoken,
      'X-Requested-With': 'XMLHttpRequest'
    },
    body: JSON.stringify({ quantity: newQty })
  })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        if (data.is_deleted) {
          const row = document.querySelector(`.cart-item-row[data-item-id="${itemId}"]`);
          if (row) row.remove();
        } else {
          const input = document.querySelector(`.js-qty-input[data-item-id="${itemId}"]`);
          const lineTotal = document.querySelector(`.js-line-total[data-item-id="${itemId}"]`);
          if (input) input.value = newQty;
          if (lineTotal) lineTotal.textContent = `$${data.item_total}`;
        }

        // Update overall cart count and subtotal
        document.querySelectorAll('.cart-count-badge').forEach(b => {
          b.textContent = data.cart_count;
        });

        const subtotalElem = document.querySelector('.js-cart-subtotal');
        const grandTotalElem = document.querySelector('.js-cart-grand-total');
        if (subtotalElem) subtotalElem.textContent = `$${data.cart_total}`;
        if (grandTotalElem) {
          const totalVal = parseFloat(data.cart_total);
          const shipping = totalVal >= 150 || totalVal === 0 ? 0 : 15;
          grandTotalElem.textContent = `$${(totalVal + shipping).toFixed(2)}`;
        }

        if (data.cart_count === 0) {
          location.reload();
        }
      }
    })
    .catch(() => showToast('Could not update quantity.', true));
}

function removeCartItem(itemId, csrftoken) {
  fetch(`/cart/remove/${itemId}/`, {
    method: 'POST',
    headers: {
      'X-CSRFToken': csrftoken,
      'X-Requested-With': 'XMLHttpRequest'
    }
  })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        const row = document.querySelector(`.cart-item-row[data-item-id="${itemId}"]`);
        if (row) row.remove();

        document.querySelectorAll('.cart-count-badge').forEach(b => {
          b.textContent = data.cart_count;
        });

        const subtotalElem = document.querySelector('.js-cart-subtotal');
        if (subtotalElem) subtotalElem.textContent = `$${data.cart_total}`;

        showToast(data.message);
        if (data.cart_count === 0) {
          location.reload();
        }
      }
    })
    .catch(() => showToast('Could not remove item.', true));
}

/**
 * Editorial Scroll Reveal Animations via IntersectionObserver
 */
function initScrollAnimations() {
  const elements = document.querySelectorAll('.editorial-card, .product-card, .journal-card, .section-header');

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
  });

  elements.forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(24px)';
    el.style.transition = 'opacity 0.7s cubic-bezier(0.16, 1, 0.3, 1), transform 0.7s cubic-bezier(0.16, 1, 0.3, 1)';
    observer.observe(el);
  });
}

/**
 * Subtle Parallax on Hero elements
 */
function initHeroParallax() {
  const heroCenterpiece = document.querySelector('.hero-visual-centerpiece');
  const heroVertical = document.querySelector('.hero-vertical-meta');

  if (!heroCenterpiece && !heroVertical) return;

  window.addEventListener('scroll', () => {
    const scrollY = window.scrollY;
    if (scrollY > window.innerHeight) return;

    if (heroCenterpiece) {
      heroCenterpiece.style.transform = `translateY(calc(-50% + ${scrollY * 0.18}px))`;
    }
    if (heroVertical) {
      heroVertical.style.transform = `translateY(calc(-50% + ${scrollY * 0.08}px))`;
    }
  }, { passive: true });
}


/* GitHub Pages static fallback for Add-to-Cart preview */
(function () {
  const isStaticHost = window.location.hostname.endsWith('github.io') || window.location.protocol === 'file:';
  if (!isStaticHost) return;

  function getStaticCount() {
    return parseInt(localStorage.getItem('cyan_static_cart_count') || '0', 10) || 0;
  }

  function updateBadges(count) {
    document.querySelectorAll('.cart-count-badge').forEach((badge) => {
      badge.textContent = String(count);
      badge.style.display = count > 0 ? 'flex' : 'none';
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    updateBadges(getStaticCount());
  });

  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.js-add-to-cart');
    if (!btn) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    const qtyInput = document.querySelector('#pdp-quantity');
    const qty = qtyInput ? (parseInt(qtyInput.value, 10) || 1) : 1;
    const next = getStaticCount() + qty;
    localStorage.setItem('cyan_static_cart_count', String(next));
    updateBadges(next);
    if (typeof showToast === 'function') {
      showToast('Piece added to your collection.');
    }
  }, true);
})();
