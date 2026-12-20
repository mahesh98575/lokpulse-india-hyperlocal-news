"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";
import { Bookmark, Globe, Menu, Search, User as UserIcon, X, LogOut, Settings, Shield } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";
import { apiFetch } from "@/lib/api";

export function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();
  const { lang, setLang, t, brandName } = useI18n();
  const [menuOpen, setMenuOpen] = useState(false);

  const navItems = [
    { href: "/feed", label: t("nav_feed") },
    { href: "/map", label: t("nav_map") },
    { href: "/briefing", label: t("nav_briefing") },
    { href: "/stories", label: t("nav_stories") },
    { href: "/issues", label: t("nav_issues") },
  ];

  const handleToggleLang = async (next: "en" | "te") => {
    setLang(next);
    if (user) {
      try {
        await apiFetch("/users/preferences", {
          method: "PATCH",
          auth: true,
          body: JSON.stringify({ preferred_language: next }),
        });
      } catch {
        // non-blocking preference sync
      }
    }
  };

  const handleLogout = async () => {
    await logout();
    router.push("/");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-[#e5e2dc] bg-[#faf9f6]/95 backdrop-blur-sm">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-7">
          <Link href={user ? "/feed" : "/"} className="flex items-center gap-2.5 group" id="brand-logo-link">
            <span className="flex h-8 w-8 items-center justify-center rounded-md bg-[#1e3a5f] text-sm font-bold text-white tracking-tight">
              {brandName.slice(0, 1)}
            </span>
            <div className="flex flex-col leading-none">
              <span className="editorial-headline text-xl font-semibold text-[#111827]">{brandName}</span>
              <span className="text-[10px] font-medium uppercase tracking-[0.14em] text-[#6b7280]">
                India Local Intel
              </span>
            </div>
          </Link>

          <nav className="hidden lg:flex items-center gap-1" aria-label="Main navigation">
            {navItems.map((item) => {
              const active = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                    active
                      ? "bg-[#1e3a5f]/10 text-[#1e3a5f]"
                      : "text-[#4b5563] hover:bg-[#efede8] hover:text-[#111827]"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="flex items-center gap-2.5">
          {/* Language Switcher */}
          <div
            className="flex items-center rounded-md border border-[#d6d2c9] bg-white p-0.5 text-xs font-medium"
            role="group"
            aria-label="Language selector"
          >
            <Globe className="mx-1.5 h-3.5 w-3.5 text-[#6b7280]" />
            <button
              type="button"
              id="lang-en-btn"
              onClick={() => handleToggleLang("en")}
              className={`rounded px-2 py-1 transition-colors ${
                lang === "en" ? "bg-[#1e3a5f] text-white" : "text-[#4b5563] hover:text-[#111827]"
              }`}
            >
              EN
            </button>
            <button
              type="button"
              id="lang-te-btn"
              onClick={() => handleToggleLang("te")}
              className={`rounded px-2 py-1 transition-colors ${
                lang === "te" ? "bg-[#1e3a5f] text-white" : "text-[#4b5563] hover:text-[#111827]"
              }`}
            >
              తెలుగు
            </button>
          </div>

          <Link
            href="/search"
            className="hidden sm:inline-flex items-center justify-center rounded-md p-2 text-[#4b5563] hover:bg-[#efede8] hover:text-[#111827]"
            aria-label={t("nav_search")}
            id="nav-search-link"
          >
            <Search className="h-4 w-4" />
          </Link>

          {user ? (
            <div className="hidden md:flex items-center gap-1.5">
              <Link
                href="/bookmarks"
                className="rounded-md p-2 text-[#4b5563] hover:bg-[#efede8] hover:text-[#111827]"
                title={t("nav_bookmarks")}
              >
                <Bookmark className="h-4 w-4" />
              </Link>
              {(user.role === "editor" || user.role === "admin") && (
                <Link
                  href="/editorial"
                  className="inline-flex items-center gap-1 rounded-md border border-[#d6d2c9] bg-white px-2.5 py-1.5 text-xs font-medium text-[#1e3a5f] hover:bg-[#efede8]"
                >
                  <Shield className="h-3.5 w-3.5" />
                  {t("nav_editorial")}
                </Link>
              )}
              <Link
                href="/settings"
                className="inline-flex items-center gap-1.5 rounded-md border border-[#d6d2c9] bg-white px-2.5 py-1.5 text-xs font-medium text-[#111827] hover:bg-[#efede8]"
              >
                <UserIcon className="h-3.5 w-3.5 text-[#1e3a5f]" />
                <span className="max-w-[110px] truncate">{user.full_name}</span>
              </Link>
              <button
                type="button"
                onClick={handleLogout}
                className="rounded-md p-2 text-[#6b7280] hover:bg-rose-50 hover:text-rose-700"
                title={t("nav_logout")}
                aria-label={t("nav_logout")}
              >
                <LogOut className="h-4 w-4" />
              </button>
            </div>
          ) : (
            <div className="hidden md:flex items-center gap-2">
              <Link
                href="/login"
                id="nav-login-link"
                className="rounded-md px-3 py-1.5 text-sm font-medium text-[#374151] hover:bg-[#efede8]"
              >
                {t("nav_login")}
              </Link>
              <Link
                href="/register"
                id="nav-register-link"
                className="rounded-md bg-[#1e3a5f] px-3.5 py-1.5 text-sm font-medium text-white shadow-sm hover:bg-[#152b47] transition-colors"
              >
                {t("nav_register")}
              </Link>
            </div>
          )}

          <button
            type="button"
            className="inline-flex lg:hidden items-center justify-center rounded-md p-2 text-[#374151] hover:bg-[#efede8]"
            onClick={() => setMenuOpen((v) => !v)}
            aria-label="Toggle menu"
          >
            {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {menuOpen && (
        <div className="lg:hidden border-t border-[#e5e2dc] bg-white px-4 py-3 space-y-1">
          {navItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setMenuOpen(false)}
              className="block rounded-md px-3 py-2 text-sm font-medium text-[#1f2937] hover:bg-[#f3f1ec]"
            >
              {item.label}
            </Link>
          ))}
          <Link
            href="/search"
            onClick={() => setMenuOpen(false)}
            className="block rounded-md px-3 py-2 text-sm font-medium text-[#1f2937] hover:bg-[#f3f1ec]"
          >
            {t("nav_search")}
          </Link>
          {user ? (
            <>
              <Link href="/bookmarks" onClick={() => setMenuOpen(false)} className="block rounded-md px-3 py-2 text-sm font-medium text-[#1f2937] hover:bg-[#f3f1ec]">
                {t("nav_bookmarks")}
              </Link>
              <Link href="/settings" onClick={() => setMenuOpen(false)} className="flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium text-[#1f2937] hover:bg-[#f3f1ec]">
                <Settings className="h-4 w-4" /> {t("nav_settings")}
              </Link>
              {(user.role === "editor" || user.role === "admin") && (
                <Link href="/editorial" onClick={() => setMenuOpen(false)} className="block rounded-md px-3 py-2 text-sm font-medium text-[#1e3a5f] hover:bg-[#f3f1ec]">
                  {t("nav_editorial")}
                </Link>
              )}
              <button
                type="button"
                onClick={() => {
                  setMenuOpen(false);
                  handleLogout();
                }}
                className="block w-full text-left rounded-md px-3 py-2 text-sm font-medium text-rose-700 hover:bg-rose-50"
              >
                {t("nav_logout")}
              </button>
            </>
          ) : (
            <div className="flex gap-2 pt-2 border-t border-[#e5e2dc]">
              <Link href="/login" onClick={() => setMenuOpen(false)} className="flex-1 text-center rounded-md border border-[#d6d2c9] px-3 py-2 text-sm font-medium">
                {t("nav_login")}
              </Link>
              <Link href="/register" onClick={() => setMenuOpen(false)} className="flex-1 text-center rounded-md bg-[#1e3a5f] px-3 py-2 text-sm font-medium text-white">
                {t("nav_register")}
              </Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
}
