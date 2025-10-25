# Data Directory

## Dataset: synthetic_fb_ads_undergarments.csv

### Schema

| Column | Type | Description |
|--------|------|-------------|
| campaign_name | string | Campaign name |
| adset_name | string | Ad set name |
| date | date | Date of ad delivery |
| spend | float | Ad spend in USD |
| impressions | int | Number of impressions |
| clicks | float | Number of clicks |
| ctr | float | Click-through rate |
| purchases | int | Number of purchases |
| revenue | float | Revenue generated in USD |
| roas | float | Return on ad spend |
| creative_type | string | Type of creative (Image, Video, UGC) |
| creative_message | string | Creative message text |
| audience_type | string | Audience type (Broad, Retargeting, Lookalike) |
| platform | string | Platform (Facebook, Instagram) |
| country | string | Country code |

### Usage

Place the full dataset `synthetic_fb_ads_undergarments.csv` in this directory.

Update `config/config.yaml` with:
```yaml
data_csv: "data/synthetic_fb_ads_undergarments.csv"
```

### Sample Data

For testing, you can create a smaller sample:
```bash
head -n 100 synthetic_fb_ads_undergarments.csv > sample_fb_ads.csv
```
