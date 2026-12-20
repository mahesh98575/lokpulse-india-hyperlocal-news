"use client";

import Link from "next/link";
import { ArrowRight, MapPin, ShieldCheck, Globe, Clock, BookOpen, Radio } from "lucide-react";
import { useI18n } from "@/lib/i18n";
import { useAuth } from "@/lib/auth-context";

export default function LandingPage() {
  const { lang, brandName } = useI18n();
  const { user } = useAuth();

  const pillars = [
    {
      icon: MapPin,
      title: lang === "te" ? "జిల్లాల వారీగా ఖచ్చితమైన వార్తలు" : "Canonical LGD Geography",
      desc:
        lang === "te"
          ? "భారత ప్రభుత్వ LGD కోడ్‌ల ఆధారంగా రాష్ట్రం, జిల్లా, మండలం వారీగా వార్తలు. IP నుండి ఊహించరు — మీరే ఎంపిక చేసుకోండి."
          : "Explore India → State → District → Mandal using India's official Local Government Directory identifiers. No IP-based guessing.",
    },
    {
      icon: ShieldCheck,
      title: lang === "te" ? "ట్రస్ట్‌లేయర్ ధృవీకరణ" : "TrustLayer Verification",
      desc:
        lang === "te"
          ? "అస్పష్టమైన AI స్కోర్లు లేవు. ప్రతి కథనం వాదనలు, ఆధారాలు మరియు మూలాల లింకులను స్పష్టంగా చూపుతుంది."
          : "No opaque AI truth scores. Inspect factual claims, supporting sources, official confirmations, and unresolved questions.",
    },
    {
      icon: Globe,
      title: lang === "te" ? "తెలుగు & ఇంగ్లీష్ అనుభవం" : "Bilingual English & Telugu",
      desc:
        lang === "te"
          ? "ఒకే వార్తను తెలుగు లేదా ఇంగ్లీష్‌లో చదవండి. ప్రతి భాష అనువాదాన్ని ప్రత్యేక రికార్డుగా భద్రపరుస్తాము."
          : "Read and switch between English and Telugu seamlessly. Translations are stored as separate versioned records.",
    },
    {
      icon: Clock,
      title: lang === "te" ? "ఒక కథ, ఒక కాలక్రమం" : "One Story, One Timeline",
      desc:
        lang === "te"
          ? "ఒకే సంఘటనపై వివిధ మూలాల వార్తలను కలిపి క్రమబద్ధమైన కాలక్రమంలో చూపిస్తాము."
          : "Group coverage from multiple publishers into a chronological timeline distinguishing new developments from repeats.",
    },
    {
      icon: BookOpen,
      title: lang === "te" ? "స్థానిక ప్రభావం & ప్రశ్నలు" : "Local Impact & Ask This News",
      desc:
        lang === "te"
          ? "ఒక నిర్ణయం మీ ప్రాంతంపై ఎలా ప్రభావం చూపుతుందో స్పష్టంగా తెలుసుకోండి."
          : "Separate confirmed local impact from unknowns, and ask grounded questions strictly backed by stored sources.",
    },
    {
      icon: Radio,
      title: lang === "te" ? "కాపీరైట్ సురక్షిత సమాచారం" : "Copyright-Safe Aggregation",
      desc:
        lang === "te"
          ? "పూర్తి కాపీరైట్ కథనాలను కాపీ చేయము. సంక్షిప్త సారాంశం మరియు మూల కథనం లింక్ మాత్రమే ఇస్తాము."
          : "Concise original summaries with publisher attribution and direct outbound links—never mirroring copyrighted full text.",
    },
  ];

  return (
    <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-12 lg:py-20">
      {/* Hero Section */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center pb-16 border-b border-[#e5e2dc]">
        <div className="lg:col-span-7">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[#b45309]">
            {lang === "te" ? "ప్రారంభ ప్రాంతాలు: చిత్తూరు • తిరుపతి • అన్నమయ్య" : "Initial Launch • Andhra Pradesh: Chittoor, Tirupati & Annamayya"}
          </p>
          <h1 className="mt-4 editorial-headline text-4xl sm:text-5xl lg:text-6xl font-semibold leading-[1.1] text-[#111827]">
            {lang === "te"
              ? "మీ జిల్లా, మండలం వార్తలను స్పష్టతతో మరియు నమ్మకంతో తెలుసుకోండి."
              : "Hyperlocal news and public intelligence, built for India."}
          </h1>
          <p className="mt-6 text-lg text-[#4b5563] leading-relaxed max-w-2xl">
            {lang === "te"
              ? `${brandName} మీ జిల్లా, పట్టణం, మండలంలో జరుగుతున్న అధికారిక ప్రకటనలు, అభివృద్ధి పనులు, విద్య, వ్యవసాయం మరియు ముఖ్య వార్తలను ధృవీకరించిన మూలాలతో అందిస్తుంది.`
              : `${brandName} brings together district administration notices, agriculture advisories, education updates, and local news with transparent claim-level verification—in English and Telugu.`}
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Link
              href={user ? "/feed" : "/register"}
              id="hero-cta-primary"
              className="inline-flex items-center gap-2 rounded-md bg-[#1e3a5f] px-6 py-3 text-sm font-semibold text-white shadow-sm hover:bg-[#152b47] transition-colors"
            >
              <span>{user ? (lang === "te" ? "నా ఫీడ్ తెరవండి" : "Open My Feed") : (lang === "te" ? "మీ జిల్లాను ఎంచుకోండి" : "Choose Your District")}</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href="/map"
              id="hero-cta-map"
              className="inline-flex items-center gap-2 rounded-md border border-[#d6d2c9] bg-white px-6 py-3 text-sm font-semibold text-[#111827] hover:bg-[#f3f1ec] transition-colors"
            >
              <MapPin className="h-4 w-4 text-[#b45309]" />
              <span>{lang === "te" ? "ఇండియా మ్యాప్ చూడండి" : "Explore India Map"}</span>
            </Link>
          </div>
        </div>

        {/* Editorial Preview Ledger */}
        <div className="lg:col-span-5">
          <div className="rounded-xl border border-[#dedad1] bg-white p-6 shadow-sm">
            <div className="flex items-center justify-between pb-4 border-b border-[#efede8]">
              <span className="text-xs font-semibold uppercase tracking-widest text-[#6b7280]">
                Launch Districts (Andhra Pradesh)
              </span>
              <span className="text-[11px] font-medium text-[#1e3a5f]">LGD State 28</span>
            </div>
            <div className="divide-y divide-[#efede8]">
              {[
                { slug: "chittoor", name: "Chittoor", te: "చిత్తూరు", lgd: "503", note: "16 mandals indexed • Rayalaseema" },
                { slug: "tirupati", name: "Tirupati", te: "తిరుపతి", lgd: "752", note: "8 mandals & urban hubs indexed" },
                { slug: "annamayya", name: "Annamayya", te: "అన్నమయ్య", lgd: "753", note: "8 mandals indexed • Rayachoty & Madanapalle" },
              ].map((d) => (
                <Link
                  key={d.slug}
                  href={`/district/${d.slug}`}
                  className="flex items-center justify-between py-4 group"
                >
                  <div>
                    <p className="editorial-headline text-xl font-semibold text-[#111827] group-hover:text-[#1e3a5f]">
                      {lang === "te" ? d.te : d.name}
                    </p>
                    <p className="text-xs text-[#6b7280] mt-0.5">{d.note}</p>
                  </div>
                  <div className="text-right">
                    <span className="block text-[11px] font-mono text-[#6b7280]">LGD {d.lgd}</span>
                    <span className="inline-flex items-center gap-1 text-xs font-medium text-[#1e3a5f] mt-1 group-hover:translate-x-0.5 transition-transform">
                      Open <ArrowRight className="h-3 w-3" />
                    </span>
                  </div>
                </Link>
              ))}
            </div>
            <p className="mt-4 rounded-md bg-amber-50/70 border border-amber-200/80 px-3 py-2 text-xs text-amber-900">
              Phase 1 local evaluation includes clearly marked <strong>Demo Sample</strong> records so you can test every flow without fabricated live news.
            </p>
          </div>
        </div>
      </div>

      {/* Product Pillars */}
      <section className="pt-14">
        <h2 className="editorial-headline text-2xl sm:text-3xl font-semibold text-[#111827]">
          {lang === "te" ? "నిజాయితీ మరియు పారదర్శకతతో నిర్మించబడింది" : "Built for trust, clarity, and scale"}
        </h2>
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {pillars.map((p) => {
            const Icon = p.icon;
            return (
              <div key={p.title} className="rounded-lg border border-[#e5e2dc] bg-white p-6">
                <Icon className="h-5 w-5 text-[#1e3a5f]" />
                <h3 className="mt-4 font-semibold text-[#111827]">{p.title}</h3>
                <p className="mt-2 text-sm text-[#4b5563] leading-relaxed">{p.desc}</p>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
