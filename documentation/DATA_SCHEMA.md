# Data schema

Each location has a stable string id, a primary category and subcategory, decimal coordinates, settlement and region where applicable, discovery_type, discovery_description and visual_interesting_factor.

local_theory and scientific_explanation are nullable. mystery_status is Explained, Partially Explained, Unexplained or Unverified. An explanation can describe a physical process or documented human origin. Unknown motivations remain unknown.

Map, satellite, Street View and Earth links are separate. Missing viewing modes use null. image_urls contains direct image links with matching image_sources attribution and access-check dates.

coordinates_accuracy is Verified, Approximate or Unverified. verification_status is Verified, Partially Verified or Unverified. last_verified records source review, not necessarily a current Google imagery check. imagery_review records the actual inspection state.

The data directory provides overlapping views of the same records. An empty view indicates no qualifying entries.
