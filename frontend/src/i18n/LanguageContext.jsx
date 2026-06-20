import { createContext, useContext, useState, useCallback } from 'react';
import { t } from './translations';

const LanguageContext = createContext(null);

// Wrap the app in this so every component can call useLanguage() and get
// the current lang + a translate function. Defaults to Hindi since that's
// the primary audience for this product, but easy to flip.
export function LanguageProvider({ children, defaultLang = 'hi' }) {
  const [lang, setLang] = useState(defaultLang);

  const toggleLang = useCallback(() => {
    setLang((prev) => (prev === 'en' ? 'hi' : 'en'));
  }, []);

  const translate = useCallback((key) => t(lang, key), [lang]);

  return (
    <LanguageContext.Provider value={{ lang, setLang, toggleLang, t: translate }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const ctx = useContext(LanguageContext);
  if (!ctx) {
    throw new Error('useLanguage must be used inside a LanguageProvider');
  }
  return ctx;
}
