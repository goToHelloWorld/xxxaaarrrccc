/** 主题管理 composable */
import { ref, watch } from 'vue';

const THEME_KEY = 'pj_eval_theme';

const currentTheme = ref('light');

try {
  const saved = localStorage.getItem(THEME_KEY);
  if (saved) currentTheme.value = saved;
} catch (e) { /* ignore */ }

document.documentElement.dataset.theme = currentTheme.value;

export function useTheme() {
  const isDark = ref(currentTheme.value === 'dark');

  watch(currentTheme, (val) => {
    isDark.value = val === 'dark';
    document.documentElement.dataset.theme = val;
    try { localStorage.setItem(THEME_KEY, val); } catch (e) { /* ignore */ }
  });

  function toggleTheme() {
    currentTheme.value = currentTheme.value === 'dark' ? 'light' : 'dark';
  }

  return { currentTheme, isDark, toggleTheme };
}
