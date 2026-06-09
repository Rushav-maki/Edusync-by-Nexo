// Minimal UI script: theme toggle and sidebar
document.addEventListener('DOMContentLoaded', () => {
  const root = document.documentElement;
  const themeToggle = document.getElementById('themeToggle');
  const sidebar = document.getElementById('sidebar');
  const menuToggle = document.querySelector('.menu-toggle');

  if ('scrollRestoration' in history) {
    history.scrollRestoration = 'manual';
  }

  if (document.body.classList.contains('landing-page')) {
    const resetScroll = () => {
      window.scrollTo(0, 0);
      requestAnimationFrame(() => window.scrollTo(0, 0));
    };

    window.addEventListener('load', resetScroll, { once: true });
    setTimeout(resetScroll, 0);
  }

  // Initialize theme from localStorage or default "paper"
  const saved = localStorage.getItem('theme') || 'paper';
  root.setAttribute('data-theme', saved);

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const current = root.getAttribute('data-theme') || 'paper';
      const next = current === 'paper' ? 'paper-dark' : 'paper';
      root.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
    });
  }

  if (menuToggle && sidebar) {
    menuToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
  }

  // Streak update (re-use existing logic if present elsewhere)
  try {
    const streakEl = document.getElementById('streakCount');
    let streakData = JSON.parse(localStorage.getItem('streakData')) || { streak: 0, lastActive: null, activeDays: [] };
    const today = new Date();
    const lastActive = new Date(streakData.lastActive);
    const daysDiff = Math.floor((today - lastActive) / (1000 * 60 * 60 * 24));

    if (isNaN(lastActive.getTime()) || daysDiff > 1) {
      streakData.streak = 1;
      streakData.activeDays = [today.getDay()];
    } else if (daysDiff === 1) {
      streakData.streak += 1;
      streakData.activeDays.push(today.getDay());
    }

    streakData.lastActive = today;
    localStorage.setItem('streakData', JSON.stringify(streakData));
    if (streakEl) streakEl.textContent = streakData.streak;
  } catch (e) {
    // ignore
  }
});
