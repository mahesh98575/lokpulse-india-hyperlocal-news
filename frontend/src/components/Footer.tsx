"use client";

import Link from "next/link";
import { useI18n } from "@/lib/i18n";

export function Footer() {
  const { brandName } = useI18n();
  return (
    <footer className="border-t border-[#e5e2dc] bg-[#f4f2ec] mt-16">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-3">
          <div>
            <p className="editorial-headline text-lg font-semibold text-[#111827]">{brandName}</p>
            <p className="mt-2 text-sm text-[#4b5563] leading-relaxed">
              Hyperlocal news and public-interest intelligence for India, starting with Chittoor,
              Tirupati, and Annamayya districts in Andhra Pradesh.
            </p>
          </div>
          <div className="text-sm space-y-2">
            <p className="font-semibold text-[#111827]">Explore</p>
            <div className="flex flex-col gap-1.5 text-[#4b5563]">
              <Link href="/map" className="hover:text-[#1e3a5f]">Interactive India Map</Link>
              <Link href="/district/chittoor" className="hover:text-[#1e3a5f]">Chittoor District (LGD 503)</Link>
              <Link href="/district/tirupati" className="hover:text-[#1e3a5f]">Tirupati District (LGD 752)</Link>
              <Link href="/district/annamayya" className="hover:text-[#1e3a5f]">Annamayya District (LGD 753)</Link>
            </div>
          </div>
          <div className="text-sm space-y-2">
            <p className="font-semibold text-[#111827]">Transparency & Attribution</p>
            <p className="text-[#4b5563] leading-relaxed">
              Original platform code is Proprietary (All Rights Reserved). Geographical identifiers
              reference India&apos;s Local Government Directory (LGD). Map tiles © OpenStreetMap
              contributors. External news links and trademarks belong to their respective publishers.
            </p>
          </div>
        </div>
        <div className="mt-8 border-t border-[#e5e2dc] pt-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-[#6b7280]">
          <span>© 2026 {brandName}. Configurable brand template.</span>
          <span>No fabricated live news • Transparent verification • Explicit user location</span>
        </div>
      </div>
    </footer>
  );
}
