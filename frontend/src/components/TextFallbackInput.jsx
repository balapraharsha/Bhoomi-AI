import { ArrowRightIcon } from './icons';
import { useLanguage } from '../i18n/LanguageContext';

export default function TextFallbackInput({ value, onChange, onSubmit, disabled }) {
  const { t } = useLanguage();

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && value.trim()) {
      onSubmit();
    }
  };

  return (
    <div className="text-fallback">
      <input
        type="text"
        placeholder={t('textPlaceholder')}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={disabled}
      />
      <button onClick={onSubmit} disabled={disabled || !value.trim()} aria-label={t('sendButton')}>
        <ArrowRightIcon size={18} color="var(--soil-900)" />
      </button>
    </div>
  );
}
