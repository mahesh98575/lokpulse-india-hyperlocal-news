# Data Sources, Geography & Licensing

## Canonical Geography

- **Source**: Local Government Directory (LGD), Ministry of Panchayati Raj, Government of India (`https://lgdirectory.gov.in/`).
- **Verified Reference Identifiers Seeded**:
  - Andhra Pradesh State: LGD `28` (ISO `IN-AP`)
  - Chittoor District: LGD `503` (16 mandals seeded with verified subdistrict LGD codes)
  - Tirupati District: LGD `752`
  - Annamayya District: LGD `753`
- **Important Note on Administrative Reorganizations**: Andhra Pradesh district and mandal boundaries undergo periodic government reorganizations. Maintain periodic sync scripts against official LGD CSV exports.
- **No Fabricated Map Boundaries**: Phase 1 renders real OpenStreetMap base tiles (© OpenStreetMap contributors, ODbL) with canonical coordinate markers. Verified open-licensed GeoJSON boundary polygons (e.g., DataMeet India Maps under ODbL / CC-BY-2.5-IN) can be placed in `frontend/public/geo/` once verified.

## News Sources & Reuse Policy

| Source | Type | Reuse Policy |
|--------|------|--------------|
| District Administration Portals (Chittoor, Tirupati, Annamayya NIC) | `official_gov` | `summary_permitted` — cite notice and link to official portal |
| Press Information Bureau (PIB) RSS | `official_gov` | `summary_permitted` — concise summary with direct attribution link |
| The Hindu AP RSS | `rss` | `metadata_and_link_only` — never scrape full article text or copyrighted photos |
| Demo Seed Publisher (`demo.lokpulse.local`) | Synthetic Demo | Local evaluation only (`is_demo=True`), clearly flagged **Demo Sample** |

Always check each publisher's `robots.txt` and Terms of Service before activating any new feed.
