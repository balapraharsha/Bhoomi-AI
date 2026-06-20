import { MicIcon } from './icons';
import { useLanguage } from '../i18n/LanguageContext';

// Big circular mic button. isRecording controls the pulsing ring animation.
// onClick toggles recording start/stop, passed down from App.jsx
export default function MicButton({ isRecording, isProcessing, onClick }) {
  const { t } = useLanguage();

  let label = t('micIdle');
  if (isRecording) label = t('micListening');
  if (isProcessing) label = t('micProcessing');

  return (
    <div className="mic-button-wrap">
      <button
        className={`mic-button ${isRecording ? 'recording' : ''} ${isProcessing ? 'processing' : ''}`}
        onClick={onClick}
        disabled={isProcessing}
        aria-label={label}
      >
        {isRecording && <span className="mic-ring ring-1" />}
        {isRecording && <span className="mic-ring ring-2" />}
        {isProcessing && <span className="mic-spinner" />}
        <MicIcon size={32} color={isRecording ? 'var(--soil-900)' : 'var(--paper-100)'} />
      </button>
      <p className="mic-label" key={label}>{label}</p>
    </div>
  );
}
