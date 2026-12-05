# Calories on the Menu: Recipe Ratings on Food.com

*Ajay Arul and Michael Chen*

## Introduction

Does choosing a lower-calorie recipe require sacrificing satisfaction? We study whether Food.com recipes with at most 300 calories per serving receive higher ratings on average than recipes with more than 300 calories. This question is vital to authors of recipes, as they can understand which recipes generally perform better, increasing motivation for creating recipes that tailor either towards low or high calorie recipes. This may also help users understand ratings better: it is possible that ratings are biased towards lower-calories recipes due to perceived health benefits.

The data contain **83,782 recipes** from `RAW_recipes.csv` and **731,927 user interactions** from `interactions.csv`. Each interaction may include a rating from 1 to 5; a recorded 0 means the user did not provide a star rating.

`RAW_recipes.csv` has 12 columns:

| Column | Description |
| --- | --- |
| `name` | Recipe title |
| `id` | Unique identifier for the recipe |
| `minutes` | Preparation and cooking time, in minutes |
| `contributor_id` | User ID of the person who posted the recipe |
| `submitted` | Date the recipe was posted |
| `tags` | Labels assigned to the recipe by its author |
| `nutrition` | Calories, followed by total fat, sugar, sodium, protein, saturated fat, and carbohydrates as percentages of daily value |
| `n_steps` | Number of steps in the recipe |
| `steps` | Text of the recipe steps, in order |
| `description` | Description written by the author |
| `ingredients` | Ingredients in the recipe |
| `n_ingredients` | Number of ingredients in the recipe |

`interactions.csv` has 5 columns. Each row is one review of a recipe:

| Column | Description |
| --- | --- |
| `user_id` | User ID of the reviewer |
| `recipe_id` | Identifier of the reviewed recipe, matching `id` in `RAW_recipes.csv` |
| `date` | Date of the review |
| `rating` | Star rating on the review. A recorded 0 means the reviewer did not choose a star rating |
| `review` | Text of the review |

## Data Cleaning and Exploratory Data Analysis

We left-merged interactions onto recipes using `id` and `recipe_id`, preserving recipes with no interactions. We replaced ratings of 0 with missing values because 0 represents a review without stars rather than a true zero-star score. We then averaged each recipe's valid ratings and attached the result to one row per recipe.

Next, we parsed the seven entries in `nutrition` into numeric columns, converted `submitted` to a datetime, extracted `submission_year`, and split recipes into lower-calorie (at most 300 calories) and higher-calorie (more than 300 calories) groups. Of the 83,782 recipes, 2,609 lack a valid average rating.

Columns created in this step:

- `avg_rating`: the mean of a recipe's ratings from 1 to 5. Recorded 0s are missing and do not enter the mean. A recipe with no such rating has a missing `avg_rating`.
- `n_ratings`: the number of ratings from 1 to 5 that went into `avg_rating`. A recipe whose reviews are all recorded 0s has `n_ratings` of 0.
- `calories`, `total_fat`, `sugar`, `sodium`, `protein`, `saturated_fat`, and `carbohydrates`: the seven values in `nutrition`, in that order. `calories` is kilocalories per serving. The other six are percentages of daily value. The analysis uses `calories`, `sugar`, and `sodium`.
- `submission_year`: the calendar year of `submitted`.
- `calorie_category`: `Low Calorie (<= 300 cal)` when `calories` is at most 300, and `High Calorie (> 300 cal)` otherwise.

Here are the first five rows of the cleaned data:

| name | calories | calorie_category | avg_rating | n_ratings | n_steps | n_ingredients |
| --- | --- | --- | --- | --- | --- | --- |
| 1 brownies in the world best ever | 138.4 | Low Calorie (<= 300 cal) | 4 | 1 | 10 | 9 |
| 1 in canada chocolate chip cookies | 595.1 | High Calorie (> 300 cal) | 5 | 1 | 12 | 11 |
| 412 broccoli casserole | 194.8 | Low Calorie (<= 300 cal) | 5 | 4 | 6 | 9 |
| millionaire pound cake | 878.3 | High Calorie (> 300 cal) | 5 | 1 | 7 | 7 |
| 2000 meatloaf | 267.0 | Low Calorie (<= 300 cal) | 5 | 2 | 17 | 13 |

### Univariate analysis

<iframe src="assets/calories.html" width="100%" height="520" frameborder="0"></iframe>

The calorie distribution is strongly right-skewed. The median is 305.4 calories, close to our 300-calorie cutoff. The plot is limited to 2,000 calories so a small number of extreme recipes do not compress the bulk of the distribution.

### Bivariate analysis

<iframe src="assets/rating-by-calories.html" width="100%" height="520" frameborder="0"></iframe>

The two rating distributions look nearly identical and are concentrated near 5 stars. The lower-calorie mean is 4.630, while the higher-calorie mean is 4.621. The visual difference is small, so a permutation test is needed to determine whether a difference of this size is unusual under the null hypothesis.

### Interesting aggregates

| | High Calorie (> 300 cal) | Low Calorie (<= 300 cal) |
| --- | ---: | ---: |
| recipe_count | 41,188 | 39,985 |
| mean_rating | 4.621 | 4.630 |
| median_minutes | 45 | 30 |
| mean_steps | 11.270 | 8.811 |
| mean_ingredients | 10.112 | 8.273 |
| median_sugar_pdv | 29 | 18 |

Higher-calorie recipes tend to take longer, have more steps and ingredients, and contain more sugar. These differences are important because calorie group is associated with recipe complexity and composition, not just calories.

## Assessment of Missingness

There are 2,609 recipes with missing `avg_rating` and 70 with missing `description`. Of the 2,609, 2,608 have at least one review, and every rating on those reviews is a recorded 0. One recipe has no interaction row.

### NMAR Analysis

We believe the missingness of `description` is likely **NMAR (Not Missing At Random)**. A short title, few steps, or a short ingredient list can make a recipe look self-explanatory. Those fields are observed, so an explanation that stopped there would be MAR. We still treat `description` as NMAR because an author can leave the field blank based on the description they would have written: they judge that the unwritten text would add nothing. That reason can remain after conditioning on the title, `n_steps`, `n_ingredients`, and submission date, so the observed columns do not fully explain the missingness.

Additional data about the submission interface, whether the description field was optional or hidden, and the contributor's account tenure or prior submission count could help explain the missingness. With that information, the missingness might instead be treated as **MAR (Missing At Random)**.

### Missingness Dependency

We performed two permutation tests to determine whether the missingness of `avg_rating` depends on observed columns. A recipe has a missing average rating when it has no rating from 1 to 5. That is almost always a recipe whose reviews were posted without a star, not a recipe that has not been reviewed. For both tests, we used **1,000 permutations** and a significance level of **0.05**.

#### Test 1: Missingness of `avg_rating` and `submission_year`

**Null hypothesis:** The distribution of `submission_year` is the same for recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` does not depend on `submission_year`.

**Alternative hypothesis:** The distribution of `submission_year` differs between recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` depends on `submission_year`.

For easier interpretation, we express submission time as **years since 2000** (`submission_year - 2000`). Subtracting the same reference year from every value does not change the difference or permutation-test result.

**Test statistic:** The difference in mean years since 2000 (missing minus not missing). The p-value is two-sided: a simulated difference counts when its absolute value is at least as large as the observed absolute difference.

To simulate the null hypothesis, we shuffled the missingness labels while leaving submission time fixed. Missing-rating recipes were submitted an average of 0.73 years later than recipes with ratings (**10.18 years after 2000 versus 9.45 years after 2000**).

<iframe src="assets/missing-year.html" width="100%" height="520" frameborder="0"></iframe>

None of the 1,000 shuffled differences was as extreme as the observed difference, so the empirical **p-value is less than 0.001**. Since the p-value is below 0.05, we **reject the null hypothesis**. The missingness of `avg_rating` depends on `submission_year`, so `avg_rating` is not MCAR with respect to submission year.

That dependence is not the same as "newer recipes have not been reviewed." Of the 2,609 recipes with a missing average, 2,608 have at least one review, and every rating on those reviews is a recorded 0. Only one recipe has no interaction row. The missing average is a recipe whose reviewers did not select a star. **MAR** is still a plausible account of the data-generating process: the chance of a star-less review depends on when the recipe was posted, which we observe, and not on the star the reviewer would have chosen. The permutation test does not establish that account. It also leaves open an NMAR component if reviewers skip the stars when they would have given a low rating.

#### Test 2: Missingness of `avg_rating` and `sodium`

**Null hypothesis:** The distribution of `sodium` is the same for recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` does not depend on sodium content.

**Alternative hypothesis:** The distribution of `sodium` differs between recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` depends on sodium content.

**Test statistic:** The absolute difference in mean sodium percentage of daily value between recipes with missing and non-missing `avg_rating`.

We again shuffled the missingness labels 1,000 times while leaving the sodium values fixed. The observed absolute difference was only 0.35 percentage points of daily value.

<iframe src="assets/missing-sodium.html" width="100%" height="520" frameborder="0"></iframe>

The permutation test produced a **p-value of 0.890**.

Since the p-value is above 0.05, we **fail to reject the null hypothesis**. We do not have evidence that the missingness of `avg_rating` depends on sodium content. This result only addresses sodium; it does not prove that `avg_rating` is MCAR with respect to every column.

## Hypothesis Testing

The test uses the 81,173 recipes with a valid average rating. Each recipe is one observation, and the groups are recipes at or below 300 calories and recipes above 300 calories.

- **Null hypothesis:** In the population, average ratings of recipes with at most 300 calories and recipes with more than 300 calories have the same distribution, and the observed differences in our samples are due to random chance.
- **Alternative hypothesis:** In the population, recipes with at most 300 calories have higher average ratings than recipes with more than 300 calories, on average. The observed difference in our samples cannot be explained by random chance alone.
- **Test statistic:** Difference in group means, the mean rating of recipes with at most 300 calories minus the mean rating of recipes with more than 300 calories.
- **Significance level:** 0.05.

Difference in means matches the question, which asks whether one group is rated higher on average. The test is one-sided because only a higher low-calorie mean counts as evidence for the alternative. The 0.05 cutoff was set before computing the p-value. A permutation test matches the null: we shuffle calorie-group labels and leave the ratings fixed.

We shuffled the labels 1,000 times. The observed statistic was `4.62955 - 4.62130 = 0.00825` stars.

<iframe src="assets/hypothesis.html" width="100%" height="520" frameborder="0"></iframe>

The one-sided permutation p-value was **0.029**, so we reject the null hypothesis. The data provide evidence that lower-calorie recipes receive higher ratings on average. The difference is only 0.008 stars, so it is practically very small. Because the ratings are observational, this test does not show that lowering the calorie count causes a higher rating.

## Framing a Prediction Problem

We predict a recipe's `avg_rating` using information available when it is posted. This is a **regression** problem because the response is numeric. We use RMSE in stars. `LinearRegression` is fit by minimizing squared error, and RMSE puts that error back on the rating scale. RMSE is preferable to MAE because a large miss should count more than a small one. RMSE is preferable to $R^2$ for reporting because a value in stars can be compared with a constant prediction, whereas $R^2$ is a unitless share of variance and is hard to read when almost every rating sits near 5.

Ratings, review text, and the number of ratings are unavailable for a newly posted recipe and are excluded. Nutrition, ingredients, steps, and tags are known at prediction time. We made one 80/20 train/test split and used the same rows for the baseline and final models.

## Baseline Model

The baseline is a linear regression in one scikit-learn `Pipeline`. It uses:

- `calories` (Quantitative): Calorie content is central to our research question and may be associated with recipe satisfaction.
- `n_ingredients` (Quantitative): The number of ingredients measures recipe complexity, which may affect a user's experience and rating.
- `course` (Nominal; One-hot encoded): Taken from `tags` by checking `desserts`, `main-dish`, `side-dishes`, `appetizers`, `breakfast`, `beverages`, `soups-stews`, and `salads`, in that order. The first name that appears is kept. A recipe with none of them is `other`. These labels have no natural ordering, so the column is one-hot encoded.

Thus, the model has two quantitative features, one nominal feature, and no ordinal features. Its test RMSE is **0.634088** stars. A constant model that always predicts the training mean has test RMSE **0.635855**. The baseline is not a good predictor. It beats predicting the training-set mean by only about 0.002 stars, which is what we expect when ratings are concentrated near 5 and the fields known at posting time contain little information about the eventual average.

## Final Model

The final model keeps the baseline inputs and engineers two quantitative features inside the same `Pipeline`.

- `calories_per_ingredient`: Calories divided by the number of ingredients, using at least one ingredient. A 400-calorie recipe made from three ingredients is a different dish from a 400-calorie recipe made from twelve ingredients.
- `log_sugar_vs_calories`: `log(1 + sugar) - log(1 + calories)`. This compares how sugary a recipe is relative to its energy, so a cookie and a savory dish with the same calories are not treated as the same recipe. Adding 1 before the log keeps the value finite when calories are recorded as 0; the `log` is added because sugar and calories have drastically different units, and because both columns contain extreme outliers.

The model therefore has four quantitative features (`calories`, `n_ingredients`, `calories_per_ingredient`, `log_sugar_vs_calories`) and one nominal feature (`course`, one-hot encoded). None are ordinal.

The final model is a `RandomForestRegressor` with 100 trees. A random forest can use nonlinear relationships and interactions among the baseline columns and the two engineered features. Averaging many trees reduces the variance of a single tree.

Before looking at the test set, we searched `max_depth` in {3, 5, 8, 12} and `min_samples_leaf` in {20, 100, 500} with `GridSearchCV` and three-fold cross-validation on the training data only. `max_depth` controls how many interactions each tree can use. `min_samples_leaf` requires more training recipes in each leaf, which reduces overfitting. The best setting was **max depth 5 and minimum leaf size 100**, with a validation RMSE of 0.640242.

<iframe src="assets/model-rmse.html" width="100%" height="520" frameborder="0"></iframe>

The final model's training RMSE is **0.639062** and its test RMSE is **0.633995**. That is a small improvement on the baseline test RMSE of 0.634088. Ratings are concentrated near 5 stars, so the gain is small.

## Fairness Analysis

We assess whether the fitted final model performs differently for lower- and higher-calorie recipes (using the same 300-calorie cutoff) in the test set.

- **Null hypothesis:** The model is fair with respect to calorie group. Its RMSE is the same for lower- and higher-calorie recipes, and the observed difference is due to chance.
- **Alternative hypothesis:** The model is not fair with respect to calorie group. Its RMSE differs between the two groups.
- **Test statistic:** the absolute difference in RMSE between the groups. Larger values favor the alternative.

We kept the final model and its squared test residuals fixed, shuffled the calorie-group labels 1,000 times, and recalculated the statistic. We did not refit the model. The RMSE was 0.629181 for lower-calorie recipes and 0.638666 for higher-calorie recipes, an absolute gap of 0.009485.

<iframe src="assets/fairness.html" width="100%" height="520" frameborder="0"></iframe>

The two-sided permutation p-value was **0.578**. At the 0.05 level, we fail to reject the null hypothesis. We do not have evidence that the final model's predictive performance differs between lower- and higher-calorie recipes.