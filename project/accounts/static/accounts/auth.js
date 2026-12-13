(() => {
  const ready = (fn) => {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', fn);
    } else {
      fn();
    }
  };

  const scorePassword = (value) => {
    let score = 0;
    if (!value) return 0;
    if (value.length >= 8) score += 1;
    if (/[A-Z]/.test(value) && /[a-z]/.test(value)) score += 1;
    if (/\d/.test(value)) score += 1;
    if (/[^A-Za-z0-9]/.test(value)) score += 1;
    return score;
  };

  const strengthLabel = (score) => {
    return ['', 'Weak', 'Fair', 'Good', 'Strong'][score] || '';
  };

  const syncField = (field, input) => {
    const filled = Boolean(input.value) || input.matches(':autofill, :-webkit-autofill');
    field.classList.toggle('has-value', filled);
  };

  ready(() => {
    const fields = Array.from(document.querySelectorAll('.field')).map((field) => {
      const input = field.querySelector('input, select, textarea');
      if (!input) return null;

      const sync = () => syncField(field, input);

      input.addEventListener('focus', () => field.classList.add('is-focused'));
      input.addEventListener('blur', () => {
        field.classList.remove('is-focused');
        sync();
      });
      input.addEventListener('input', sync);
      input.addEventListener('change', sync);
      input.addEventListener('animationstart', (event) => {
        // Chrome fires this on autofill via :-webkit-autofill animation tricks / UA styles.
        if (event.animationName === 'onAutoFillStart' || input.matches(':-webkit-autofill')) {
          field.classList.add('has-value');
        }
      });

      sync();
      return { field, input, sync };
    }).filter(Boolean);

    // Browser autofill often fills after load without firing input.
    [50, 150, 400, 800, 1600].forEach((delay) => {
      window.setTimeout(() => {
        fields.forEach(({ sync }) => sync());
      }, delay);
    });

    document.querySelectorAll('[data-password-toggle]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const targetId = btn.getAttribute('data-password-toggle');
        const input = document.getElementById(targetId);
        if (!input) return;
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        btn.textContent = show ? 'Hide' : 'Show';
        btn.setAttribute('aria-pressed', String(show));
        const field = input.closest('.field');
        if (field) syncField(field, input);
      });
    });

    const passwordInput = document.querySelector('[data-password-meter]');
    const meter = document.querySelector('.password-meter');
    const hint = document.querySelector('.password-hint');

    if (passwordInput && meter) {
      const update = () => {
        const score = scorePassword(passwordInput.value);
        meter.dataset.score = String(score);
        if (hint) {
          hint.textContent = passwordInput.value
            ? `Strength: ${strengthLabel(score)}`
            : 'Use 8+ characters with mixed case, a number and a symbol.';
        }
      };
      passwordInput.addEventListener('input', update);
      update();
    }

    document.querySelectorAll('form[data-interactive]').forEach((form) => {
      form.addEventListener('submit', () => {
        const btn = form.querySelector('button[type="submit"]');
        if (!btn) return;
        btn.classList.add('is-loading');
        const original = btn.dataset.label || btn.textContent;
        btn.dataset.label = original;
        btn.textContent = 'Working…';
      });
    });

    document.querySelectorAll('.meal-chip').forEach((chip) => {
      chip.addEventListener('click', () => {
        document.querySelectorAll('.meal-chip.is-active').forEach((el) => {
          el.classList.remove('is-active');
        });
        chip.classList.add('is-active', 'is-pop');
        window.setTimeout(() => chip.classList.remove('is-pop'), 450);
      });
    });

    document.querySelectorAll('[data-nav-fruit]').forEach((fruit) => {
      fruit.addEventListener('click', () => {
        fruit.classList.add('is-pop');
        window.setTimeout(() => fruit.classList.remove('is-pop'), 320);
      });
    });

    document.querySelectorAll('[data-jump]').forEach((chip) => {
      chip.addEventListener('click', () => {
        document.querySelectorAll('[data-jump]').forEach((el) => el.classList.remove('is-active'));
        chip.classList.add('is-active');
        const target = document.getElementById(`section-${chip.dataset.jump}`);
        if (target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    });
  });
})();
