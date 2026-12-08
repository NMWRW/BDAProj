# Forecasting Stock Volatility from Changes in SEC Disclosures Using NLP

Build the deck in PowerPoint using the standard widescreen (16:9) size. **Content** is the on-screen copy. **Visual** identifies the original paper figure or table and how to place it. Paste the spoken paragraphs into PowerPoint’s Notes pane and keep the following question and answer there for discussion. For PDF figures, export the single figure page as a high-resolution PNG before inserting it. [Paper PDF](../paper/paper.pdf)

## Slide 1 — Title

**Slide layout:** Title Slide

**Content:**

- Forecasting Stock Volatility from Changes in SEC Disclosures Using NLP
- Samuel Maldonado, Martina Kuzenski, and Nicole White
- Towson University

**Visual:** Use the paper’s title and author block as centered text. [Paper, p. 1](../paper/paper.pdf#page=1)

**Speaker notes:** A company might use almost the same language in its annual report year after year. But sometimes it adds a new risk or changes the explanation for a jump in revenue. We wanted to see whether those edits could help us forecast how much the company’s stock would move after the report became public.

**Likely question for Q&A:** **What does NLP stand for?** Natural language processing. Here, it means turning written passages into numbers so we can compare them and use those comparisons in a forecast.

## Slide 2 — Abstract

**Slide layout:** Title and Content

**Content:**

- Compare paragraphs across consecutive annual reports
- Test two ways of measuring changes in the text
- Holdout error fell from **9.64 to 7.90 percentage points** with TF-IDF
- Sentence-BERT reached **9.73 percentage points**

**Visual:** Use large type for the three scores reported in the abstract. The full comparison by year appears on Slide 22. [Paper abstract, p. 1](../paper/paper.pdf#page=1)

**Speaker notes:** Here’s the short version. We started with a forecast based on how much the stock had been moving before the filing. Then we added information about what changed in the annual report. The method based on words and phrases, called TF-IDF, gave us the lowest average error. We tested on ten annual filings, so the size of that sample matters when we interpret the result.

**Likely question for Q&A:** **What does an error of 7.90 percentage points mean?** On average, the TF-IDF forecast was 7.90 percentage points away from the observed annualized volatility. A forecast of 32% against an observed 40% would contribute an error of 8 percentage points.

## Slide 3 — Introduction

**Slide layout:** Title and Content

**Content:**

- Financial statements report figures such as revenue and earnings
- Management’s Discussion and Analysis (MD&A) explains financial results and operating conditions
- Risk Factors describes exposures that could affect the business
- Year-over-year edits can reveal what the company is discussing differently

**Visual:** Text only.

**Speaker notes:** The numbers tell us a lot about what happened. The written sections give us more context. Management might explain why costs rose, or the Risk Factors section might introduce a supply chain concern. We compare each company with its own prior-year report so we can see which parts of the discussion have changed.

**Likely question for Q&A:** **Why compare a company with itself?** Companies repeat their own product names, business terms, and reporting language. The prior-year report gives us a reference point for changes within that company.

## Slide 4 — Related Work

**Slide layout:** Title and Content

**Content:**

- **Farimani et al.** reviewed financial NLP, including work using news and social media
- **Gupta et al.** used changes in SEC filings to predict financial indicators
- **Rekabsaz et al.** used 10-K Risk Factors and stock history to forecast volatility
- **Reimers and Gurevych** introduced Sentence-BERT for comparing text by meaning

**Visual:** Text only. The citations appear together on Slide 26. [Paper, pp. 1–2](../paper/paper.pdf#page=1)

**Speaker notes:** Earlier studies showed several ways to bring text into financial forecasting. The closest comparison is the Rekabsaz study, which used annual Risk Factors and stock data to predict volatility. We look at both Risk Factors and MD&A, and our starting point is what changed between two reports from the same company. We use two representations to see how each one picks up those changes.

**Likely question for Q&A:** **What’s distinctive about this setup?** It aligns paragraphs across consecutive 10-Ks in both sections and tests whether those changes improve a forecast that already uses recent realized volatility.

## Slide 5 — Problem Statement

**Slide layout:** Title and Content

**Content:**

- Can changes in 10-K paragraphs improve forecasts of stock volatility after filing?
- Starting point — a forecast using recent realized volatility
- Target — annualized volatility over the first 20 daily returns after filing
- Compare all three models on the same held-out filings

**Visual:** Text only.

**Speaker notes:** Imagine the annual report has just become public. We already know how much the stock was moving in the days leading up to it. Our question is whether reading what changed in the report helps us estimate how much the stock will move over the next several weeks. Volatility measures the size of those fluctuations, so an increase and a decrease can both contribute to it.

**Likely question for Q&A:** **Does the forecast tell you whether the price will rise or fall?** It estimates how widely daily returns will fluctuate. Price direction would require a different target.

## Slide 6 — Data Sources: SEC EDGAR Filings

**Slide layout:** Title and Content

**Content:**

- **100 filings from five issuers**
- **25 annual 10-Ks** and **75 quarterly 10-Qs**
- Five annual and fifteen quarterly filings per issuer

**Visual:** Recreate Table I as an editable PowerPoint table with CIK, ticker, 10-K count, and 10-Q count. Preserve the leading zeros in the CIK column. [Table I, p. 2](../paper/paper.pdf#page=2)

**Speaker notes:** We downloaded filings for Amazon, NVIDIA, Tesla, Meta, and Alphabet from the SEC’s EDGAR system. Each company contributes five annual reports and fifteen quarterly reports. That gives us a hundred filings to inspect. When we get to the forecasting experiment, you’ll see why we use the annual reports for that part.

**Likely question for Q&A:** **What are CIKs and accession numbers?** A CIK identifies the issuer. An accession number identifies an individual SEC submission, so we can trace an extract back to a specific filing.

## Slide 7 — Data Sources: Financial Market Data

**Slide layout:** Two Content

**Content:**

- Twelve Data supplied **5,880 split-adjusted daily closes**
- **Before filing** — last 21 closes measure recent volatility
- **After filing** — first 21 closes measure the target
- The filing-day close is excluded

**Visual:** Put Table II on the right. Retain the row counts and date ranges, and highlight NVIDIA’s shorter price history. [Table II, p. 2](../paper/paper.pdf#page=2)

**Speaker notes:** We take twenty-one recorded closing prices on each side of the filing date. Twenty-one prices give us twenty daily changes because each change uses two consecutive prices. We take the standard deviation of those log returns and put it on an annual scale. The earlier window gives the model an input, and the later window tells us what actually happened.

**Likely question for Q&A:** **Why skip the filing-day close?** With a date-based cutoff, we leave that trading day out so the two windows sit strictly before and after the public filing date. Annualizing uses the square root of 252 to express the short-window estimate on a common scale.

## Slide 8 — Methodology: Workflow and Data Acquisition

**Slide layout:** Title Only with a full-width figure

**Content:**

- Use the fiscal report date to find the prior-year filing
- Use the public filing date to place the price windows

**Visual:** Insert Figure 1. Use the two lines as short callouts above the figure and point to the filings and prices paths while speaking. [Figure 1](../paper/figures/methodology-workflow-v3.png)

**Speaker notes:** Follow the top of the diagram for the filings and the bottom for the prices. On the filing side, we save the original SEC documents and a record of where each one came from. The fiscal report date tells us which periods to compare. The public filing date tells us where to put the price windows. Those two paths come together when we build the forecasts.

**Likely question for Q&A:** **Could someone trace a text feature back to the original filing?** Yes. The acquisition manifest records the source URL, accession number, dates, and file checksum. The parser also records how it located each section.

## Slide 9 — Methodology: Document Parsing

**Slide layout:** Title and Content

**Content:**

- Use the filing form, part, and item to locate each section
- Keep narrative paragraphs and save structured financial tables separately
- Record the evidence used to set section boundaries

**Visual:** Place Figure 2 across the top of the content area. Below it, place the section identifiers on the left and the extracted Meta example on the right. [Figure 2](../paper/figures/document-parsing.png) · [Table III, p. 3](../paper/paper.pdf#page=3) · [Table XII, p. 9](../paper/paper.pdf#page=9)

| Section | Annual 10-K | Quarterly 10-Q |
| --- | --- | --- |
| MD&A | Part II, Item 7 | Part I, Item 2 |
| Risk Factors | Part I, Item 1A | Part II, Item 1A |

| Meta 10-K, February 3, 2022 | Words | Opening text |
| --- | ---: | --- |
| MD&A | 9,782 | “You should read the following discussion of our…” |
| Risk Factors | 26,157 | “Certain factors may have a material adverse effect on our business…” |

**Speaker notes:** A filing is a long HTML page, and the same heading can appear in the table of contents and in the actual text. The parser checks links, formatting, and surrounding text to find the section. Risk Factors is Item 1A in both forms, but it appears in a different part. The Meta example shows the opening lines and word counts we get once we’ve found the two sections.

**Likely question for Q&A:** **What happens to numbers inside the narrative?** Numbers in ordinary sentences stay. If a layout table holds prose, that prose stays too. Structured numeric grids are saved separately.

## Slide 10 — Methodology: Extraction Audit

**Slide layout:** Two Content

**Content:**

- **200 sections audited** against the source HTML
- Both sections extracted from all **100 filings**
- Zero flags across the reported checks for the pilot sample

**Visual:** Recreate Table IV on the right. Keep the four form-and-section columns and emphasize the final row of audited counts. [Table IV, p. 4](../paper/paper.pdf#page=4)

**Speaker notes:** Before modeling anything, we checked the extracts against the original filings. We looked for missing prose, extra blocks, numeric grids that slipped into the text, and unclear section boundaries. Both sections were present in every filing, and the audit turned up zero flags on the reported checks. This gives us a way to judge the quality of the inputs for these five companies.

**Likely question for Q&A:** **Would the parser work as reliably for other issuers?** The audit covers these five issuers. A broader test would need filings with different layouts, heading conventions, and ways of referring to other sections.

## Slide 11 — Methodology: Coverage and Section Length

**Slide layout:** Title and Content

**Content:**

- MD&A and Risk Factors are available across both forms in the sample
- Annual MD&A tends to be longer than quarterly MD&A

**Visual:** Enlarge Figure 3 so both panels are readable. Use Tables V–VII for the on-slide coverage and length summaries. [Figure 3](../paper/figures/mdna-coverage-length.pdf) · [Tables V and VI, p. 4](../paper/paper.pdf#page=4) · [Table VII, p. 5](../paper/paper.pdf#page=5)

**Speaker notes:** The left panel shows how many annual and quarterly reports we extracted in each publication year. The right panel shows the range of MD&A lengths. Annual reports generally have longer discussions, though the ranges overlap. When we compare reports, we keep the form the same and use similarity scores and proportions so the features are easier to compare across sections of different lengths.

**Likely question for Q&A:** **Can a longer section still look more changed?** Length and structure can influence how text breaks into chunks. Using measures such as the share of unmatched chunks helps put sections of different lengths on a more comparable scale.

## Slide 12 — Methodology: Short Quarterly Risk References

**Slide layout:** Two Content

**Content:**

- **17** quarterly Risk Factors sections point to an annual report in 100 words or fewer
- All **17** matched the original filing text

**Visual:** Put Figure 4 on the left and the audit summary and excerpts on the right. [Figure 4](../paper/figures/quarterly-risk-references.pdf) · [Tables XIII and XIV, p. 9](../paper/paper.pdf#page=9)

| Issuer | Short extracts matching source | Also cite Legal Proceedings |
| --- | ---: | ---: |
| Alphabet | 8 of 8 | 3 |
| Tesla | 9 of 9 | 0 |

| Latest flagged 10-Q | Words | Excerpt |
| --- | ---: | --- |
| Alphabet, Oct. 30, 2025 | 96 | “…described in Part I, Item 1A, ‘Risk Factors’ in our Annual Report on Form 10-K…” |
| Tesla, Oct. 22, 2026 | 52 | “…factors discussed in Part I, Item 1A, Risk Factors in our Annual Report on Form 10-K…” |

**Speaker notes:** Some quarterly reports send readers back to the annual Risk Factors section. We checked all seventeen short references against the original filings and kept them as written. Three of the Alphabet filings also point to Legal Proceedings in the same quarterly report. A short cross-reference and a full annual risk discussion are different kinds of text, which is one reason we keep the forecast comparison annual.

**Likely question for Q&A:** **Does a short reference mean the parser missed the section?** The source check confirmed the extracted Item 1A text in all seventeen cases. Both excerpts on the slide show the reference to the annual report in the original quarterly text.

## Slide 13 — Methodology: Common and Rare MD&A Terms

**Slide layout:** Two Content

**Content:**

- “Financial statements” appeared in every annual and quarterly filing in the sample
- Many of the **37,509** exploratory TF-IDF features appeared in few filings
- TF-IDF gives more weight to terms that are relatively uncommon across documents

**Visual:** Put Figure 5 on the right and use the first line as a callout from Table VIII. The horizontal axis counts filings containing a feature, and the vertical axis counts features on a log scale. [Figure 5](../paper/figures/mdna-vocabulary.pdf) · [Table VIII, p. 5](../paper/paper.pdf#page=5)

**Speaker notes:** Some phrases show up almost everywhere in financial reports. “Financial statements” appears in every filing in this sample. Other words and phrases occur in only a handful of reports. TF-IDF uses that difference when it decides how much weight to give a term. A phrase can stand out because it appears often in one passage and less often across the collection.

**Likely question for Q&A:** **Did the forecasting models learn those 37,509 features from the full dataset?** That count describes the exploratory analysis. For forecasting, the TF-IDF vocabulary and weights were learned separately using only the training text for each split.

## Slide 14 — Methodology: Issuer-Specific Language

**Slide layout:** Two Content

**Content:**

- Reports from the same issuer tend to share more wording
- Distinctive two-word phrases often reflect the issuer’s business

**Visual:** Put Figure 6 on the left and Figure 7 on the right. Keep Figure 7’s annual and quarterly panels together. [Figure 6](../paper/figures/mdna-similarity.pdf) · [Figure 7](../paper/figures/mdna-distinctive-phrases.pdf)

**Speaker notes:** On the left, each square compares the wording of two reports. The brighter blocks along the diagonal group filings from the same company. On the right, you can see examples of phrases that carry more weight for one company than for its peers. That’s why we look at changes against a company’s own earlier report. We want to see what shifted within the company’s usual language.

**Likely question for Q&A:** **How were the distinctive phrases picked?** For each issuer and form, the paper chose the two adjacent-word phrases with the largest gap between the issuer’s average TF-IDF weight and its peers’ average weight.

## Slide 15 — Methodology: Risk Mentions in MD&A

**Slide layout:** Two Content

**Content:**

- Selected risk terms are counted per 1,000 words
- Mention rates vary by company and filing date
- Different wording can describe the same exposure

**Visual:** Enlarge Figure 8 on the right. Point to the supply chain panel as one example of an exact-term count over time. [Figure 8](../paper/figures/mdna-risk-mentions.pdf)

**Speaker notes:** This chart tracks selected terms, such as “supply chain,” over time. We divide by the length of the section, so a longer report doesn’t automatically get a higher rate. The chart tells us how often a particular phrase appears. A company can also discuss the same exposure in different words, which gives us a reason to try a method that compares meaning.

**Likely question for Q&A:** **Does a higher mention rate mean the company faced more risk?** The rate measures how often the filing used that wording. The surrounding passage and other evidence are needed to judge whether the underlying risk changed.

## Slide 16 — Methodology: Year-Over-Year Wording Changes

**Slide layout:** Two Content

**Content:**

- Match the same issuer and form to the prior fiscal year, within 14 days of the target period end
- **80** MD&A pairs and **20** annual Risk Factors pairs
- A larger cosine distance indicates a larger shift in weighted wording

**Visual:** Place Figures 9 and 10 side by side above the table of the five largest annual Risk Factors distances. Keep both chart scales and highlight the first table row as the example to discuss. [Figure 9](../paper/figures/mdna-year-over-year.pdf) · [Figure 10](../paper/figures/annual-risk-change.pdf) · [Table XVI, p. 10](../paper/paper.pdf#page=10)

| Current filing | Risk Factors distance | Two-word phrases absent from the prior filing |
| --- | ---: | --- |
| NVDA, Feb. 24, 2023 | **0.141** | new license, ai cloud, license requirements |
| NVDA, Feb. 21, 2024 | 0.091 | corporate sustainability, software services, integrators distributors |
| GOOGL, Feb. 3, 2023 | 0.088 | tensions armed, geopolitical tensions, armed conflicts |
| TSLA, Jan. 29, 2026 | 0.067 | product goals, performance award, ceo performance |
| NVDA, Feb. 26, 2025 | 0.055 | diffusion ifr, ai diffusion, covered products |

**Speaker notes:** For each filing, we look back one year from the fiscal period end and find the closest earlier report of the same form. We allow up to fourteen days around that target date. The higher points on these charts show larger wording changes. One of the largest Risk Factors changes was in NVIDIA’s 2023 filing, where new phrases included “license requirements.”

**Likely question for Q&A:** **What is cosine distance here?** It’s one minus the cosine similarity of two TF-IDF vectors. A value closer to zero means the weighted wording was more similar. The phrases in the table give us a place to start reading the original filing to see what changed.

## Slide 17 — Methodology: Wording Changes and Volatility

**Slide layout:** Two Content

**Content:**

- **75 of 80** matched MD&A filings had a complete post-filing price window
- Similar amounts of wording change accompanied widely different volatility outcomes

**Visual:** Enlarge Figure 11 on the right. Direct attention to the vertical spread of points at similar horizontal positions. [Figure 11](../paper/figures/mdna-change-volatility.pdf)

**Speaker notes:** Each dot is a matched filing. Moving to the right means the wording changed more, and moving up means the stock moved around more after filing. If you look at dots that are close together from left to right, some are still far apart vertically. That spread is why we test whether text adds anything to a forecast that already uses recent price behavior.

**Likely question for Q&A:** **Can we tell from this chart whether disclosure edits caused volatility?** The chart describes how wording changes and volatility appear together in this sample. Many other events can affect prices during the post-filing window, and the forecast experiment asks whether the text helps prediction.

## Slide 18 — Methodology: Earlier Whole-Section Forecast

**Slide layout:** Two Content

**Content:**

- Forecast from the current annual report using MD&A, Risk Factors, or both
- **15** training filings and **10** held-out filings
- Best text score **11.29** versus **12.88** for the training-median baseline
- Errors are in annualized percentage points

**Visual:** Put Figure 12 on the left and the filing-level predictions on the right. Label the chart in error percentage points and the predictions in annualized percent. Group the rows by year and highlight the constant median forecast. [Figure 12](../paper/figures/whole-section-forecast-error.pdf) · [Table IX, p. 7](../paper/paper.pdf#page=7) · [Table XVIII, p. 10](../paper/paper.pdf#page=10)

| Filing | Observed | Median | MD&A | Risk | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| META 2025 | 24.45 | 37.88 | 37.86 | 37.95 | 37.89 |
| TSLA 2025 | 57.23 | 37.88 | 47.59 | 48.92 | 48.24 |
| GOOGL 2025 | 24.32 | 37.88 | 34.76 | 35.39 | 35.00 |
| AMZN 2025 | 26.60 | 37.88 | 32.68 | 32.92 | 32.78 |
| NVDA 2025 | 63.23 | 37.88 | 43.87 | 42.91 | 43.42 |
| META 2026 | 26.13 | 37.88 | 37.74 | 37.88 | 37.79 |
| TSLA 2026 | 31.41 | 37.88 | 47.43 | 48.18 | 47.80 |
| GOOGL 2026 | 24.46 | 37.88 | 35.05 | 35.63 | 35.28 |
| AMZN 2026 | 26.59 | 37.88 | 33.37 | 32.98 | 33.17 |
| NVDA 2026 | 35.04 | 37.88 | 44.00 | 43.07 | 43.56 |

**Speaker notes:** We first took the current report and asked whether the words in either full section could forecast volatility. The table shows the baseline predicting 37.88% for every filing, while the text forecasts vary. All three text models beat that baseline on average, with similar errors. Next, we asked whether changes from the prior year could improve a forecast that already used recent volatility.

**Likely question for Q&A:** **Can we directly attribute the later 7.90 score to using paragraphs?** The experiments have different inputs, baselines, and training setups. The direct test of the paragraph features compares 7.90 with 9.64 inside the same experiment.

## Slide 19 — Methodology: Filing Pairs and Paragraphs

**Slide layout:** Two Content

**Content:**

- **20 eligible annual pairs** with both text sections and complete price windows for the current filing
- Same text chunks for both methods, starting from blocks of at least 10 words
- **TF-IDF** weighs words and two-word phrases
- **Sentence-BERT** represents meaning using a pretrained encoder

**Visual:** Use the “Pair annual filings” and “20 eligible annual filing pairs” portions of Figure 1 on the left. Put the first five matched filings on the right with the price windows for each current filing. [Figure 1](../paper/figures/methodology-workflow-v3.png) · [Table XV, p. 9](../paper/paper.pdf#page=9)

| Current filing | Pre-filing volatility | Post-filing volatility |
| --- | ---: | ---: |
| TSLA, Jan. 31, 2023 | 89.65% | 59.94% |
| META, Feb. 2, 2023 | 31.10% | 37.88% |
| AMZN, Feb. 3, 2023 | 41.65% | 25.92% |
| GOOGL, Feb. 3, 2023 | 39.52% | 42.03% |
| NVDA, Feb. 24, 2023 | 72.10% | 37.78% |

**Speaker notes:** The annual experiment uses twenty pairs. Take the first row, Tesla. We compare the January 2023 report with its prior-year report, then measure volatility on either side of the January 2023 filing date. We split long passages to fit the encoder’s 256-token limit, and both methods get the same pieces of text. TF-IDF represents the words and phrases, while Sentence-BERT can bring differently worded passages on the same topic closer together.

**Likely question for Q&A:** **Was Sentence-BERT trained on these filings?** The study used a frozen, general-purpose `all-MiniLM-L6-v2` encoder. Its weights stayed fixed. The TF-IDF vocabulary and weights were fitted using the training pairs in each split.

## Slide 20 — Methodology: Paragraph Alignment and Change Features

**Slide layout:** Two Content

**Content:**

- Pair identical chunks first
- Match remaining chunks one-to-one when similarity exceeds **0.50**
- Per section, record mean and maximum matched distance plus unmatched shares in both reports
- **Eight change features** across MD&A and Risk Factors

**Visual:** Enlarge the “Align paragraphs within each section” panel from Figure 1 on the right. Point to the paired and unpaired blocks as you describe the four features. [Figure 1](../paper/figures/methodology-workflow-v3.png)

**Speaker notes:** We do the matching separately within each section. Identical passages are paired first. For the rest, we look for the set of one-to-one matches with the strongest total score above the cutoff. Then we summarize how different the matched passages were and how many passages were left without a match on each side. That gives us the same four measurements for each section.

**Likely question for Q&A:** **Does an unmatched paragraph prove that information was added or removed?** It’s a candidate for review. Rewording, differences in where chunks begin or end, and the 0.50 cutoff can also leave a chunk unmatched. If there are no matches, the model records 100% unmatched on both sides and uses zero for the two distance summaries.

## Slide 21 — Methodology: Volatility Forecasting

**Slide layout:** Two Content

**Content:**

- Three ridge regression models start with recent volatility
- Two models add paragraph-change features from one text method each
- Train on earlier filings and test on a later filing year
- Learn feature scaling and TF-IDF weights from training data only

**Visual:** Recreate Table X on the right. Keep the last training outcome date so the cutoff is visible. [Table X, p. 8](../paper/paper.pdf#page=8)

| Holdout | Train | Test | Excluded | Last training outcome |
| --- | ---: | ---: | ---: | --- |
| 2025 | 10 | 5 | 0 | 2024-03-21 |
| 2026 | 15 | 5 | 0 | 2025-03-27 |

**Speaker notes:** To test the models the way we might use them, we move forward in time. First we train on ten earlier filings and predict the five from 2025. Then we train on fifteen earlier filings and predict the five from 2026. Each model uses the same test filings. We also make sure the prices used to calculate training outcomes were already available before January first of the test year.

**Likely question for Q&A:** **Why use ridge regression, and why is the excluded column zero?** Ridge shrinks the fitted weights, which is helpful with few training observations and several features. All three models use the same fixed penalty of 10. No earlier filing’s outcome window reached either cutoff.

## Slide 22 — Evaluation: Forecast Error

**Slide layout:** Two Content

**Content:**

- TF-IDF lowered error in **both** holdout years
- Sentence-BERT improved on the baseline in **2026**
- Pooled TF-IDF improvement over recent volatility was **1.74 percentage points**

**Visual:** Put Figure 13 and the yearly error table on the left. Put the filing-level predictions on the right with a divider between years. Highlight the observed values for Tesla and NVIDIA in 2025. Both text models include recent volatility. [Figure 13](../paper/figures/paragraph-forecast-error.pdf) · [Table XI, p. 8](../paper/paper.pdf#page=8) · [Table XVII, p. 10](../paper/paper.pdf#page=10)

| Holdout | Recent volatility | + TF-IDF | + Sentence-BERT |
| --- | ---: | ---: | ---: |
| 2025 | 13.55 | **11.33** | 14.83 |
| 2026 | 5.72 | **4.48** | 4.64 |
| Pooled | 9.64 | **7.90** | 9.73 |

**Filing-level predictions (annualized %)**

| Filing | Observed | Recent | + TF-IDF | + Sentence-BERT |
| --- | ---: | ---: | ---: | ---: |
| META 2025 | 24.45 | 34.02 | 31.61 | 32.79 |
| TSLA 2025 | **57.23** | 39.30 | 36.16 | 30.60 |
| GOOGL 2025 | 24.32 | 33.95 | 27.19 | 28.05 |
| AMZN 2025 | 26.60 | 32.61 | 23.60 | 36.43 |
| NVDA 2025 | **63.23** | 38.60 | 40.72 | 37.63 |
| META 2026 | 26.13 | 34.22 | 35.78 | 34.51 |
| TSLA 2026 | 31.41 | 35.93 | 32.34 | 31.85 |
| GOOGL 2026 | 24.46 | 31.25 | 26.79 | 30.45 |
| AMZN 2026 | 26.59 | 34.09 | 31.43 | 31.30 |
| NVDA 2026 | 35.04 | 36.77 | 39.67 | 38.73 |

**Speaker notes:** Shorter bars mean the forecasts were closer to what happened. TF-IDF took average error from 9.64 to 7.90 percentage points and helped in both years. Sentence-BERT helped in 2026 but finished slightly above the baseline overall. Now look at the highlighted rows on the right. All three models underestimated Tesla and NVIDIA in 2025. Even when adding text improved the average, some individual forecasts still missed by quite a bit.

**Likely question for Q&A:** **Why include the pooled score and the yearly scores?** The pooled score summarizes the same ten filings across models. The yearly scores reveal changes that the pooled number can hide, such as Sentence-BERT improving on the baseline in one year and falling behind in the other.

## Slide 23 — Evaluation: What the Paragraph Matches Show

**Slide layout:** Title and Content

**Content:**

- **Alphabet MD&A, TF-IDF (0.781)** — both passages describe traffic acquisition cost drivers
- **Meta MD&A, Sentence-BERT (0.968)** — both discuss Family of Apps revenue, with different stated growth drivers

**Visual:** Use a full-width comparison table with all four matches. Bold the shared wording in the Alphabet row and the different revenue drivers in the Meta example. The passage descriptions are condensed from the excerpts. [Table XIX, p. 10](../paper/paper.pdf#page=10)

| Filing and section | Matched only by | Prior passage | Current passage |
| --- | --- | --- | --- |
| Alphabet, MD&A | TF-IDF · 0.781 | Traffic acquisition cost rate depends on **device mix and geographic mix** | Repeats **device mix and geographic mix** as cost drivers |
| NVIDIA, Risk Factors | TF-IDF · 0.774 | Product roadmap changes can affect supply-chain costs | Product transitions can affect revenue timing and supply-chain costs |
| Meta, MD&A | Sentence-BERT · 0.968 | Other revenue grew primarily from **WhatsApp Business Platform revenue** | Other revenue grew mostly from **WhatsApp paid messaging and Meta Verified subscriptions** |
| Meta, MD&A | Sentence-BERT · 0.952 | Reality Labs operating loss rose by $2.40 billion | Reality Labs operating loss rose by $1.61 billion |

**Speaker notes:** Here’s what the scores look like when we read the actual filing text. For Alphabet, TF-IDF picked up familiar wording about what affects traffic acquisition costs. For Meta, Sentence-BERT matched two passages about revenue in the same segment. The earlier passage emphasized WhatsApp Business Platform revenue. The later one emphasized paid messaging and Meta Verified subscriptions. The topic stayed the same, but the details the company emphasized shifted.

**Likely question for Q&A:** **Does 0.968 mean Meta’s revenue discussion barely changed?** It means the encoder saw the passages as very similar. They still name different revenue drivers. A strong topic match can coexist with a meaningful change in what the company reports.

## Slide 24 — Conclusion

**Slide layout:** Title and Content

**Content:**

- TF-IDF paragraph changes improved on recent volatility in this pilot
- Alphabet’s two filings accounted for roughly **two-thirds** of the total absolute-error reduction
- The same five issuers appeared in training and testing
- The main models combine MD&A and Risk Factors

**Visual:** Use one large numeric callout for the change from **9.64 to 7.90** annualized percentage points. [Table XI and conclusion, p. 8](../paper/paper.pdf#page=8)

**Speaker notes:** In this sample, the word-and-phrase measure improved the forecast in both years. A big share of the improvement came from Alphabet, and we tested on the same companies we trained on. One possibility is that exact wording made certain revisions easier to spot. The examples show how that might happen, but they only cover a few passages. We’d need more companies and a closer look at the matches to see how far the result carries.

**Likely question for Q&A:** **Can we tell which section drove the improvement or why Sentence-BERT had higher pooled error?** The paragraph experiment adds both sections together, so their individual contributions remain open. The semantic method may make changes in specific details look smaller, and the same cutoff may affect the two methods differently. The study leaves both explanations open.

## Slide 25 — Future Work

**Slide layout:** Title and Content

**Content:**

- Evaluate more sectors, issuers, and holdout years
- Label paragraph pairs by topic match and importance of the revision
- Compare the 20-return target with forecasts at 30- and 60-day horizons

**Visual:** Text only.

**Speaker notes:** The next step is to see whether this pattern holds when we add more companies and years. We’d also like people to read a sample of the paragraph pairs and label two things separately. Are they about the same topic, and did the substance change? That would help us understand where the methods differ. A longer forecast window would tell us whether any value from the text lasts beyond the period we tested. Thanks for listening. We’re happy to take questions.

**Likely question for Q&A:** **How would you test whether this works on a new company?** Hold out entire issuers as well as preserving chronological splits. The existing experiment tests future filings from familiar issuers, while an issuer holdout would test transfer to companies the forecasting model has never seen.

## Slide 26 — References

**Slide layout:** Title and Content

**Content:**

- Farimani, Jahan, and Milani Fard (2022), *From Text Representation to Financial Market Prediction*
- Gupta, Rawte, and Zaki (2023), *Predicting Firm Financial Performance from SEC Filing Changes Using Automatically Generated Dictionary*
- Reimers and Gurevych (2019), *Sentence-BERT: Sentence Embeddings Using Siamese BERT-Networks*
- Rekabsaz et al. (2017), *Volatility Prediction Using Financial Disclosures Sentiments with Word Embedding-based IR Models*
- U.S. Securities and Exchange Commission, EDGAR APIs
- Sentence Transformers, `all-MiniLM-L6-v2` model card

**Visual:** Use the paper’s bibliography order and format the entries as readable text. [References, p. 11](../paper/paper.pdf#page=11) · [Bibliography source](../paper/ref.bib)

**Speaker notes:** If you’d like to follow the work we built on, the references are here. Rekabsaz and colleagues are the closest comparison for forecasting volatility from filings. The Sentence-BERT paper explains the approach behind the encoder, and the model card identifies the specific version we used.

**Likely question for Q&A:** **Where can I find the exact model and the filing source?** The last two entries identify the SEC EDGAR API and the `all-MiniLM-L6-v2` model card. The paper’s data sources section also identifies Twelve Data as the price provider.
