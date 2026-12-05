# Calories on the Menu: Recipe Ratings on Food.com

*Ajay Arul and Michael Chen*

## Introduction

Does choosing a lower-calorie recipe require sacrificing satisfaction? We study whether Food.com recipes with at most 300 calories per serving receive higher ratings on average than recipes with more than 300 calories. This question matters to home cooks choosing between nutrition and indulgence, recipe authors trying to satisfy readers, and recommendation systems that should not assume richer food is always preferred.

The data contain **83,782 recipes** from `RAW_recipes.csv` and **731,927 user interactions** from `interactions.csv`. Each interaction may include a rating from 1 to 5; a recorded 0 means the user did not provide a star rating.

The columns most relevant to this analysis are:

- `id`: the recipe's unique identifier.
- `name`: the recipe's title.
- `minutes`: the recipe's preparation and cooking time.
- `n_steps`: the number of steps in the recipe.
- `n_ingredients`: the number of ingredients in the recipe.
- `submitted`: the date the recipe was posted.
- `submission_year`: the year the recipe was posted, extracted from `submitted`.
- `nutrition`: calories followed by total fat, sugar, sodium, protein, saturated fat, and carbohydrates as percentages of daily value.
- `calories`: calories per serving, extracted from `nutrition`.
- `sugar`: sugar as a percentage of daily value, extracted from `nutrition`.
- `tags`: labels assigned to the recipe by its author.
- `course`: a course category derived from `tags`.
- `rating`: the star rating on one review. A recorded 0 means the reviewer did not choose a star rating.
- `avg_rating`: the mean of a recipe's valid star ratings.

## Data Cleaning and Exploratory Data Analysis

We left-merged interactions onto recipes using `id` and `recipe_id`, preserving recipes with no interactions. We replaced ratings of 0 with missing values because 0 represents a review without stars rather than a true zero-star score. We then averaged each recipe's valid ratings and attached the result to one row per recipe.

Next, we parsed the seven entries in `nutrition` into numeric columns, converted `submitted` to a datetime, extracted `submission_year`, and split recipes into lower-calorie (at most 300 calories) and higher-calorie (more than 300 calories) groups. Of the 83,782 recipes, 2,609 lack a valid average rating.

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

| calorie_category | recipe_count | mean_rating | median_minutes | mean_steps | mean_ingredients | median_sugar_pdv |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| High Calorie (> 300 cal) | 41,188 | 4.621 | 45 | 11.270 | 10.112 | 29 |
| Low Calorie (<= 300 cal) | 39,985 | 4.630 | 30 | 8.811 | 8.273 | 18 |

Higher-calorie recipes tend to take longer, have more steps and ingredients, and contain more sugar. These differences are important because calorie group is associated with recipe complexity and composition, not just calories.

## Assessment of Missingness

There are 2,609 recipes with missing `avg_rating` and 70 with missing `description`.

### NMAR Analysis

We believe the missingness of `description` is likely **NMAR (Not Missing At Random)**. A short title, few steps, or a short ingredient list can make a recipe look self-explanatory. Those fields are observed, so an explanation that stopped there would be MAR. We still treat `description` as NMAR because an author can leave the field blank based on the description they would have written: they judge that the unwritten text would add nothing. That reason can remain after conditioning on the title, `n_steps`, `n_ingredients`, and submission date, so the observed columns do not fully explain the missingness.

Additional data about the submission interface, whether the description field was optional or hidden, and the contributor's account tenure or prior submission count could help explain the missingness. With that information, the missingness might instead be treated as **MAR (Missing At Random)**.

### Missingness Dependency

We performed two permutation tests to determine whether the missingness of `avg_rating` depends on observed columns. A recipe has a missing average rating when it has no valid 1–5 star ratings. For both tests, we used **1,000 permutations** and a significance level of **0.05**.

#### Test 1: Missingness of `avg_rating` and `submission_year`

**Null hypothesis:** The distribution of `submission_year` is the same for recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` does not depend on `submission_year`.

**Alternative hypothesis:** The distribution of `submission_year` differs between recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` depends on `submission_year`.

For easier interpretation, we express submission time as **years since 2000** (`submission_year - 2000`). Subtracting the same reference year from every value does not change the difference or permutation-test result.

**Test statistic:** The difference in mean years since 2000 (missing minus not missing). The p-value is two-sided: a simulated difference counts when its absolute value is at least as large as the observed absolute difference.

To simulate the null hypothesis, we shuffled the missingness labels while leaving submission time fixed. Missing-rating recipes were submitted an average of 0.73 years later than recipes with ratings (**10.18 years after 2000 versus 9.45 years after 2000**).

<iframe src="assets/missing-year.html" width="100%" height="520" frameborder="0"></iframe>

None of the 1,000 shuffled differences was as extreme as the observed difference, giving an empirical **p-value of 0.000**. Since the p-value is below 0.05, we **reject the null hypothesis**. The missingness of `avg_rating` depends on `submission_year`, so `avg_rating` is not MCAR with respect to submission year.

The permutation test only answers that dependence question. **MAR** is a separate claim about the data-generating process: missingness depends on observed columns, such as submission year, and does not depend on the rating a user would have given. That account is plausible, because newer recipes have had less time to receive reviews. The test does not show that `avg_rating` is MAR overall, and it leaves open an NMAR component if users also withhold stars from recipes they would have rated poorly.

#### Test 2: Missingness of `avg_rating` and `sodium`

**Null hypothesis:** The distribution of `sodium` is the same for recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` does not depend on sodium content.

**Alternative hypothesis:** The distribution of `sodium` differs between recipes with missing and non-missing `avg_rating`. In other words, the missingness of `avg_rating` depends on sodium content.

**Test statistic:** The absolute difference in mean sodium percentage of daily value between recipes with missing and non-missing `avg_rating`.

We again shuffled the missingness labels 1,000 times while leaving the sodium values fixed. The observed absolute difference was only 0.35 percentage points of daily value, and the permutation test produced a **p-value of 0.890**.

Since the p-value is above 0.05, we **fail to reject the null hypothesis**. We do not have evidence that the missingness of `avg_rating` depends on sodium content. This result only addresses sodium; it does not prove that `avg_rating` is MCAR with respect to every column.

## Hypothesis Testing

The test uses the 81,173 recipes with a valid average rating. Each recipe is one observation, and the groups are recipes at or below 300 calories and recipes above 300 calories.

- **Null hypothesis:** Calorie-group labels are exchangeable. Low-calorie and high-calorie recipes have the same distribution of average ratings, and any difference in means is due to chance.
- **Alternative hypothesis:** The mean rating of recipes with at most 300 calories is higher than the mean rating of recipes with more than 300 calories.
- **Test statistic:** mean rating of recipes with at most 300 calories minus mean rating of recipes with more than 300 calories.
- **Significance level:** 0.05.

Difference in means matches the question, which asks whether one group is rated higher on average. The test is one-sided because only a higher low-calorie mean counts as evidence for the alternative. The 0.05 cutoff was set before computing the p-value. A permutation test matches the null: we shuffle calorie-group labels and leave the ratings fixed. It does not require ratings to be normal, which would be a poor assumption because the ratings are piled near 5 stars.

We shuffled the labels 1,000 times. The observed statistic was `4.62955 - 4.62130 = 0.00825` stars.

<iframe src="assets/hypothesis.html" width="100%" height="520" frameborder="0"></iframe>

The one-sided permutation p-value was **0.029**, so we reject the null hypothesis. The data provide evidence that lower-calorie recipes receive higher ratings on average. The difference is only 0.008 stars, so it is practically very small. Because the ratings are observational, this test does not show that lowering the calorie count causes a higher rating.

## Framing a Prediction Problem

We predict a recipe's `avg_rating` using information available when it is posted. This is a **regression** problem because the response is numeric. We use RMSE in stars. `LinearRegression` is fit by minimizing squared error, and RMSE puts that error back on the rating scale. RMSE is preferable to MAE because a large miss should count more than a small one. RMSE is preferable to $R^2$ for reporting because a value in stars can be compared with a constant prediction, whereas $R^2$ is a unitless share of variance and is hard to read when almost every rating sits near 5.

Ratings, review text, and the number of ratings are unavailable for a newly posted recipe and are excluded. Nutrition, ingredients, steps, and tags are known at prediction time. We made one 80/20 train/test split and used the same rows for the baseline and final models.

## Baseline Model

The baseline is a linear regression in one scikit-learn `Pipeline`. It uses:

- `calories`: quantitative and passed through because calorie content is central to our research question and may be associated with recipe satisfaction.
- `n_ingredients`: quantitative and passed through because the number of ingredients measures recipe complexity, which may affect a user's experience and rating.
- `course`: nominal and one-hot encoded because different types of recipes may receive different ratings, but course categories have no natural ordering.

Thus, the model has two quantitative features, one nominal feature, and no ordinal features. Its test RMSE is **0.634088** stars. A constant model that always predicts the training mean has test RMSE **0.635855**. The baseline is not a good predictor. It beats predicting the training-set mean by only about 0.002 stars, which is what we expect when ratings are concentrated near 5 and the fields known at posting time contain little information about the eventual average.

## Final Model

The final model keeps the baseline inputs and engineers two quantitative features inside the same `Pipeline`. Both are known when a recipe is posted, and neither is a monotone rescaling of a single column.

- `calories_per_ingredient`: calories divided by the number of ingredients, using at least one ingredient. A 400-calorie recipe made from three ingredients is a different dish from a 400-calorie recipe made from twelve ingredients.
- `log_sugar_vs_calories`: `log(1 + sugar) - log(1 + calories)`. This compares how sugary a recipe is relative to its energy, so a cookie and a savory dish with the same calories are not treated as the same recipe. Adding 1 before the log keeps the value finite when calories are recorded as 0.

`sugar` is used only to build `log_sugar_vs_calories`. It is not a model column. The model therefore has four quantitative features (`calories`, `n_ingredients`, `calories_per_ingredient`, `log_sugar_vs_calories`) and one nominal feature (`course`, one-hot encoded). None are ordinal.

The same engineered columns are first fit with `LinearRegression`, the same model class as the baseline. That comparison separates the new features from the change of algorithm. On the test set this linear model has RMSE **0.634098**, which does not beat the baseline.

The final model is a `RandomForestRegressor` with 100 trees. A random forest can use nonlinear relationships and interactions among the baseline columns and the two engineered features. Averaging many trees reduces the variance of a single tree.

Before looking at the test set, we searched `max_depth` in {3, 5, 8, 12} and `min_samples_leaf` in {20, 100, 500} with `GridSearchCV` and three-fold cross-validation on the training data only. `max_depth` controls how many interactions each tree can use. `min_samples_leaf` requires more training recipes in each leaf, which reduces overfitting. The best setting was **max depth 5 and minimum leaf size 100**, with a validation RMSE of **0.640242**.

<iframe src="assets/model-rmse.html" width="100%" height="520" frameborder="0"></iframe>

The final model's training RMSE is **0.639062** and its test RMSE is **0.633995**. That is a small improvement on the baseline test RMSE of 0.634088. The engineered features do not help the linear model. The forest does, but ratings are concentrated near 5 stars, so the gain is small.

## Fairness Analysis

We assess whether the fitted final model performs differently for lower- and higher-calorie recipes in the test set.

- **Null hypothesis:** The model is fair with respect to calorie group. Its RMSE is the same for lower- and higher-calorie recipes, and the observed difference is due to chance.
- **Alternative hypothesis:** The model is not fair with respect to calorie group. Its RMSE differs between the two groups.
- **Test statistic:** the absolute difference in RMSE between the groups. Larger values favor the alternative.

We kept the final model and its squared test residuals fixed, shuffled the calorie-group labels 1,000 times, and recalculated the statistic. We did not refit the model. The RMSE was 0.629181 for lower-calorie recipes and 0.638666 for higher-calorie recipes, an absolute gap of 0.009485.

<iframe src="assets/fairness.html" width="100%" height="520" frameborder="0"></iframe>

The two-sided permutation p-value was **0.578**. At the 0.05 level, we fail to reject the null hypothesis. We do not have evidence that the final model's predictive performance differs between lower- and higher-calorie recipes. This result does not prove fairness for every possible group; it only addresses the calorie grouping and metric tested here.