// All user-facing UI strings live here, keyed by a short id.
// Voice/AI persona replies (Khet Mitra's actual Hinglish responses) are NOT
// translated here - those come from the backend and stay Hinglish by design
// (see backend/app/prompts/farming_prompts.py). This file only covers the
// surrounding app UI: buttons, labels, headings.

export const translations = {
  en: {
    brandName: 'BhoomiAI',
    brandTagline: 'Khet Mitra — your field companion',
    heroTitle: "Speak, I'm listening",
    heroSubtitle:
      "Crop disease, mandi prices, weather — just ask out loud. No forms, no typing, just talk like you would to a neighbouring farmer.",
    micIdle: 'Tap to speak',
    micListening: 'Listening... tap to stop',
    micProcessing: 'Khet Mitra is thinking...',
    micPermissionError: 'Mic permission denied. You can type your question instead.',
    textPlaceholder: 'Or type your question here...',
    sendButton: 'Send',
    featureDiseaseTitle: 'Khet Doctor',
    featureDiseaseDesc: 'Disease ID and organic remedy',
    featureMarketTitle: 'Mandi Pulse',
    featureMarketDesc: 'Weather and market price together',
    youSaidLabel: 'You said',
    khetMitraSaidLabel: 'Khet Mitra said',
    sureLabel: 'sure',
    expertWarning: 'Better to confirm with a local agriculture expert',
    mockAudioNote: 'Voice playback needs AWS credentials connected (Polly). Showing text only right now.',
    connectionError: 'Connection failed. Is the backend running on port 8000?',
    footerText: 'Built for Connecting Dreams Foundation — Round 2 Technical Assignment',
    languageToggleLabel: 'Language',
  },
  hi: {
    brandName: 'BhoomiAI',
    brandTagline: 'खेत मित्र — आपका खेत का साथी',
    heroTitle: 'बोलो, मैं सुन रहा हूँ',
    heroSubtitle:
      'फसल की बीमारी, मंडी का भाव, मौसम — सब कुछ बोल कर पूछो। कोई फॉर्म नहीं, कोई टाइपिंग नहीं, सिर्फ बात करो जैसे अपने पड़ोस के किसान से करते हो।',
    micIdle: 'बोलने के लिए टैप करें',
    micListening: 'सुन रहा हूँ... रोकने के लिए टैप करें',
    micProcessing: 'खेत मित्र सोच रहा है...',
    micPermissionError: 'माइक की अनुमति नहीं मिली। आप अपना सवाल टाइप कर सकते हैं।',
    textPlaceholder: 'या यहाँ अपना सवाल टाइप करें...',
    sendButton: 'भेजें',
    featureDiseaseTitle: 'खेत डॉक्टर',
    featureDiseaseDesc: 'बीमारी पहचान और जैविक उपाय',
    featureMarketTitle: 'मंडी पल्स',
    featureMarketDesc: 'मौसम और मंडी भाव एक साथ',
    youSaidLabel: 'तुमने कहा',
    khetMitraSaidLabel: 'खेत मित्र बोला',
    sureLabel: 'भरोसा',
    expertWarning: 'कृषि विशेषज्ञ से कन्फर्म करना बेहतर है',
    mockAudioNote: 'आवाज़ सुनने के लिए AWS जोड़ना होगा (Polly). अभी सिर्फ टेक्स्ट दिख रहा है।',
    connectionError: 'कनेक्शन फेल हो गया। क्या बैकएंड पोर्ट 8000 पर चल रहा है?',
    footerText: 'Connecting Dreams Foundation के लिए — राउंड 2 टेक्निकल असाइनमेंट',
    languageToggleLabel: 'भाषा',
  },
};

export function t(lang, key) {
  return translations[lang]?.[key] ?? translations.en[key] ?? key;
}
