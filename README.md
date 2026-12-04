# Calories on the Menu: Recipe Ratings on Food.com

*Ajay Arul and Michael Chen*

## Introduction

Does choosing a lower-calorie recipe require sacrificing satisfaction? We study whether Food.com recipes with at most 300 calories per serving receive higher ratings on average than recipes with more than 300 calories. This question matters to home cooks choosing between nutrition and indulgence, recipe authors trying to satisfy readers, and recommendation systems that should not assume richer food is always preferred.

The data contain **83,782 recipes** from `RAW_recipes.csv` and **731,927 user interactions** from `interactions.csv`. Each interaction may include a rating from 1 to 5; a recorded 0 means the user did not provide a star rating.

The columns most relevant to this analysis are:

- `id` and `name`: the recipe identifier and title.
- `minutes`, `n_steps`, and `n_ingredients`: measures of preparation and complexity.
- `submitted` and `submission_year`: when the recipe was posted.
- `nutrition`: calories followed by total fat, sugar, sodium, protein, saturated fat, and carbohydrates as percentages of daily value.
- `calories` and `sugar`: values extracted from `nutrition`.
- `tags` and `course`: author-provided tags and a course category derived from them.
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
| High Calorie (> 300 cal) | 41,188 | 4.621 | 45 | 11.270 | 10.110 | 29 |
| Low Calorie (<= 300 cal) | 39,985 | 4.630 | 30 | 8.811 | 8.273 | 18 |

Higher-calorie recipes tend to take longer, have more steps and ingredients, and contain more sugar. These differences are important because calorie group is associated with recipe complexity and composition, not just calories.

## Assessment of Missingness

There are 2,609 recipes with missing `avg_rating` and 70 with missing `description`.

We believe missing descriptions are likely **NMAR**. Whether an author writes a description may depend on the unobserved content itself: an author may skip it when the recipe seems self-explanatory. Data about the submission interface, whether the field was optional, and the contributor's tenure or submission count could help explain this behavior and potentially make the missingness MAR.

To assess missing ratings, we tested whether the missingness indicator depends on `submission_year`. The statistic was the difference in mean year between recipes with and without a rating. Missing-rating recipes were submitted an average of 0.73 years later (2010.18 versus 2009.45).

<iframe src="assets/missing-year.html" width="100%" height="520" frameborder="0"></iframe>

None of the 1,000 shuffled differences was as extreme, giving an empirical p-value of 0.000. At the 0.05 level, we reject the null that rating missingness does not depend on submission year. This is reasonable: newer recipes have had less time to receive reviews, so `avg_rating` is plausibly MAR.

As a comparison, we repeated the test with sodium content. The observed absolute difference was only 0.35 percentage points of daily value, with p = 0.879. We fail to reject the null and do not find evidence that rating missingness depends on sodium.

## Hypothesis Testing

We tested the direction established in our checkpoints:

- **Null hypothesis:** In the population of Food.com recipes and ratings, lower-calorie recipes do not receive higher ratings on average than higher-calorie recipes.
- **Alternative hypothesis:** Lower-calorie recipes receive higher ratings on average than higher-calorie recipes.
- **Test statistic:** mean rating of recipes with at most 300 calories minus mean rating of recipes with more than 300 calories.
- **Significance level:** 0.05.

We shuffled calorie-group labels 1,000 times. The observed statistic was `4.62955 - 4.62130 = 0.00825` stars.

<iframe src="assets/hypothesis.html" width="100%" height="520" frameborder="0"></iframe>

The one-sided permutation p-value was **0.029**, so we reject the null hypothesis. The data provide evidence that lower-calorie recipes receive higher ratings on average. However, the difference is only 0.008 stars and is practically very small. Since these are observational data, this result does not show that reducing calories causes ratings to rise.

## Framing a Prediction Problem

We predict a recipe's `avg_rating` using information available when it is posted. This is a **regression** problem because the response is numeric. We use RMSE in stars so large errors receive more weight and the metric remains on the rating scale.

Ratings, review text, and the number of ratings are unavailable for a newly posted recipe and are excluded. Nutrition, ingredients, steps, and tags are known at prediction time. We made one 80/20 train/test split with `random_state=42` and used the same rows for the baseline and final models.

## Baseline Model

The baseline is a linear regression in one scikit-learn `Pipeline`. It uses:

- `calories`: quantitative, passed through.
- `n_ingredients`: quantitative, passed through.
- `course`: nominal, one-hot encoded into course indicators.

Thus, the model has two quantitative features, one nominal feature, and no ordinal features. Its test RMSE is **0.634088** stars. A constant model that always predicts the training mean has test RMSE **0.635855**, so the baseline is only slightly better. This reflects the limited signal in recipe metadata and the concentration of ratings near 5 stars.

## Final Model

The final model adds two quantitative features:

- `sugar`, because two recipes with the same calories can have very different nutritional composition.
- `n_steps`, because difficulty and complexity may affect a cook's experience.

We use a `HistGradientBoostingRegressor`, which can learn nonlinear patterns and interactions that linear regression cannot. Numeric features pass through and `course` is one-hot encoded in the same `Pipeline`.

Before searching, we chose `max_depth` because it controls the complexity and number of interactions available to each tree, and `learning_rate` because it controls how strongly each tree updates predictions. We searched depths 2, 3, and 4 and learning rates 0.05 and 0.10 using three-fold cross-validation on the training data. The best setting was **max depth 3 and learning rate 0.05**.

<iframe src="assets/model-rmse.html" width="100%" height="520" frameborder="0"></iframe>

The final model's training RMSE is **0.638865** and test RMSE is **0.634043**. It improves on the baseline test RMSE of 0.634088, although the improvement is very small. The result suggests that sugar, number of steps, and nonlinear relationships add some predictive information, but recipe metadata alone cannot explain much of the variation in ratings.

## Fairness Analysis

We assess whether the fitted final model performs differently for lower- and higher-calorie recipes in the test set.

- **Null hypothesis:** The model is fair with respect to calorie group. Its RMSE is the same for lower- and higher-calorie recipes, and the observed difference is due to chance.
- **Alternative hypothesis:** The model is not fair with respect to calorie group. Its RMSE differs between the two groups.
- **Test statistic:** the absolute difference in RMSE between the groups. Larger values favor the alternative.

We kept the final model and its squared test residuals fixed, shuffled the calorie-group labels 1,000 times, and recalculated the statistic. We did not refit the model. The RMSE was 0.629210 for lower-calorie recipes and 0.638733 for higher-calorie recipes, an absolute gap of 0.009523.

<iframe src="assets/fairness.html" width="100%" height="520" frameborder="0"></iframe>

The two-sided permutation p-value was **0.573**. At the 0.05 level, we fail to reject the null hypothesis. We do not have evidence that the final model's predictive performance differs between lower- and higher-calorie recipes. This result does not prove fairness for every possible group; it only addresses the calorie grouping and metric tested here.