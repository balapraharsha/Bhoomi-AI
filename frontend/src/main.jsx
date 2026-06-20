import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';
import { LanguageProvider } from './i18n/LanguageContext';
import './styles/global.css';
import './styles/App.css';
import './styles/PulseWaveform.css';
import './styles/MicButton.css';
import './styles/ResponseCard.css';
import './styles/FeatureCards.css';
import './styles/TextFallbackInput.css';
import './styles/LanguageToggle.css';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <LanguageProvider defaultLang="hi">
      <App />
    </LanguageProvider>
  </React.StrictMode>
);
