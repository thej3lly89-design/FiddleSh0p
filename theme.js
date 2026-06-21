// theme.js - مدیریت یکپارچه لایت/دارک مود برای همه صفحات

const THEME_KEY = 'fiddle-theme';

function getTheme() {
  return localStorage.getItem(THEME_KEY) || 'dark';
}

function setTheme(theme) {
  localStorage.setItem(THEME_KEY, theme);
  applyTheme(theme);
  updateToggleButton(theme);
}

function toggleTheme() {
  const current = getTheme();
  const newTheme = current === 'dark' ? 'light' : 'dark';
  setTheme(newTheme);
  window.dispatchEvent(new CustomEvent('themeChanged', { detail: { theme: newTheme } }));
  return newTheme;
}

function applyTheme(theme) {
  const body = document.body;
  if (theme === 'light') {
    body.classList.add('light-mode');
  } else {
    body.classList.remove('light-mode');
  }
  document.documentElement.setAttribute('data-theme', theme);
}

function updateToggleButton(theme) {
  const btn = document.getElementById('themeToggle');
  if (btn) {
    btn.textContent = theme === 'light' ? '☀️' : '🌙';
    btn.title = theme === 'light' ? '切换到黑暗模式' : '切换到明亮模式';
  }
}

function initTheme() {
  const theme = getTheme();
  applyTheme(theme);
  updateToggleButton(theme);
  
  window.addEventListener('storage', function(e) {
    if (e.key === THEME_KEY) {
      const newTheme = e.newValue || 'dark';
      applyTheme(newTheme);
      updateToggleButton(newTheme);
    }
  });
  
  window.addEventListener('themeChanged', function(e) {
    const newTheme = e.detail.theme;
    applyTheme(newTheme);
    updateToggleButton(newTheme);
  });
}

document.addEventListener('DOMContentLoaded', function() {
  const toggleBtn = document.getElementById('themeToggle');
  if (toggleBtn) {
    toggleBtn.addEventListener('click', function(e) {
      e.preventDefault();
      toggleTheme();
    });
  }
  initTheme();
});

console.log('🌓 سیستم تم یکپارچه بارگذاری شد!');