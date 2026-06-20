import { LeafWarningIcon, ScaleIcon } from './icons';
import { useLanguage } from '../i18n/LanguageContext';

// Two cards for the two requirements we picked: Disease ID + Weather/Market.
// Clicking a card fills in a sample question so judges can test fast
// without needing to think of something to say. Sample questions stay in
// Hinglish regardless of UI language, since that's what the voice persona
// actually expects to hear and respond to.
const sampleQuestions = {
  disease: 'Mere tamatar ke patte peele ho rahe hain, kya karu?',
  market: 'Aaj tamatar ka mandi bhav kya hai, bechu ya nahi?',
};

export default function FeatureCards({ onSampleSelect }) {
  const { t } = useLanguage();

  return (
    <div className="feature-cards">
      <button
        className="feature-card"
        onClick={() => onSampleSelect(sampleQuestions.disease)}
      >
        <LeafWarningIcon size={28} color="var(--turmeric-500)" />
        <div>
          <h3>{t('featureDiseaseTitle')}</h3>
          <p>{t('featureDiseaseDesc')}</p>
        </div>
      </button>

      <button
        className="feature-card"
        onClick={() => onSampleSelect(sampleQuestions.market)}
      >
        <ScaleIcon size={28} color="var(--neem-500)" />
        <div>
          <h3>{t('featureMarketTitle')}</h3>
          <p>{t('featureMarketDesc')}</p>
        </div>
      </button>
    </div>
  );
}
