import {
  LeafHealthyIcon,
  LeafWarningIcon,
  SunIcon,
  RainCloudIcon,
  RupeeUpIcon,
  RupeeDownIcon,
  SeedIcon,
  BookIcon,
  AlertIcon,
} from './icons';
import { useLanguage } from '../i18n/LanguageContext';

const iconForCue = {
  leaf_healthy: LeafHealthyIcon,
  leaf_warning: LeafWarningIcon,
  sun: SunIcon,
  rain: RainCloudIcon,
  cloud: RainCloudIcon,
  rupee_up: RupeeUpIcon,
  rupee_down: RupeeDownIcon,
  seed: SeedIcon,
  book: BookIcon,
  none: null,
};

function confidenceColor(confidence) {
  if (confidence >= 0.75) return 'var(--neem-500)';
  if (confidence >= 0.5) return 'var(--mustard-600)';
  return 'var(--rust-500)';
}

export default function ResponseCard({ response, audioIsMock }) {
  const { t } = useLanguage();
  if (!response) return null;

  const { ai_response, transcribed_text } = response;
  const Icon = iconForCue[ai_response.visual_cue] || null;
  const confidencePercent = Math.round(ai_response.confidence * 100);

  return (
    <div className="response-card">
      <div className="response-card-you">
        <span className="you-label">{t('youSaidLabel')}</span>
        <p className="you-text">"{transcribed_text}"</p>
      </div>

      <div className="response-card-main">
        <div className="response-icon-wrap">
          {Icon && <Icon size={36} color={confidenceColor(ai_response.confidence)} />}
        </div>

        <div className="response-body">
          <p className="response-display-text">{ai_response.display_text}</p>

          <div className="confidence-bar-wrap">
            <div className="confidence-bar-track">
              <div
                className="confidence-bar-fill"
                style={{
                  width: `${confidencePercent}%`,
                  background: confidenceColor(ai_response.confidence),
                }}
              />
            </div>
            <span className="confidence-label">{confidencePercent}% {t('sureLabel')}</span>
          </div>

          {ai_response.needs_human_expert && (
            <div className="expert-warning">
              <AlertIcon size={16} color="var(--rust-500)" />
              <span>{t('expertWarning')}</span>
            </div>
          )}
        </div>
      </div>

      <div className="response-spoken-block">
        <span className="spoken-label">{t('khetMitraSaidLabel')}</span>
        <p className="spoken-text">{ai_response.spoken_response}</p>
        {audioIsMock && (
          <p className="mock-audio-note">{t('mockAudioNote')}</p>
        )}
      </div>

      {ai_response.follow_up_question && (
        <div className="follow-up-chip">{ai_response.follow_up_question}</div>
      )}
    </div>
  );
}
