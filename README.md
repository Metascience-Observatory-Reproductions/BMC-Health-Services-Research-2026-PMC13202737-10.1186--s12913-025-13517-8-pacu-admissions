# Reproducing data in "Optimizing PACU nursing resource allocation through SARIMA-based patient volume forecasting: a case study from a tertiary hospital in China (2020–2021)" with a random number generator

**Summary**

- All 84 cells of Table 10 (28 days, 2021-12-6 to 2022-1-2; columns "Actual Admissions", "Forecast Admissions", "Absolute Error") are reproduced exactly by one seeded NumPy stream, `np.random.seed(42)`: `Actual = int(Normal(50, 15))` (stream positions 0–27), then `Forecast = Actual + int(Normal(0, 5))` (positions 28–55); the error column is `|Actual - Forecast|`. `python replay.py` reproduces 84 of 84.
- The screen flagged only the "Actual Admissions" column; the forecast and error columns were found here and follow on directly from it in the same stream.
- The table caption reads "Simulated dataset based on SARIMA model analysis", but the column is headed "Actual Admissions" and the 28 dates are the ones the Methods call the real test set from hospital records. Whether the caption refers to this table's values is not settled by the paper.
- Table 10's values do not agree with other results the paper reports for the same dates: per-fold errors in Table 8, the "Actual" column of Table 11, and several statistics in the text (`checks.py`, items 3–6).

## Paper

Xiong J, Tu P, Li ZH, Li N, Fang L. "Optimizing PACU nursing resource allocation through SARIMA-based patient volume forecasting: a case study from a tertiary hospital in China (2020–2021)". *BMC Health Services Research* 2026; 26: 740.
DOI: [10.1186/s12913-025-13517-8](https://doi.org/10.1186/s12913-025-13517-8) · Europe PMC: [PMC13202737](https://europepmc.org/article/PMC/PMC13202737)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 10 has 28 rows (one per day) plus "Mean" and "SD" rows and the columns Date, Actual Admissions, Forecast Admissions and Absolute Error. What the paper says about the data and the table:

- Caption of Table 10: "Simulated dataset based on SARIMA model analysis".
- Abstract: "An operational simulation for nurse staffing was conducted based on the forecasts."
- Subjects and methods: "This study included deidentified daily admission records from a total of 16,637 patients. Data from November 2, 2020, to December 5, 2021, served as the training set for model development, while data from December 6, 2021, to January 2, 2022, were used as the test set to evaluate forecasting accuracy." Table 10's dates are exactly the test period.
- Results, "Operational simulation for staffing": "A simulation translating forecasted admissions into nurse staffing requirements (assuming a 1:10 ratio) revealed that the model’ s recommendations matched the fixed actual staffing on 64.3% of days. It identified potential overstaffing on 32.1% of days and understaffing on only 3.6% (1 day) (Table 10, Fig. 12)". Fig. 10 is a "Scatter plot of inpatient numbers over a 28 days period".
- Data availability: "The data used in this study were sourced from the internal database of a hospital. Due to the need to protect patient privacy and ensure data security, these data are not suitable for public release."
- Statistical methods: the model "was constructed using the following Python libraries: “pandas,” “numpy,” “statsmodels,” “matplotlib,” and “sklearn.”" The paper does not mention a random seed or say that any admission counts were randomly generated.

## Finding

```python
import numpy as np

np.random.seed(42)
actual = np.random.normal(50, 15, 28).astype(int)    # draws 0-27 of the stream, kept as whole numbers
noise = np.random.normal(0, 5, 28).astype(int)       # draws 28-55, truncated toward zero
forecast = actual + noise
error = np.abs(actual - forecast)

print("row  Actual Admissions  Forecast Admissions  Absolute Error")
for i in range(28):
    print(i + 1, actual[i], forecast[i], error[i])
```

- **Actual Admissions**: the first 28 draws of `Normal(50, 15)`, i.e. `50 + 15 z`, printed as `floor()` (all 28 are positive, so truncation and floor agree).
- **Forecast Admissions**: that column plus the next 28 draws of `Normal(0, 5)` (`5 z`), each truncated toward zero before it is added. Rounding the noise to nearest instead matches only 15 rows, so the truncation is part of the recipe.
- **Absolute Error**: `|Actual - Forecast|`, computed from the integers, equal to the printed column on all 28 rows.
- The draws are consecutive (positions 0–27, then 28–55), so one program drew them in order from one seed. The same noise recipe at any other start position 0–2971 reproduces at most 7 of 28 rows (`checks.py`, item 1).
- The paper does not state that these values were simulated or randomly generated; the caption's word "Simulated" is the only hint.

`python replay.py` ends with:

```
84 of 84 Table 10 cells (28 days x 3 columns) reproduced by RandomState(42): floor(Normal(50,15)) + trunc(Normal(0,5)) noise.
```

## Published vs generated values

All 28 rows, built from `compare.csv`. `generated` is the generator's exact output; for Actual Admissions it is the unrounded draw `50 + 15 z`, whose floor equals the published count. The other two columns are integers.

<table>
<tr><th rowspan="2">row</th><th rowspan="2">Date</th><th colspan="2">Actual Admissions</th><th colspan="2">Forecast Admissions</th><th colspan="2">Absolute Error</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>2021–12–6</td><td>57</td><td>57.45</td><td>54</td><td>54</td><td>3</td><td>3</td></tr>
<tr><td>2</td><td>2021/12/7</td><td>47</td><td>47.93</td><td>46</td><td>46</td><td>1</td><td>1</td></tr>
<tr><td>3</td><td>2021/12/8</td><td>59</td><td>59.72</td><td>56</td><td>56</td><td>3</td><td>3</td></tr>
<tr><td>4</td><td>2021/12/9</td><td>72</td><td>72.85</td><td>81</td><td>81</td><td>9</td><td>9</td></tr>
<tr><td>5</td><td>2021/12/10</td><td>46</td><td>46.49</td><td>46</td><td>46</td><td>0</td><td>0</td></tr>
<tr><td>6</td><td>2021/12/11</td><td>46</td><td>46.49</td><td>41</td><td>41</td><td>5</td><td>5</td></tr>
<tr><td>7</td><td>2021/12/12</td><td>73</td><td>73.69</td><td>77</td><td>77</td><td>4</td><td>4</td></tr>
<tr><td>8</td><td>2021/12/13</td><td>61</td><td>61.51</td><td>55</td><td>55</td><td>6</td><td>6</td></tr>
<tr><td>9</td><td>2021/12/14</td><td>42</td><td>42.96</td><td>43</td><td>43</td><td>1</td><td>1</td></tr>
<tr><td>10</td><td>2021/12/15</td><td>58</td><td>58.14</td><td>49</td><td>49</td><td>9</td><td>9</td></tr>
<tr><td>11</td><td>2021/12/16</td><td>43</td><td>43.05</td><td>37</td><td>37</td><td>6</td><td>6</td></tr>
<tr><td>12</td><td>2021/12/17</td><td>43</td><td>43.01</td><td>43</td><td>43</td><td>0</td><td>0</td></tr>
<tr><td>13</td><td>2021/12/18</td><td>53</td><td>53.63</td><td>56</td><td>56</td><td>3</td><td>3</td></tr>
<tr><td>14</td><td>2021/12/19</td><td>21</td><td>21.30</td><td>21</td><td>21</td><td>0</td><td>0</td></tr>
<tr><td>15</td><td>2021/12/20</td><td>24</td><td>24.13</td><td>24</td><td>24</td><td>0</td><td>0</td></tr>
<tr><td>16</td><td>2021/12/21</td><td>41</td><td>41.57</td><td>40</td><td>40</td><td>1</td><td>1</td></tr>
<tr><td>17</td><td>2021/12/22</td><td>34</td><td>34.81</td><td>27</td><td>27</td><td>7</td><td>7</td></tr>
<tr><td>18</td><td>2021/12/23</td><td>54</td><td>54.71</td><td>51</td><td>51</td><td>3</td><td>3</td></tr>
<tr><td>19</td><td>2021/12/24</td><td>36</td><td>36.38</td><td>34</td><td>34</td><td>2</td><td>2</td></tr>
<tr><td>20</td><td>2021/12/25</td><td>28</td><td>28.82</td><td>33</td><td>33</td><td>5</td><td>5</td></tr>
<tr><td>21</td><td>2021/12/26</td><td>71</td><td>71.98</td><td>72</td><td>72</td><td>1</td><td>1</td></tr>
<tr><td>22</td><td>2021/12/27</td><td>46</td><td>46.61</td><td>38</td><td>38</td><td>8</td><td>8</td></tr>
<tr><td>23</td><td>2021/12/28</td><td>51</td><td>51.01</td><td>52</td><td>52</td><td>1</td><td>1</td></tr>
<tr><td>24</td><td>2021/12/29</td><td>28</td><td>28.63</td><td>27</td><td>27</td><td>1</td><td>1</td></tr>
<tr><td>25</td><td>2021/12/30</td><td>41</td><td>41.83</td><td>38</td><td>38</td><td>3</td><td>3</td></tr>
<tr><td>26</td><td>2021/12/31</td><td>51</td><td>51.66</td><td>54</td><td>54</td><td>3</td><td>3</td></tr>
<tr><td>27</td><td>2022/1/1</td><td>32</td><td>32.74</td><td>37</td><td>37</td><td>5</td><td>5</td></tr>
<tr><td>28</td><td>2022/1/2</td><td>55</td><td>55.64</td><td>59</td><td>59</td><td>4</td><td>4</td></tr>
</table>

The printed "Mean" and "SD" rows are not reproduced (see "Not explained").

## Supporting observations

`python checks.py` prints these with their numbers.

1. **Stream.** Forecast − Actual correlates with the standard normals at positions 28–55 with r = 0.9957 and equals `trunc(5 z)` on 28 of 28 rows; no other start position gives more than 7.
2. **Printed summary rows.** The "Mean" and "SD" rows (47.4 / 14.8, 47.1 / 16.2, 3.1 / 2.8) differ from the mean and SD of the 28 printed rows above them (46.89 / 13.87, 46.11 / 14.94, 3.36 / 2.74). The mean of the unrounded actual draws is 47.45, close to the printed 47.4, but their SD is 13.93, not 14.8.
3. **Text statistics against Table 10.** Computed from the 28 rows: r = 0.958 (text: 0.952), MAPE 7.2% (text: 12.3%), mean forecast − actual −0.79 (text, Bland-Altman: 1.2), forecast above actual on 35.7% of days with a maximum overshoot of 9 (text: 22.7%, "+19 patients"), MAE 3.36 and RMSE 4.30 (Table 8 means: 11.14 and 14.53).
4. **Staffing.** At 1 nurse per 10 patients, the forecast needs the same nurse count as the actual on 67.9% of days (ceil), with 7.1% above and 25.0% below. The text says 64.3% matched, 32.1% over, 3.6% (1 day) under.
5. **Table 8.** Its test windows are the five consecutive blocks of these 28 days. Table 10's errors in each block (MAE 3.50, 4.33, 2.33, 3.00, 3.75) are smaller than Table 8's for the same dates (16.33, 10.35, 11.94, 7.77, 9.30).
6. **Table 11.** The "Actual" column of the LSTM table covers the same 28 dates but equals Table 10's "Actual Admissions" on only 2 of 28 dates (r = −0.04; means 40.9 vs 46.9). It also contains the run 70, 39, 53 at rows 17–19 and again at rows 24–26, and 0 on 2022-1-1 and 2022-1-2.

## Not explained

- The "Mean" and "SD" rows of Table 10 (item 2) match neither the printed rows nor a different slice of the stream I tried (every start position 0–99 and length 5–199 of `floor(50 + 15 z)`: the one hit is an 8-value chance match).
- The statistics in items 3–6 disagree with Table 10. The paper's Table 8 and text describe the model's performance on these dates, but Table 10's forecast errors are much smaller.
- Table 11's "Actual" and "Predicted" columns: no generator match was found by the screen (Open checks); neither is claimed here.
- Nothing is known about where Table 10's values came from. A possibility is that the caption's "Simulated" describes how this table was produced; another is that a placeholder was left in. The paper does not say.

## Open checks

- Fig. 10 (scatter of actual versus predicted) and Fig. 12 are raster images in the PDF; I did not test whether they plot Table 10's values.
- The authors' own data are not public ("not suitable for public release"), so the real daily counts could not be compared.
- The paper does not give the code or software versions, so `np.random.seed(42)` with `np.random.normal` is the recipe inferred from the match, not one the authors state.
- Table 11's "Actual" and "Predicted" columns: an `rngdetect screen` of both (`screen/table11.csv`, CPU, default generators and seeds, not `--deep`) found 0 hits (`screen/table11.screen.json`); a `--deep` run timed out after 600 s with no hits before the timeout. `checks.py` item 7 also finds no |r| above 0.77 against NumPy legacy streams for seeds 0–199 and start positions 0–299. This does not rule out other generators.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13202737.1/PMC13202737.1.pdf [page 15], column 'p15 col@x372 y134' | `np.random.seed(42)`, then `np.random.normal(50, 15, 28)` | — | 0–27 | 28 of 28 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `BMC-Health-Services-Research-2026-PMC13202737-10.1186--s12913-025-13517-8-pacu-admissions.csv` | Table 10 transcribed from the article XML, with the paper's column names and the Mean and SD rows |
| `replay.py` | regenerates Table 10 with NumPy only, compares every cell, writes `compare.csv`, exits non-zero on a mismatch |
| `compare.csv` | published, generated (exact) and difference for each cell |
| `checks.py` | the supporting observations above |
| `screen/` | `table11.csv` (Table 11's two columns) and the `rngdetect screen` result for it |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research was supported by the Science and Technology Program of the Jiangxi Provincial Health and Wellness Commission under grant number (202210540) and the 2024 Special Funds for Postgraduate Innovation in Jiangxi Province (YC2024-S171). No commercial entity was involved. There were no other sponsors. The funding agency had no role in the study design, data collection, analysis and interpretation, or manuscript preparation. Data and materials generated and/or analyzed during this study will be made available to the corresponding authors upon reasonable request."
