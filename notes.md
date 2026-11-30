# Milestone 02 Notes: Data Prep and a Plan

**Project question:** Which national flags lose the most information for people with color blindness, and can an "at-risk" flag be predicted from its design?

Inherited red-green color blindness affects about **1 in 12 men and 1 in 200 women** [1], and red-green is by far the most common type [2]. Flags are a good test case because they rely only on color and simple shapes, and many use red and green together.


## 1. Where the data comes from, and why these sources

### Flag images: `hampusborgos/country-flags` (255 SVG files)
- **Choice of data set:** it covers every country and territory (255 flags), every file is named by its ISO country code (which makes joining to other data reliable), and the maintainers match each flag to the country's official specification. Flags are public domain [3].
- **Conversion to SVG:** vector files have exact color values and no compression noise. A downloaded JPG/PNG of a flag can have blurred edges or slightly shifted colors, which would distort the color measurements.

### Flag attributes: UCI Machine Learning Repository, *Flags* (194 countries × 30 columns)
- **Choice of data set:** it's the standard ready-made table describing flag designs: colors present, stripes, bars, crosses, stars, the main color, plus each country's region, religion, language, area and population [4]. These give the model **design features** that don't come from my own color measurements.
- **Limitation:** it was compiled from a 1986 flag guide [4], so it includes countries that no longer exist (USSR, Yugoslavia…), and a few flags have changed since (e.g. Afghanistan, Myanmar). See §4.

### No changes to raw data
Everything in `data/raw/` is exactly as downloaded. 


## 2. Processing the images

- **1 size:** to work with all the flags together as one array (`255 × 200 × 300 × 3`) or feed them to a model later, every image needs the same dimensions. 
- ** 300 × 200 (3:2):** 3:2 is the most common flag shape in the set (111 of 255 flags; 2:1 is next with 78). It's big enough to keep thin stripes and small emblems visible while staying small to process.
- **Constraints:** stretching a 2:1 or square flag to 3:2 distorts its shapes, and stretching can hurt models that learn shapes [6]. My project measures **colors and how much area they cover**, and stretching doesn't change either of those, so the trade-off is acceptable here. If I later analyze shapes, I'll switch to padding instead.
- **Using a white background:** a few flags aren't rectangles (e.g. Nepal). The empty area must be filled with *something*. White is neutral and is what the flag would sit on in most real uses. White also was the safest bet when it came to having a constant variable color.

### Simulating color blindness (Machado et al., 2009)
- It's a published, physiologically based model that was validated in experiments with color-blind and normal-vision participants [7]. It covers protanopia, deuteranopia, protanomaly and deuteranomaly, which together make up about 99.96% of inherited cases [8].
- **Why convert to "linear RGB" first:** image pixel values are gamma-encoded (they're spaced to suit human perception, not physical light). The simulation matrices are designed to work on linear light values. The R `colorspace` package changed its default to do this in 2021 because applying the matrices directly to pixel values gives wrong results [9].  - research i got from claude
- Tested pure red, green and blue first: red and green both turned olive/yellow for protanopia and deuteranopia. Also compared against an independent library (`colorspacious`) and the results matched.
- **Known weakness: tritanopia.** Machado's model handles tritan deficiency only as an approximation [10], and others argue a single matrix doesn't simulate tritanopia well [11]. Tritanopia is also very rare, so my main outcome uses deuteranopia; tritanopia results are treated as rough.

### 2c. Finding each flag's main colors
- A color counts as a "main color" if it covers **at least 2%** of the flag. Colors closer than 6% are merged.

### 2d. Measuring how different two colors look (CIEDE2000)
- **Rejecting plain RGB distance:** RGB values don't match how people perceive differences. CIELAB was designed to be closer to human perception, and **CIEDE2000** adds corrections so the computed difference better matches what the eye actually sees [12][13].
- **What I measure:** for each flag, the smallest difference between any two of its main colors, before and after simulation.

## 3. The outcome variable (draft)

`at_risk = 1` if two of a flag's main colors are clearly different for normal vision  but become hard to tell apart under **deuteranopia**.

- **Why deuteranopia:** the most common type of color-vision deficiency is a green-cone (deutan) defect [2], so it affects the most people.
- Some flags use two close shades on purpose. They shouldn't count as "made worse" by color blindness.
- **Result so far:** 35 of 255 flags (14%) are at risk.


## 4. Cleaning the table and handling missing data

### Duplicate row
Argentina is listed twice ("Argentina" and "Argentine") with different values. I kept "Argentine" because only that row records the gold sun that's actually on the flag. The table goes from 194 to 193 rows.

### Matching the two sources
The UCI names don't match standard names (`UK`, `Burkina`, and the original file's typo `Parguay`). 138 matched automatically; I mapped the other 55 by hand in `src/uci.py`. Result: **186 countries in both**, 7 only in UCI, 69 only in the images.

## 6. Observations
- Red is on 79% of flags, and 38% have both red and green.
- The most affected flags under deuteranopia are Equatorial Guinea, Azerbaijan and the Central African Republic, where the red and green bands turn into nearly the same olive.
- In PCA, at-risk flags are mixed in with safe ones, so the UCI design features alone may not predict risk well.


## Sources
1. Henry Ford Health, *Why men are more likely to be colorblind* (2024). https://www.henryford.com/blog/2024/10/why-men-are-more-likely-to-be-colorblind
2. Ibid.; see also Birch, J. (2012), *Worldwide prevalence of red-green color deficiency*, JOSA A 29(3). https://pubmed.ncbi.nlm.nih.gov/22472762/
3. hampusborgos/country-flags (README). https://github.com/hampusborgos/country-flags
4. Forsyth, R. (1990). *Flags* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C52C7Z
5. MathWorks, *Preprocess images for deep learning*. https://www.mathworks.com/help/images/preprocess-images-for-deep-learning.html
6. Roboflow, *You might be resizing your images incorrectly*. https://roboflow.com/blog/you-might-be-resizing-your-images-incorrectly
7. Machado, G. M., Oliveira, M. M., & Fernandes, L. A. F. (2009). A physiologically-based model for simulation of color vision deficiency. *IEEE TVCG* 15(6), 1291–1298. https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html
8. Machado, G. M., project page. https://www.inf.ufrgs.br/~oliveira/gmmachado.html
9. Zeileis, A., *Color vision deficiency emulation fixed in colorspace 2.1-0*. https://eeecon.uibk.ac.at/~zeileis/news/simulate_cvd/
10. Colour Developers, `colour.blindness.machado2009` documentation. https://colour.readthedocs.io/en/latest/_modules/colour/blindness/machado2009.html
11. Burrus, N. (DaltonLens), comment on CVD simulation in linear RGB and tritanopia. https://dev.to/nburrus/comment/1jma6
12. Sharma, G., Wu, W., & Dalal, E. N. (2005). The CIEDE2000 color-difference formula: implementation notes. *Color Research & Application* 30(1). https://hajim.rochester.edu/ece/sites/gsharma/papers/CIEDE2000CRNAFeb05.pdf
13. Konica Minolta, *Precise color communication: CIE 2000 color difference*. https://www.konicaminolta.com/instruments/knowledge/color/part5/03.html
14. Summary of missing data categories (structurally missing → exclude), PMC8414708. https://pmc.ncbi.nlm.nih.gov/articles/PMC8414708/table/Tab1
15. scikit-learn, `OneHotEncoder`. https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html
16. *Advanced High School Statistics*, §8.3 Transformations for skewed data. https://runestone.academy/ns/books/published/ahss3rd/transformationForNonlinearData.html
17. scikit-learn, `balanced_accuracy_score`. https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html
