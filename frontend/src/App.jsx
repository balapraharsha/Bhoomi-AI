import { useState, useRef } from 'react';
import PulseWaveform from './components/PulseWaveform';
import MicButton from './components/MicButton';
import ResponseCard from './components/ResponseCard';
import FeatureCards from './components/FeatureCards';
import TextFallbackInput from './components/TextFallbackInput';
import LanguageToggle from './components/LanguageToggle';
import useAudioRecorder from './hooks/useAudioRecorder';
import { WaveformIcon } from './components/icons';
import { useLanguage } from './i18n/LanguageContext';

const API_BASE = '/api';

function App() {
  const { lang, t } = useLanguage();
  const { isRecording, error: micError, startRecording, stopRecording } = useAudioRecorder();
  const [isProcessing, setIsProcessing] = useState(false);
  const [response, setResponse] = useState(null);
  const [textInput, setTextInput] = useState('');
  const [serverError, setServerError] = useState(null);
  const audioPlayerRef = useRef(null);

  const waveState = isRecording ? 'listening' : isProcessing ? 'thinking' : response ? 'speaking' : 'idle';

  async function handleMicClick() {
    if (isRecording) {
      const blob = await stopRecording();
      if (blob) {
        await sendAudioToBackend(blob);
      }
    } else {
      await startRecording();
    }
  }

  async function sendAudioToBackend(blob) {
    setIsProcessing(true);
    setServerError(null);
    try {
      const formData = new FormData();
      formData.append('audio', blob, 'clip.webm');
      formData.append('farmer_id', 'demo_farmer');
      formData.append('region', 'Haryana');
      formData.append('crop_name', 'tomato');

      const res = await fetch(`${API_BASE}/voice-query`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) throw new Error('Server error: ' + res.status);
      const data = await res.json();
      handleResponseData(data);
    } catch (err) {
      console.error(err);
      setServerError(t('connectionError'));
    } finally {
      setIsProcessing(false);
    }
  }

  async function sendTextToBackend(text) {
    setIsProcessing(true);
    setServerError(null);
    try {
      const res = await fetch(`${API_BASE}/text-query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          farmer_id: 'demo_farmer',
          region: 'Haryana',
          crop_name: 'tomato',
          query_text: text,
        }),
      });

      if (!res.ok) throw new Error('Server error: ' + res.status);
      const data = await res.json();
      handleResponseData(data);
    } catch (err) {
      console.error(err);
      setServerError(t('connectionError'));
    } finally {
      setIsProcessing(false);
      setTextInput('');
    }
  }

  function handleResponseData(data) {
    setResponse(data);
    if (data.audio_base64 && !data.audio_is_mock) {
      const audioSrc = `data:audio/${data.audio_format};base64,${data.audio_base64}`;
      if (audioPlayerRef.current) {
        audioPlayerRef.current.src = audioSrc;
        audioPlayerRef.current.play().catch(() => {});
      }
    }
  }

  function handleSampleSelect(sampleText) {
    setTextInput(sampleText);
  }

  return (
    <div className="app-shell">
      <div className="ambient-glow" aria-hidden="true" />

      <header className="app-header">
        <div className="brand">
          <WaveformIcon size={22} color="var(--turmeric-500)" />
          <span className="brand-name">{t('brandName')}</span>
        </div>
        <div className="header-right">
          <span className="brand-tagline">{t('brandTagline')}</span>
          <LanguageToggle />
        </div>
      </header>

      <main className="app-main">
        <section className="hero" key={lang}>
          <h1 className="hero-title">
            {t('heroTitle')}
            <span className="hero-dot">.</span>
          </h1>
          <p className="hero-subtitle">{t('heroSubtitle')}</p>
        </section>

        <PulseWaveform state={waveState} />

        <MicButton
          isRecording={isRecording}
          isProcessing={isProcessing}
          onClick={handleMicClick}
        />

        {micError && <p className="error-text">{t('micPermissionError')}</p>}

        <TextFallbackInput
          value={textInput}
          onChange={setTextInput}
          onSubmit={() => textInput.trim() && sendTextToBackend(textInput)}
          disabled={isProcessing}
        />

        {!response && <FeatureCards onSampleSelect={handleSampleSelect} />}

        {serverError && <p className="error-text">{serverError}</p>}

        {response && <ResponseCard response={response} audioIsMock={response.audio_is_mock} />}

        <audio ref={audioPlayerRef} style={{ display: 'none' }} />
      </main>

      <footer className="app-footer">
        <p>{t('footerText')}</p>
      </footer>
    </div>
  );
}

export default App;
