# Olist customer retention and delivery performance

Sohail Khan and Mehran Ullah · Introduction to Data Analysis

![Sales, delivery and satisfaction](findings.png)

## Business performance

The dataset contains 99,441 orders. Delivered item sales total R$ 13,221,498.11, averaging R$ 137.04 across 96,478 priced delivered orders. Sales peaked in 2017-11 at R$ 987,765.37. The leading category was health_beauty at R$ 1,233,131.72. Partial months at the edges of the dataset affect trend comparisons.

## Category performance over time

In the peak sales month, 2017-11, watches_gifts led the four largest historical categories with R$ 95,292.34 in delivered sales. The monthly series assigns items to their purchase month.

![Category sales by purchase month](category_month.png)

## Delivery bottlenecks

6,534 of 96,470 eligible deliveries arrived late (6.77%). Among the eight busiest states, BA had the largest late share (12.16%). Median purchase-to-carrier time was 2.2 days and median carrier transit was 7.1 days. Review carrier routes and promised dates in high-volume states with elevated late shares. Stage duration alone cannot identify who caused a missed promise.

## Reviews and delivery

On the earliest eligible reviewed order per customer, mean review score was 2.27 for 6,211 late orders and 4.29 for 86,536 on-time or early orders. The Mann–Whitney rank-biserial effect was -0.639. Delay and review score had Spearman correlation -0.178. Product, region and seller differences may contribute to these associations.

## Customer value

96,096 unique customers placed orders and 3.12% placed more than one. At the historical reference date 2018-10-17, the active high-value segment included 16,056 customers and accounted for R$ 4,273,170.08 in delivered item sales. Frequency counts every distinct recorded order, including later cancellations.

## Purchases after delivery

The table compares another recorded purchase after a customer's first delivery. A customer must have a classifiable first order and the full follow-up window. Differences are late minus on-time or early, with 95% Newcombe intervals. Rare repeats and the end of observation limit interpretation.

Window | Late customers | Repeat | Other customers | Repeat | Difference (95% CI) | Excluded
---|---:|---:|---:|---:|---:|---:
90 days through July 31 | 4,838 | 0.76% | 61,637 | 1.17% | -0.40 pp (-0.63 to -0.10) | 29,621
60 days through July 31 | 5,237 | 0.63% | 67,921 | 0.94% | -0.31 pp (-0.51 to -0.05) | 22,938
90 days through October 17 | 5,707 | 0.81% | 76,704 | 1.13% | -0.33 pp (-0.54 to -0.05) | 13,685
60 days through October 17 | 6,061 | 0.66% | 83,685 | 0.90% | -0.24 pp (-0.42 to +0.01) | 6,350

## Follow-up sensitivity

Daily purchase counts fell from 187 on August 22 to four on August 30, followed by only 20 orders in September and October combined. July 31 is the conservative primary endpoint. October 17 is a sensitivity check. At 90 days the conservative estimate was -0.40 percentage points (p = 0.011). At 60 days it was -0.31 points (p = 0.024). Repeat purchases are rare. These historical differences cannot establish a causal retention effect.

## Methods and limitations

The analysis uses the historical Olist Brazilian E-Commerce Public Dataset. Items, payments and latest answered valid reviews are aggregated separately before order-level joins. Delay compares calendar dates. Negative stage durations are excluded for that stage. Missing timestamps are left missing. Customer identity uses customer_unique_id. RFM scores use average percentile ranks in fifths, reversing recency. Active high value requires recency and monetary scores of at least four, historically inactive requires recency at most two, remaining customers with frequency score at least four are returning, and others are occasional. Statistical tests are two-sided where applicable, with α = 0.05. Review tests assess equal distributions across groups and zero rank association. The cohort test assesses independence of first-delivery timing and repeat status. Customer activity outside Olist and after the dataset closes is unobserved.

## Statistical results

Test | Customers | Statistic | p-value | Effect | Estimate
---|---:|---:|---:|---|---:
Mann–Whitney U | 92,747 | 9.703e+07 | <1e-300 | rank-biserial | -0.6389
Kruskal–Wallis | 92,747 | 9122 | <1e-300 | epsilon squared | 0.0983
Spearman | 92,747 | -0.1775 | <1e-300 | rho | -0.1775
90-day chi-square through July 31 | 66,475 | 6.439 | 0.0112 | risk difference | -0.0040
60-day chi-square through July 31 | 73,158 | 5.115 | 0.0237 | risk difference | -0.0031
90-day chi-square through October 17 | 82,411 | 5.134 | 0.0235 | risk difference | -0.0033
60-day chi-square through October 17 | 89,746 | 3.616 | 0.0572 | risk difference | -0.0024

Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
