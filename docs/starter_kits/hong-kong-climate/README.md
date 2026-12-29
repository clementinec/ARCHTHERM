---
title: "Hong Kong Climate Summary"
format:
  html:
    code-tools: false
---

The numbers and charts behind Sessions 1 to 3 and A1. Use them if you do not want to open a weather file yourself.

## Files

| File | What it holds |
|---|---|
| [`hk_summary.csv`](hk_summary.csv) | one row per weather file: average and highest temperature, very hot days, hot nights, longest run of hot nights, and cool night hours |
| [`hk_monthly_median.csv`](hk_monthly_median.csv) | month by month: daily low, average and high, dew point, humidity and wind (median of five climate models) |
| [`build_hk_figures.py`](build_hk_figures.py) | draws the two charts below |

![](../../assets/figures/hk-hot-nights.svg){fig-alt="Hot nights per year in Hong Kong by decade, for two emission scenarios and five climate models"}

![](../../assets/figures/hk-monthly-climate.svg){fig-alt="Monthly average daily low to high temperature and dew point for Hong Kong in the 2020s"}

## What The Words Mean

- **Hot night:** the temperature never falls below 28 °C.
- **Very hot day:** the temperature reaches 33 °C or more.
- **Cool night hours:** hours below 26 °C between 10 pm and 7 am, May to October, out of 1,656.
- **ssp245 / ssp585:** middle and high emission scenarios.

## Where The Numbers Come From

40 Hong Kong weather files: five climate models, two scenarios, four decades. They were made with the sAMY method (Guo and He, 2026, *Energy and Buildings* 364, 117508).

**The weather files are not here yet: link update pending. The sAMY Grasshopper plug-in is tentative (TBU).**

## Limits To State In A1

- These are **typical** years. The worst heatwaves are left out by design.
- **They run low on hot nights.** The files give about 35 a year for the 2020s. The Hong Kong Observatory counted [50](https://www.hko.gov.hk/en/wxinfo/pastwx/2020/ywx2020.htm), [61](https://www.hko.gov.hk/en/wxinfo/pastwx/2021/ywx2021.htm), [52](https://www.hko.gov.hk/en/wxinfo/pastwx/2022/ywx2022.htm), [56](https://www.hko.gov.hk/en/wxinfo/pastwx/2023/ywx2023.htm), [50](https://www.hko.gov.hk/en/wxinfo/pastwx/2024/ywx2024.htm) and [54](https://www.hko.gov.hk/en/wxinfo/pastwx/2025/ywx2025.htm) in 2020 to 2025.
- In testing against station records, the files gave Hong Kong only about three-quarters of the station's hottest hours. Real extremes are likely to be hotter.
- The climate-model cells nearest Hong Kong are partly over sea, which softens the warming.
- They describe an open station, not your street.

Use them to **compare** decades. Do not quote them as a forecast for a particular year.
