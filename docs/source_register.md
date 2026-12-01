# Reference and data provenance

## E1 — Yang et al. (2019)
- Citation: L. Yang et al., *Detection of pipeline blockage using lab experiment and computational fluid dynamic simulation*, Journal of Petroleum Science and Engineering **183** (2019) 106421, DOI: 10.1016/j.petrol.2019.106421.
- **Table 4, printed page 9:** 16 measured cases digitized by direct transcription into `data/yang_2019_table4.csv` (no digitization of plots).
- **Section 4.3, printed page 9:** flow set to 2.7 GPM during lab experiments.
- **Tables 1–3, printed pages 8–9:** laboratory pipe 3/4 inch diameter and 80 inches length, with specified restriction lengths, diameters, and positions.
- **Section 2.3, printed page 3:** CFD model *states* 4-inch main pipe diameter, inconsistent with the 3/4-inch laboratory pipe in Tables 1–4. Treat as DIFFERENT/UNRESOLVED rather than harmonizing silently.
- **Table 4 duplicate configuration:** D1 and P1 both specify 0.5-inch restriction ID, 8-inch length, 15-inch location, with 5340 and 5300 Pa measured. Preserve both original results.
- **Unresolved:** pressure-port coordinates, baseline/unrestricted pressure drop, exact temperature and fluid properties, geometric transition details, full raw sensor time series, original CAD/mesh.
- **Do not assert:** Table 4 measured pressure drop equals isolated restriction loss. It is the measured drop for the arrangement, and the tap details are not fully reconstructed.


The values are bibliographic/source transcriptions, not independent experimental results from this repository.
