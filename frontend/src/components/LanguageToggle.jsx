import { useLanguage } from '../i18n/LanguageContext';

// Small pill toggle between English / Hindi. Sits in the header.
// The sliding knob animates between the two sides on click.
export default function LanguageToggle() {
  const { lang, toggleLang } = useLanguage();

  return (
    <button
      className="lang-toggle"
      onClick={toggleLang}
      aria-label="Switch language"
    >
      <span className={`lang-toggle-knob ${lang === 'hi' ? 'knob-right' : 'knob-left'}`} />
      <span className={`lang-toggle-option ${lang === 'en' ? 'active' : ''}`}>EN</span>
      <span className={`lang-toggle-option ${lang === 'hi' ? 'active' : ''}`}>हिं</span>
    </button>
  );
}
