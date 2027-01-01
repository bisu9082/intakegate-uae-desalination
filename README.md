# Correlated outage exposure of the Gulf-facing UAE desalination fleet

Data, code and figures supporting:

> Lee, D.-H., Kim, J., Yoo, J., Kang, K. *Same event, different loss: process
> composition sets the correlated outage exposure of the United Arab Emirates
> desalination fleet.* Submitted to *Earth's Future*, 2027.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25628993.svg)](https://doi.org/10.5281/zenodo.25628993)

Archived at Zenodo: **https://doi.org/10.5281/zenodo.25628993**

Licence: **CC BY 4.0** (see `LICENSE`).

---

## What this is

The paper links a public facility registry to operator statistical filings to
build a capacity-resolved inventory of the Gulf-facing UAE desalination fleet,
and uses it to compute how much production a single coincident intake event
would remove. This repository holds the inventory, the analysis code and the
figure scripts.

## Data provenance

Nothing here is proprietary. Every value comes from a public source.

### `data/plants.csv` — facility registry

42 point features retrieved on **25 December 2026** from the National Spatial
Data Infrastructure of the United Arab Emirates (Federal Geographic Information
Centre), desalination plant layer of the Energy and Water atlas, via its public
ArcGIS REST endpoint without authentication:

```
/publishing/rest/services/Energy/Atlas_Energy_Water_EN/MapServer/20
    ?where=1=1
    &outFields=*
    &outSR=4326
    &f=json
```

Columns: `name`, `year` (year of establishment), `lon`, `lat` (WGS 84).

The layer defines a production-capacity field and a data-source field. **Both
are null for all 42 records**, which is why capacity had to be recovered from
operator filings.

### `data/capacity_match.csv` — registry linked to operator filings

One row per registry record that could be linked. Columns: `fgic_name`,
`emirate`, `operator`, `capacity_value`, `unit`, `capacity_m3d`, `source`,
`status`.

Capacity sources:

| Operator | Document | Coverage |
|---|---|---|
| EWEC | Statistical Report 2025 | Abu Dhabi, contracted capacity and process split |
| DEWA | Annual Statistics 2025 | Dubai, installed capacity by station |
| EtihadWE | Annual Statistical Report 2025 | Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah; includes service status |

`status` records whether a facility operates, is out of service, or duplicates
another record. Out-of-service and duplicate records are retained with zero
capacity so that the discrepancy between the registry and current operations
stays visible.

Conversion used throughout: **1 MIGD = 4546.09 m³ d⁻¹**.

### `data/process_split.csv` — capacity by process, one row per plant

The split between multi-stage flash (MSF), multi-effect distillation (MED) and
reverse osmosis (RO). The registry carries no process field, so this comes from
the operators:

| Source | Covers |
|---|---|
| EWEC *Statistical Report 2025*, "Desalination Capacity by Technology" (2026 table) | Abu Dhabi, per plant |
| DEWA *Annual Statistics 2025* | Dubai: Jebel Ali 427 MIGD MSF + 63 MIGD SWRO; Palm Jumeirah 5 MIGD SWRO |
| EtihadWE *Annual Statistical Report 2025* | Ajman, Umm Al Quwain, Ras Al Khaimah |
| Secondary compilation | Al Layyah only, flagged in the row's `note` |

Columns: `plant`, `emirate`, `msf_m3d`, `med_m3d`, `ro_m3d`, `total_m3d`,
`source`, `note`. Components sum to `total_m3d` in every row. Scope is
Gulf-facing; the Fujairah plants are omitted, as they are throughout. They are
also the two plants whose process split we could not read unambiguously from the
EWEC table, so no value is asserted for them here.

Mirfa and Mirfa 2 are separate rows because they are separate plants: Mirfa is
thermal (MSF 0.10 + MED 0.14 million m³ d⁻¹) and Mirfa 2 is a standalone RO
plant (0.55). Merging them misstates the fleet's RO share.

### `data/registry_missing.csv` — operating facilities absent from the registry

Four facilities that operate but do not appear in the registry at all, carrying
2.426 million m³ d⁻¹ between them. `Al Layyah` rests on secondary compilations
rather than operator reporting, and is flagged as such in its `source` field.

## Code

Python 3 with the standard library; the figure scripts additionally need `numpy`
and `matplotlib`. Every figure in the paper is produced by one of the scripts
below, from the files in `data/`, with no value hardcoded in a script. No figure
contains generated imagery.

| File | Produces |
|---|---|
| `analysis.py` | No figures. Haversine distances, single-linkage clustering over merge radii, capacity-weighted exposure. Prints every number quoted in Sections 3.4 and 3.5. |
| `make_figs.py` | Figure 1 (process mix and scenario loss) and Figure 6 (strategic reserve). Reads `data/process_split.csv`. |
| `fig3_fix.py` | Figure 3 (resolution against the hazard literature). |
| `make_figs2.py` | Figure 2 (registry audit), Figure 4 (co-location structure) and Figure 5 (capacity and correlated exposure). |

Run from the `code` directory:

```bash
cd code && python3 analysis.py && python3 make_figs2.py && python3 fig3_fix.py
```

Expected output, which reproduces the published values:

```
Gulf-facing registry records: 40
linked Gulf-facing capacity : 4.660 Mm3/d

[3.4] median nearest-neighbour : 0.607 km
[3.4] within 500 m             : 45%
[3.4] within 1 km              : 60%
[3.4] groups at 3 km           : 23 (singletons 16, largest 7)

[3.5] denominator (linked)     : 4.660 Mm3/d
[3.5] step function of merge radius (largest correlated unit):
        >=   0.25 km :  15.6%
        >=   0.50 km :  19.7%
        >=   0.75 km :  34.7%
        >=   1.00 km :  47.8%
        >=  49.75 km :  50.3%
        >=  50.00 km :  52.1%
        >=  52.75 km :  85.1%
```

## Scope note

The Fujairah complex draws from the Gulf of Oman rather than the Arabian Gulf
and is excluded from the Gulf-facing scope throughout, as it is from the
basin-scale hazard assessments against which the inventory's resolution is
compared. Its records remain in `capacity_match.csv` with a `status` of
`operating (Gulf of Oman)` so the exclusion is auditable.

## Limitations

Sharjah does not publish capacity by plant, so 14 registry records in Sharjah and
on offshore islands are unlinked; the published emirate total of 140.2 MIGD
(0.637 million m³ d⁻¹) bounds them. Capacities are contracted or installed, not
delivered.
