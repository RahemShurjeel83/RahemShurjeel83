<div align="center">

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="art/dots-dark-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="art/dots-light-still.svg">
  <source media="(prefers-color-scheme: dark)" srcset="art/dots-dark.svg">
  <img src="art/dots-light.svg" width="100%" alt="I ask data awkward questions, then check if the answer is just luck. Hundreds of dots from real data rearrange into a question mark and three charts.">
</picture>

### Three questions. Place your bet, then open it.

</div>

<br>

<a href="https://github.com/RahemShurjeel83/Should-I-panic"><img src="art/panic.svg" width="100%" alt="Question 1: Can you predict the battery of a car you have never seen? A car drives through snow while its battery drains."></a>

<details>
<summary><b>I bet yes</b></summary>
<br>

**You win, with a small asterisk.** On cars it had never seen, a simple model missed the arrival level by 1.3 battery points on average. The best rule of thumb missed by 1.6. With only seven cars, that lead could still be luck.

[**Drive it yourself**](https://rahemshurjeel83.github.io/Should-I-panic/) · [Code](https://github.com/RahemShurjeel83/Should-I-panic)
</details>

<details>
<summary><b>I bet no</b></summary>
<br>

**Not this time, but keep your doubts.** The average miss was only 1.3 battery points. On trips over 100 km, though, it grows to about 6, and that is where people actually panic.

[**Drive it yourself**](https://rahemshurjeel83.github.io/Should-I-panic/) · [Code](https://github.com/RahemShurjeel83/Should-I-panic)
</details>

<br>

<a href="https://github.com/RahemShurjeel83/FinSight"><img src="art/news.svg" width="100%" alt="Question 2: Does news move stock prices, or follow them? Two lines show average prices before and after good and bad news."></a>

<details>
<summary><b>I bet news moves prices</b></summary>
<br>

**The data doesn't back you.** Across 64,249 headlines, today's news had no clear link with tomorrow's price. One extra check out of five did find a tiny one, and it is reported too.

[**Pick a company**](https://finsight-ddr8bqnmt8tsaohyfeexad.streamlit.app/) · [Code and Power BI dashboard](https://github.com/RahemShurjeel83/FinSight)
</details>

<details>
<summary><b>I bet news follows prices</b></summary>
<br>

**Closer, by a whisker.** News followed prices slightly more than it came before them. The effect is very small, and a second way of scoring the headlines did not confirm it.

[**Pick a company**](https://finsight-ddr8bqnmt8tsaohyfeexad.streamlit.app/) · [Code and Power BI dashboard](https://github.com/RahemShurjeel83/FinSight)
</details>

<br>

<a href="https://github.com/RahemShurjeel83/Pakistan-Floods-Equity-Analysis"><img src="art/floods.svg" width="100%" alt="Question 3: Were poorer districts more exposed to floods? Circles grow with the share of people exposed in 119 districts."></a>

<details>
<summary><b>I bet yes</b></summary>
<br>

**It sounds right, but it didn't show up.** Across 119 districts there was no clear link between poverty and flood exposure, in four versions of the test. Rain was the strong signal.

[**Open the map**](https://rahemshurjeel83.github.io/Pakistan-Floods-Equity-Analysis/) · [Code](https://github.com/RahemShurjeel83/Pakistan-Floods-Equity-Analysis)
</details>

<details>
<summary><b>I bet no</b></summary>
<br>

**You win.** No clear link in any version of the test. Still, nine districts are both very poor and very exposed however the lines are drawn, and those are the ones to look at first.

[**Open the map**](https://rahemshurjeel83.github.io/Pakistan-Floods-Equity-Analysis/) · [Code](https://github.com/RahemShurjeel83/Pakistan-Floods-Equity-Analysis)
</details>

<br>

<div align="center">

### I keep the receipts

<img src="art/receipt.svg" width="100%" alt="A shop receipt of claims: beats a rule of thumb by 19 percent, with an 8 in 100 chance it was luck; range that should hold 75 percent held 74.6; news predicts prices, no link; price move predicts news, 0.046; poverty links to flooding, no link; rain links to flooding, plus 7.5 points per 100 mm. Total certainty: never 100 percent.">

### Tools, and where to catch them in use

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="art/tools-dark.svg">
  <img src="art/tools-light.svg" width="100%" alt="Which tool was used in which project: Python, pandas, statistics, tests, SQL, machine learning, maps, Power BI, dashboards, JavaScript, React, Node and MongoDB.">
</picture>

[Should I panic?](https://github.com/RahemShurjeel83/Should-I-panic) · [FinSight](https://github.com/RahemShurjeel83/FinSight) · [Pakistan floods](https://github.com/RahemShurjeel83/Pakistan-Floods-Equity-Analysis) · [FarmLink](https://github.com/RahemShurjeel83/Farmlink-2024) · [Movie picks](https://github.com/RahemShurjeel83/Movie-Recommendation-System)

</div>

<br>

<details>
<summary>How this page is made</summary>
<br>

No widgets and no image services. [`build.py`](build.py) draws every picture from the numbers in [`data/`](data), so the dots at the top are the actual trips, price moves and districts.

Data credits: [electric car trips](https://github.com/TUMFTM/electric-vehicle-uds-dataset), Technical University of Munich, CC BY-NC 4.0 (turned into trips) · [FNSPID headlines](https://huggingface.co/datasets/Zihan1004/FNSPID), CC BY-NC 4.0 (averages only) · [flood exposure](https://unosat.org/products/3346), UNOSAT · poverty, [Pakistan MPI Report 2019-20](https://ophi.org.uk/Publications/National-MPI/Pakistan-MPI-2019%E2%80%9320) · district positions from [OCHA borders](https://data.humdata.org/dataset/cod-ab-pak), CC BY 3.0 IGO. Non-commercial use only. Fonts: Bricolage Grotesque and Martian Mono, SIL OFL 1.1.
</details>
