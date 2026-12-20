"use client";

import { useEffect, useRef } from "react";
import type { LocationDetail } from "@/lib/types";
import type { Lang } from "@/lib/i18n";

interface InteractiveMapProps {
  locations: LocationDetail[];
  center: [number, number];
  zoom: number;
  lang: Lang;
  onSelect: (loc: LocationDetail) => void;
}

/**
 * Interactive Leaflet map backed by real OpenStreetMap tiles (attributed)
 * and canonical LGD coordinates. Does NOT draw invented/fabricated district
 * polygon boundaries; optional verified GeoJSON layers can be plugged in via
 * frontend/public/geo/ once sourced under verified open licenses.
 */
export function InteractiveMap({ locations, center, zoom, lang, onSelect }: InteractiveMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<import("leaflet").Map | null>(null);
  const markersRef = useRef<import("leaflet").LayerGroup | null>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const L = (await import("leaflet")).default;
      if (cancelled || !containerRef.current) return;

      if (!mapRef.current) {
        mapRef.current = L.map(containerRef.current, {
          center,
          zoom,
          scrollWheelZoom: true,
        });
        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
          attribution: "&copy; OpenStreetMap contributors | LGD codes: lgdirectory.gov.in",
          maxZoom: 14,
        }).addTo(mapRef.current);
        markersRef.current = L.layerGroup().addTo(mapRef.current);
      } else {
        mapRef.current.setView(center, zoom, { animate: true });
      }

      if (markersRef.current) {
        markersRef.current.clearLayers();
        for (const loc of locations) {
          if (loc.latitude == null || loc.longitude == null) continue;
          const isLaunch = loc.is_launch_region;
          const label = lang === "te" ? loc.name_te || loc.name : loc.name;
          const marker = L.circleMarker([loc.latitude, loc.longitude], {
            radius: isLaunch ? 11 : 7,
            color: isLaunch ? "#b45309" : "#1e3a5f",
            weight: 2,
            fillColor: isLaunch ? "#d97706" : "#3b6fa0",
            fillOpacity: isLaunch ? 0.85 : 0.65,
          });
          marker.bindTooltip(
            `<div style="font-size:12px;"><strong>${label}</strong>${
              loc.lgd_code ? ` <span style="color:#6b7280;">(LGD ${loc.lgd_code})</span>` : ""
            }<br/><span style="color:#4b5563;">${loc.article_count} articles • ${
              isLaunch ? "Launch Region" : "Explore"
            }</span></div>`,
            { direction: "top", offset: [0, -8] }
          );
          marker.on("click", () => onSelect(loc));
          marker.addTo(markersRef.current);
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [locations, center, zoom, lang, onSelect]);

  useEffect(() => {
    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
    };
  }, []);

  return (
    <div className="relative overflow-hidden rounded-lg border border-[#e5e2dc] bg-[#eae6de]">
      <div ref={containerRef} className="h-[460px] w-full" aria-label="Interactive India geographical explorer map" />
      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-[#e5e2dc] bg-white px-4 py-2 text-xs text-[#4b5563]">
        <div className="flex items-center gap-4">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[#d97706] border border-[#b45309]" />
            Initial Launch Region (AP: Chittoor, Tirupati, Annamayya)
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-[#3b6fa0] border border-[#1e3a5f]" />
            Expandable LGD Location
          </span>
        </div>
        <span className="text-[#6b7280]">Coordinate markers used where official boundary GeoJSON is not loaded.</span>
      </div>
    </div>
  );
}
