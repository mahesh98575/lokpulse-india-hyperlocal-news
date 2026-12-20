"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { APP_CONFIG } from "./config";

export type Lang = "en" | "te";

const UI_STRINGS: Record<string, { en: string; te: string }> = {
  nav_feed: { en: "Feed", te: "వార్తలు" },
  nav_map: { en: "Explore India", te: "భారత్ మ్యాప్" },
  nav_briefing: { en: "5-Min Brief", te: "రోజువారీ సంక్షిప్తం" },
  nav_stories: { en: "Timelines", te: "కాలక్రమాలు" },
  nav_issues: { en: "Civic Issues", te: "స్థానిక సమస్యలు" },
  nav_search: { en: "Search", te: "శోధన" },
  nav_bookmarks: { en: "Saved", te: "సేవ్ చేసినవి" },
  nav_editorial: { en: "Editorial", te: "ఎడిటోరియల్" },
  nav_settings: { en: "Settings", te: "సెట్టింగ్‌లు" },
  nav_login: { en: "Sign in", te: "లాగిన్" },
  nav_register: { en: "Get started", te: "ప్రారంభించండి" },
  nav_logout: { en: "Sign out", te: "లాగ్ అవుట్" },
  demo_badge: { en: "Demo Sample", te: "డెమో నమూనా" },
  demo_banner: {
    en: "Phase 1 local evaluation mode: articles tagged 'Demo Sample' are clearly labeled sample records, not live publisher news.",
    te: "దశ 1 స్థానిక మూల్యాంకనం: 'డెమో నమూనా' ట్యాగ్ ఉన్నవి స్పష్టంగా గుర్తించిన నమూనా వార్తలు మాత్రమే.",
  },
  read_original: { en: "Original Source", te: "మూల కథనం" },
  open_article: { en: "Read breakdown", te: "పూర్తి వివరాలు" },
  save: { en: "Save", te: "సేవ్" },
  saved: { en: "Saved", te: "సేవ్ అయింది" },
  all_categories: { en: "All", te: "అన్నీ" },
  for_you: { en: "My District Feed", te: "నా జిల్లా వార్తలు" },
  latest: { en: "Latest", te: "తాజా వార్తలు" },
  followed_locs: { en: "Followed Places", te: "అనుసరించే ప్రాంతాలు" },
  trustlayer_title: { en: "TrustLayer Verification", te: "ట్రస్ట్‌లేయర్ ధృవీకరణ" },
  impact_title: { en: "How Does This Affect My Area?", te: "ఇది నా ప్రాంతంపై ఎలా ప్రభావం చూపుతుంది?" },
  ask_title: { en: "Ask This News", te: "ఈ వార్తపై ప్రశ్నించండి" },
  listen: { en: "Listen", te: "వినండి" },
};

interface I18nContextValue {
  lang: Lang;
  setLang: (l: Lang) => void;
  t: (key: string) => string;
  brandName: string;
}

const I18nContext = createContext<I18nContextValue>({
  lang: "en",
  setLang: () => {},
  t: (k) => k,
  brandName: APP_CONFIG.appName,
});

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<Lang>(APP_CONFIG.defaultLanguage);

  useEffect(() => {
    const saved = window.localStorage.getItem("lokpulse_lang");
    if (saved === "en" || saved === "te") {
      setLangState(saved);
    }
  }, []);

  const setLang = (l: Lang) => {
    setLangState(l);
    window.localStorage.setItem("lokpulse_lang", l);
    document.documentElement.lang = l;
  };

  const t = (key: string) => {
    const entry = UI_STRINGS[key];
    if (!entry) return key;
    return entry[lang];
  };

  const brandName = lang === "te" ? APP_CONFIG.appNameTe : APP_CONFIG.appName;

  return (
    <I18nContext.Provider value={{ lang, setLang, t, brandName }}>
      {children}
    </I18nContext.Provider>
  );
}

export function useI18n() {
  return useContext(I18nContext);
}
