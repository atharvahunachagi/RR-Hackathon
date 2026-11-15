# SupeRR Pressure Intelligence — Initial Exploratory Analysis Report
*Comprehensive Baseline Distributions across Batting, Bowling, and Match Context*

> [!WARNING]
> These exploratory metrics represent baseline, unweighted observations. Death-over performance and overall career strike rates do NOT automatically equate to pressure or clutch reliability. Pressure modeling will be dynamically formulated in Phase 2.

---

## 1. Batting Exploratory Landscape

### Top 15 Run Scorers (Min. 150 Balls Faced)

| Player Name | Runs | Balls Faced | Strike Rate | Batting Average | Fours | Sixes | Dot % | Boundary Runs % |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| **Suryakumar Yadav** | 4,595.0 | 2,761.0 | **166.43** | 38.61 | 432.0 | 248.0 | 32.2% | 70.0% |
| **Jos Buttler** | 4,396.0 | 2,829.0 | **155.39** | 41.08 | 431.0 | 204.0 | 34.3% | 67.1% |
| **Abhishek Sharma** | 4,332.0 | 2,317.0 | **186.97** | 33.32 | 420.0 | 283.0 | 34.7% | 78.0% |
| **Shubman Gill** | 4,050.0 | 2,711.0 | **149.39** | 40.5 | 407.0 | 142.0 | 31.1% | 61.2% |
| **Namboori Tilak Varma** | 3,596.0 | 2,515.0 | **142.98** | 39.96 | 275.0 | 172.0 | 31.4% | 59.3% |
| **Virat Kohli** | 3,567.0 | 2,456.0 | **145.24** | 46.93 | 344.0 | 124.0 | 29.7% | 59.4% |
| **Ishan Kishan** | 3,529.0 | 2,411.0 | **146.37** | 30.42 | 368.0 | 157.0 | 37.0% | 68.4% |
| **Sanju Samson** | 3,451.0 | 2,232.0 | **154.61** | 31.66 | 320.0 | 187.0 | 35.2% | 69.6% |
| **Nicholas Pooran** | 3,098.0 | 1,973.0 | **157.02** | 32.27 | 210.0 | 222.0 | 36.3% | 70.1% |
| **Yashasvi Jaiswal** | 2,927.0 | 1,872.0 | **156.36** | 35.27 | 350.0 | 129.0 | 39.2% | 74.3% |
| **Shreyas Iyer** | 2,856.0 | 1,865.0 | **153.14** | 36.62 | 237.0 | 134.0 | 28.9% | 61.3% |
| **Lokesh Rahul** | 2,854.0 | 2,018.0 | **141.43** | 43.24 | 246.0 | 123.0 | 32.3% | 60.3% |
| **Phil Salt** | 2,782.0 | 1,643.0 | **169.32** | 36.61 | 294.0 | 138.0 | 33.3% | 72.0% |
| **Hardik Pandya** | 2,725.0 | 1,924.0 | **141.63** | 30.28 | 234.0 | 120.0 | 33.3% | 60.8% |
| **Mitchell Marsh** | 2,709.0 | 1,724.0 | **157.13** | 35.18 | 246.0 | 162.0 | 37.6% | 72.2% |

---

## 2. Bowling Exploratory Landscape

### Top 15 Wicket Takers (Min. 150 Legal Deliveries)

| Player Name | Overs | Runs Conceded | Wickets Taken | Economy Rate | Bowling Average | Strike Rate | Dot % | Boundary Conceded % |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| **Arshdeep Singh** | 534.5 | 4,882.0 | **194.0** | **9.13** | 25.16 | 16.53 | 38.0% | 22.0% |
| **Rashid Khan** | 457.8 | 3,403.0 | **153.0** | **7.43** | 22.24 | 17.95 | 34.1% | 12.9% |
| **Varun Chakravarthy** | 354.7 | 2,833.0 | **135.0** | **7.99** | 20.99 | 15.76 | 37.9% | 16.2% |
| **Wanindu Hasaranga** | 339.2 | 2,693.0 | **133.0** | **7.94** | 20.25 | 15.3 | 33.5% | 14.8% |
| **Ravi Bishnoi** | 387.8 | 3,237.0 | **124.0** | **8.35** | 26.1 | 18.77 | 35.7% | 17.0% |
| **Yuzvendra Chahal** | 356.3 | 3,071.0 | **124.0** | **8.62** | 24.77 | 17.24 | 29.2% | 15.7% |
| **Axar Patel** | 445.0 | 3,512.0 | **120.0** | **7.89** | 29.27 | 22.25 | 35.2% | 15.7% |
| **Kuldeep Yadav** | 319.0 | 2,557.0 | **118.0** | **8.02** | 21.67 | 16.22 | 33.0% | 14.3% |
| **Bhuvneshwar Kumar** | 370.2 | 3,069.0 | **115.0** | **8.29** | 26.69 | 19.31 | 40.5% | 19.2% |
| **Jason Holder** | 321.3 | 2,892.0 | **109.0** | **9.0** | 26.53 | 17.69 | 32.7% | 19.3% |
| **Josh Hazlewood** | 246.0 | 2,037.0 | **98.0** | **8.28** | 20.79 | 15.06 | 43.8% | 20.6% |
| **Harshal Patel** | 273.8 | 2,547.0 | **96.0** | **9.3** | 26.53 | 17.11 | 31.1% | 19.7% |
| **Maheesh Theekshana** | 377.5 | 2,932.0 | **93.0** | **7.77** | 31.53 | 24.35 | 33.5% | 15.1% |
| **Mitchell Santner** | 289.5 | 2,155.0 | **87.0** | **7.44** | 24.77 | 19.97 | 36.4% | 13.8% |
| **Mohammed Siraj** | 301.0 | 2,660.0 | **86.0** | **8.84** | 30.93 | 21.0 | 43.0% | 21.9% |

---

## 3. Innings Phase Baselines (Overall Dataset)

### Batting Breakdown
| Innings Phase | Deliveries | Runs Off Bat | Balls Faced | Strike Rate | Dot Ball % | Wickets Lost |
|:---|:---|:---|:---|:---|:---|:---|
| **Powerplay** | 64,008 | 83,680.0 | 61,696.0 | **135.63** | 46.7% | 2863.0 |
| **Middle** | 92,499 | 118,884.0 | 89,552.0 | **132.75** | 32.7% | 4389.0 |
| **Death** | 44,454 | 66,942.0 | 42,003.0 | **159.37** | 32.3% | 3616.0 |

### Bowling Breakdown
| Innings Phase | Legal Balls | Runs Conceded | Wickets Taken | Economy Rate | Bowling Strike Rate | Sixes Conceded |
|:---|:---|:---|:---|:---|:---|:---|
| **Powerplay** | 61,441.0 | 86,950.0 | 2772.0 | **8.49** | 22.16 | 3462.0 |
| **Middle** | 89,280.0 | 122,582.0 | 4236.0 | **8.24** | 21.08 | 5447.0 |
| **Death** | 41,690.0 | 69,978.0 | 3253.0 | **10.07** | 12.82 | 3901.0 |

---

## 4. Match Context & Situational Dynamics

- **Target Distributions**: Mean target = **173.9 runs**, Median = **174.0 runs**, Std Dev = **40.9 runs** (Range: 2.0 to 304.0).
- **Match Stakes**: 852 regular league / bilateral fixtures vs **31 high-stakes Knockout / Playoff matches**.
- **Top Host Countries**: India (425 matches), UAE (69 matches), New Zealand (52 matches), UK (49 matches), West Indies (44 matches).
