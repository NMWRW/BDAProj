# COSC 760 Financial Risk Using NLP

The project asks whether paragraph-level changes in SEC disclosures help forecast a company's stock volatility after filing. It compares TF-IDF and Sentence-BERT on the same MD&A and Risk Factors paragraphs, then tests whether either set of change features improves on a forecast based on recent realized volatility.

## Working requirements

- **Acquire traceable data.** Download SEC EDGAR 10-K and 10-Q filings and daily stock prices from Twelve Data. Keep the original filing, accession number, issuer identifier (CIK), filing date, and report date.
- **Build a section-level text dataset.** Extract and clean MD&A and Risk Factors. Keep each section identifiable, deduplicate repeat downloads, and record missing or ambiguous extracts. Analyze annual Risk Factors and quarterly updates separately.
- **Evaluate text changes against a defined outcome.** Use annualized volatility from 20 close-to-close returns after publication. Compare paragraph-level TF-IDF and Sentence-BERT change features against a recent-volatility baseline on the same chronological holdouts.
- **Make the analysis reproducible.** Document how to obtain the inputs, run the notebook, and interpret the charts and scores. Confirm the course rubric and submission format before assembling the final deliverables.

## Completed work

- The batch scripts download filings and store the daily price series beside each completed acquisition manifest. The local snapshot covers **AMZN, GOOGL, META, NVDA, and TSLA**, with **100 unique filings** (25 annual 10-Ks and 75 quarterly 10-Qs) and **5,880 daily price rows**. [Run instructions](README.md)
- The notebook extracts MD&A and Risk Factors from all 100 filings in this snapshot. It shows extraction coverage, length, recurring terms, TF-IDF similarity, year-over-year text changes, and the relationship between text changes and subsequent volatility. It flags **17 short quarterly Risk Factors sections** that refer to an annual report for closer reading. [Analysis notebook](project.ipynb)
- The notebook audited **200 sections across 100 filings** against the saved HTML and recorded the source anchors and findings by accession. The prose and numeric-grid checks returned zero flags. All **17 short quarterly Risk Factors extracts** matched their source text. Three also referred to Legal Proceedings in the same 10-Q. [Extraction audit](project.ipynb#Audit-section-extraction)
- The paragraph-change experiment used **20 annual filing pairs**, with five holdout filings in each of 2025 and 2026. Across both holdouts, mean absolute error was **9.64 percentage points** for recent volatility alone, **7.90** with TF-IDF change features, and **9.73** with Sentence-BERT change features. The notebook includes source examples where the alignments disagree. [Paragraph-change forecasts](project.ipynb#Test-whether-paragraph-changes-improve-volatility-forecasts)
- The notebook presents the earlier whole-section pilot before the paragraph-change experiment. It used **15 annual filings for training** and **10 for testing**. Holdout mean absolute error was **11.29 percentage points** for MD&A, **11.31** for both sections, **11.36** for Risk Factors, and **12.88** for the training-median baseline. [Whole-section pilot](project.ipynb#Earlier-pilot-using-current-annual-sections)

## Work remaining

1. **Expand the sample and finish price coverage.** The batch recipe fixes 40 issuers across eight sectors and selects 10-Ks filed in 2018–2025. Run it to collect the cohort and check both price windows by accession. [Expanded cohort recipe](README.md#expanded-annual-cohort)
2. **Validate paragraph alignment and forecast performance.** Review a labeled sample of changes to assess how often each method identifies meaningful revisions. Test held-out issuers if the final claim extends to companies outside the training sample.
3. **Verify a clean checkout and write up the expanded results.** Run the analysis from the documented setup and update the paper with the findings and limitations.
